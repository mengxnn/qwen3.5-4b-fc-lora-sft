# 大模型 SFT 与 Agent 面试核心笔记（基于 Function Calling LoRA 实验）

> 对应实验：`Qwen3.5-4B` Function Calling LoRA SFT（`r=8` vs `r=32` 消融，单卡 RTX 4080S 32GB，LLaMA-Factory）。

---

## 一、LoRA 数学原理、挂载位置与 Merge

### 1. 线性层 `nn.Linear` 原本在做什么？
* PyTorch 的 `nn.Linear(d_in, d_out)` 本质是矩阵乘法 $y = x W_0^\top + b$（数学公式习惯写成列向量形式 $y = W_0 x$，现代大模型多无偏置 $b$）。
* **核心作用**：对每个 token 的隐状态向量做**线性空间投影**。大模型 99% 的参数都存储在这些线性层权重矩阵 $W_0$ 中。

### 2. LoRA 的数学形式与初始化
* **全参微调**：前向只有 $y = W_0 x$，反向传播直接更新 $W_0$ 全部参数。
* **LoRA 微调**：**冻结预训练权重 $W_0$**（`requires_grad=False`，不求梯度、不更新），在旁路并联两个低秩矩阵 $A \in \mathbb{R}^{r \times d_{\text{in}}}$（降维）和 $B \in \mathbb{R}^{d_{\text{out}} \times r}$（升维）：
  $$y = W_0 x + \frac{\alpha}{r} B(Ax)$$
* **初始化策略**：$A$ 采用高斯/Kaiming 随机初始化，$B$ 采用**全零初始化**。
  * **原因**：保证第 0 步时 $\Delta W = \frac{\alpha}{r} BA = 0$，模型起步与预训练模型 $W_0$ 完全等价，不会破坏已有知识；不能 $A, B$ 同时全零，否则反向传播梯度恒为 0 无法更新。
* **超参含义**：
  * $r$（秩）：控制低秩旁路的表达容量与可训练参数量。
  * $\alpha/r$（缩放因子）：本实验设为 `r=8, alpha=16` 和 `r=32, alpha=64`，固定缩放因子为 2，便于调整 $r$ 时不必大幅重调学习率。

### 3. 什么是「挂载」？`lora_target: all` 与 FFN/MLP 是什么？
* **挂载的本质**：用 PEFT 库将 `lora_target` 中指定的 `nn.Linear` 层替换为带旁路的 `LoraLinear`；LayerNorm、Softmax、RoPE、激活函数、残差连接均不修改。
* **Transformer Decoder 每层的两大模块**：
  1. **Self-Attention**（负责 **token 之间** 的信息交互）：含 4 个线性层 `q_proj, k_proj, v_proj, o_proj`。
  2. **FFN / MLP**（前馈神经网络 / 多层感知机，负责 **每个 token 内部** 的非线性特征变换与知识存储）：Qwen/Llama 采用 SwiGLU 结构，含 3 个线性层 `gate_proj, up_proj, down_proj`。
* **`lora_target: all` 的含义**：替换每个 Transformer Block 内的**全部 7 个线性层**（不含词表层 `embed_tokens` 和输出头 `lm_head`）。
  * *对比*：早期 LoRA 论文只挂 `q_proj, v_proj` 省参数，但 QLoRA 等后续消融表明，挂载全 7 个线性层（尤其是包含存储知识与格式映射的 FFN）效果最接近全参微调。
  * *本实验细节*：`Qwen3.5-4B` 为原生多模态架构，训练时配置 `freeze_vision_tower: true` 与 `freeze_multi_modal_projector: true`，确保只微调语言主干。

### 4. Merge 在算什么？为什么推理零额外延迟？
* 训练时 $W_0$ 与 $A, B$ 分开存储；若推理不合并，每次前向需多做两次小矩阵乘法和一次相加，增加延迟。
* **Merge（合并）**利用矩阵乘法分配律，离线将旁路权重加回原矩阵并丢弃 $A, B$：
  $$W_0 x + \frac{\alpha}{r} B A x = \underbrace{\left(W_0 + \frac{\alpha}{r} B A\right)}_{W_{\text{new}}} x$$
* 合并后 $W_{\text{new}}$ 与 $W_0$ 形状完全一致，线上部署时网络结构和计算量与原模型完全相同，数学结果一致且**推理延迟为 0 额外开销**。

---

## 二、SFT Loss Mask 与模板对齐

### 1. `-100` 是怎么“直接跳过” prompt 的？
* `-100` 是 PyTorch `nn.CrossEntropyLoss(ignore_index=-100)` 的默认约定值。
* **执行流程**：
  1. **预处理**：构造等长的 `input_ids` 和 `labels`。`input_ids` 保留完整序列（system + user + assistant + `<|im_end|>`）；`labels` 提前把 prompt 部分全部填为 `-100`，仅保留 assistant 回复的真实 token id。
  2. **前向传播**：模型对全部 token 正常算 Attention 与 `logits`（生成回复时完整看得到 prompt）。
  3. **计算 Loss**：
     ```python
     mask = (labels != -100)                           # prompt 为 False(0)，回复为 True(1)
     per_token_loss = -log_softmax(logits)[labels]
     loss = (per_token_loss * mask).sum() / mask.sum() # 仅对回复部分求平均
     ```
  4. **反向传播**：prompt 位置的损失权重为 0，梯度不会从 prompt 传回，实现**“前向看全量上下文，反向只对回复更新参数”**。

### 2. 高频易混点：Loss Mask（`-100`）≠ Attention Mask（$-\infty$）
| 对比维度 | Attention Mask（因果掩码） | SFT Loss Mask |
| :--- | :--- | :--- |
| **作用阶段** | 前向传播 Softmax 之前 | 反向传播计算 CrossEntropyLoss 时 |
| **实现方式** | 未来位置加 $-\infty$，Softmax 后权重变 0 | 目标标签设为 `ignore_index = -100` |
| **对 Prompt 的处理** | **完全可见**（回复必须依赖 Prompt 上下文） | **不计入 Loss**（不对 Prompt 求梯度） |

### 3. 如果把 Prompt 算进 Loss 或漏掉 `<|im_end|>` 会怎样？
* **Prompt 算进 Loss**：在本实验 `check_loss_mask.py` 中，单条样本 Prompt 占 **632 token（91%）**，JSON 回复仅占 **60 token（9%）**。若不 mask，91% 的梯度都在逼模型背诵系统提示词和用户提问方式，目标任务梯度被严重稀释，且浪费容量、加剧遗忘。
* **漏掉 `<|im_end|>`**：模型学不会在输出完 JSON 后停止生成，推理时会持续胡言乱语直至触发 `max_new_tokens`。

---

## 三、Prompt vs RAG vs SFT 工程选型与 RAG 原理

### 1. 三者的关系：工业界成本递进金字塔（全领域通用）
* **Prompt** 和 **RAG** 都**不修改模型权重**，属于推理侧上下文工程；只有 **SFT / LoRA** 是跑反向传播修改权重的微调。
* **选型优先级：`Prompt → RAG → SFT`**（从低成本、高灵活向高成本、重交付递进）：
  1. **Prompt**：大模型本身具备能力，只需明确规则或少量示例（Few-shot）；成本最低、迭代最快。
     * *纯 Prompt 痛点*：① 复杂约束下**效果不稳**（本实验 Base 模型在明确规则下依然 100% 吐 `<think>` 导致裸 JSON 解析失败，且 30.8% 负样本误调）；② 塞大量规则与示例导致 **token 成本和首字延迟（TTFT）暴涨**。
  2. **RAG**：解决**“不知道什么知识（What to know）”**，不解决“不会按什么格式/行为做事（How to behave）”。
  3. **必须上 SFT 的 3 个时机**：
     * **严格格式/行为对齐**：Prompt 稳不住（如严格裸 JSON Schema + 缺参拒调）；
     * **小模型降本提速（能力内化/蒸馏）**：把大模型能力固化进 4B 小模型权重，省去长 Few-shot，降延迟降成本；
     * **私有协议/领域风格**：预训练未见过的内部 DSL 或特殊调用协议。

### 2. RAG（检索增强生成）完整工作原理
核心思想：**让大模型“开卷考试”**，先检索外部参考资料塞进上下文，再生成答案。

* **离线建库（Indexing）**：
  1. **解析与切块（Parsing & Chunking）**：把长文档拆成 300–500 token 片段（留 10%–20% overlap 防断句）。
  2. **向量化（Embedding）**：用 Embedding 模型（如 BGE、Qwen-Embedding）把每个片段转为语义向量。
  3. **入向量库（Vector DB）**：存入 FAISS / Milvus / Qdrant，建立 HNSW 等近似最近邻索引。
* **在线问答（Retrieval + Generation）**：
  4. **召回 + 重排（Retrieval & Rerank）**：用户 Query 向量化后去库中召回 Top-20（工业界常用 **Hybrid Search = 向量语义检索 + BM25 关键词检索**），再用 **Reranker** 精排筛出 Top-3~5。
  5. **增强生成**：将 Top-3~5 片段拼入 Prompt，约束模型基于资料回答并附出处引用。

### 3. RAG 的 4 大典型用途与核心痛点
* **用途**：① 企业私域知识问答（随时增删改立即生效）；② 高频更新的时效信息（新闻/库存/API）；③ 强溯源低容错场景（法律/医疗/客服）；④ **Agent 专属**：**Tool RAG**（百级工具库先召回 Top-5 再交给 Function Calling 模型调用）与 **Agent 长期记忆（Memory）**。
* **核心痛点**：**80% 的瓶颈在检索而非生成（Garbage in, garbage out）**——切块破坏表格/语义、纯向量漏召回专有名词、噪声片段干扰生成。

---

## 四、曲线诊断、过拟合缓解与灾难性遗忘

### 1. 如何读 Loss 曲线？
* **欠拟合**：`train_loss` 和 `eval_loss` 都较高，模型尚未学充分。
* **正常收敛**：两者同步下降到较低水平且差距不大。
* **过拟合**：`train_loss` 继续压低，但 `eval_loss` 触底后持续回升，两者差距拉大。
  * *本实验实证*：`r=8` 跑 3 epoch 时，`eval_loss` 在 **Step 210（Epoch 1.88）触底 `0.0792`**，随后 `train_loss` 降到 `0.0105` 而 `eval_loss` 抬头至 `0.0852`；据此采用早停检查点 `ckpt-240` 合并，并在 `r=32` 消融中直接将 epoch 压至 `2.0`。

### 2. 缓解过拟合的「三板斧」（通用机器学习 ↔ 大模型微调对照）
| 维度 | 通用机器学习 / 深度学习 | LoRA SFT 微调实操 |
| :--- | :--- | :--- |
| **1. 控制训练量** | 早停（Early Stopping）、减少迭代轮数 | 盯 `eval_loss` 早停选 ckpt；SFT 通常控在 1–3 epoch |
| **2. 数据防背题** | 扩充样本量、去重、数据增强 | 合成数据去重、增加句式与参数组合多样性 |
| **3. 限制模型自由度（降容量 + 加正则）** | **降容量**：降多项式阶数、限制树深 `max_depth`/剪枝、减网络层宽<br>**加正则**：L2（岭回归）、L1（Lasso 稀疏化）、Dropout | **降容量**：减小 LoRA 秩 `r`（拧紧低秩瓶颈）<br>**加正则**：增大 `lora_dropout`（前向随机丢弃进入 $A$ 的特征）、增大 `weight_decay`（L2 惩罚防权重过大）、调小学习率 |

### 3. 灾难性遗忘：定义、测量与缓解
* **定义**：模型在微调学到新领域能力的同时，丢失了原本预训练具备的通用知识或基础能力（例如只会输出 JSON 不会正常聊天/写代码）。
* **怎么测**：
  1. **轻量通用探针**（本实验）：构造覆盖概念解释、代码、数学、改写、常识的通用 Prompt，对比 Base 与 SFT 前后回答质量；
  2. **工业定量刷榜**：在 MMLU、GSM8K、HumanEval 等通用 Benchmark 上测掉点幅度。
* **怎么防 / 缓解**：
  1. **复习（Data Replay）**：在业务微调数据中混入 5%–15% 通用指令对话数据（本实验的 `neg_chitchat` 负样本起到了部分保护作用）；
  2. **小幅度改动**：使用 LoRA（冻结 $W_0$、低秩更新）、小学习率、少 epoch，限制权重漂移；
  3. **权重插值（Model Merging / WiSE-FT）**：将原模型权重 $W_0$ 与微调后权重 $W_{\text{sft}}$ 逐元素线性加权平均：
     $$W_{\text{final}} = (1 - \lambda) W_0 + \lambda W_{\text{sft}}, \quad \lambda \in (0, 1)$$
     （对 LoRA 等价于合并时把 $\frac{\alpha}{r}$ 乘以 $\lambda$），以近乎零成本在领域精度与通用能力间找平衡点。

---

## 五、30 秒面试项目速讲框架（STAR）

> **背景与痛点**：为了解决端侧小模型（`Qwen3.5-4B`）在 Agent Function Calling 场景下纯 Prompt 格式不稳（裸 JSON 合法率 `0%`）和负样本误调高（拒调仅 `69.2%`）的问题，我独立跑通了一套 LoRA SFT 闭环。
> **核心做法**：设计 15 个带 `additionalProperties: False` 约束的工具 schema 和 3 类拒调负样本，合成并分层切分 2,138 条数据；对齐 `qwen3_5_nothink` 模板并逐 token 验证 SFT Loss Mask（前 632 token `-100`，后 60 token 及 `<|im_end|>` 算梯度）；在 4080S 上完成 `bf16` 全线性层 LoRA `r=8` 与 `r=32` 消融，通过 `eval_loss` 曲线识别 Epoch 2 后过拟合并实施早停 Merge。
> **量化结果与反思**：200 条独立测试集上 Strict Schema 合法率 `0% → 100%`，工具名准确率 `100%`，负样本拒调 `69.2% → 100%`，综合 EM 达 `94.0%`，5 类通用探针验证无明显遗忘；通过错误分析发现剩余 12 条错例全为自由文本等价差异，明确了结构化字段 EM + 自由文本语义评测的改进方向。
