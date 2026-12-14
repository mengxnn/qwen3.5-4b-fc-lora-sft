# Function Calling 格式 SFT 实验记录（Qwen3.5-4B + LoRA）

## 1. 实验目标与背景
针对 Agent 场景中端侧小模型（`Qwen3.5-4B`）在纯 Prompt 约束下**输出格式不稳定**及**负样本高频误调工具**的问题，构建覆盖 15 个工具与 3 类拒调场景的 Function Calling 数据集，通过 LLaMA-Factory 完成 LoRA SFT、`r=8` vs `r=32` 消融及灾难性遗忘检查，打通「数据合成 → Loss Mask 验证 → 训练诊断 → Merge 评测」完整闭环。

## 2. 数据与训练配置
* **工具与数据**：设计 15 个工具 JSON Schema（全量启用 `additionalProperties: False` 拦截幻觉参数），涵盖日程、生活服务、研发运维、知识库 4 大类；通过 DeepSeek API 合成并经 `jsonschema` 校验清洗得 **2,138 条**有效样本（每条随机配置 3–5 个候选工具模拟路由，含约 13% 三类负样本：闲聊 / 缺必填参 / 超能力范围）。
* **分层切分**：按工具及负样本类别分层切分为 `train 1,788 / val 150 / test 200`（`test` 全程隔离）。
* **模板与 Loss Mask**：采用 `qwen3_5_nothink` 模板；通过 `scripts/check_loss_mask.py` 逐 token 验证前 632 个 prompt token `label = -100`（`CrossEntropyLoss` 忽略），仅对后 60 个 JSON 回复及 `<|im_end|>` 计算梯度。
* **硬件与超参**：单卡 RTX 4080 Super（32GB），`bf16` 无量化；`lora_target: all`（每层 7 个线性层），冻结视觉塔；有效 batch size = 16，`lr = 1e-4`，cosine 调度，warmup 0.1。

## 3. 核心评测结果对比（200 条独立测试集）

| 模型版本 | Strict Schema 合法率 | Relaxed Schema 合法率 | 工具名准确率 | 参数 Exact Match | 负样本拒调率 | 综合 Exact Match |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Base (`Qwen3.5-4B`) | 0.00% | 96.55% | 0.00% (strict) | 0.00% (strict) | 69.23% (18/26) | 9.00% |
| LoRA `r=8` (`ckpt-240`, 2.14 ep) | 98.85% | 98.85% | 98.85% | 92.53% | **100.00%** (26/26) | 93.50% |
| LoRA `r=32` (`2.0 ep`) | **100.00%** | **100.00%** | **100.00%** | **93.10%** | **100.00%** (26/26) | **94.00%** |

## 4. 曲线诊断与消融发现
![Loss Curve](docs/loss_curve_r8.png)
* **过拟合诊断与早停**：`r=8` 在 `3.0 epoch` 训练中，`eval_loss` 于 Step 210（Epoch 1.88）触底 `0.0792`，随后 `train_loss` 继续跌至 `0.0105` 而 `eval_loss` 回升至 `0.0852`，呈现典型轻度过拟合。据此选取最优区间检查点 `checkpoint-240`（`eval_loss=0.0819`）合并，并在 `r=32` 消融中直接将 epoch 缩减至 `2.0`（最终 `eval_loss=0.0813`）。
* **`r=8` vs `r=32` 消融结论**：`r=8` 已以 1/4 可训练参数取得 93.5% 综合 EM；`r=32` 进一步消除了最后 2 条结构性错误（解析错与参数幻觉），实现 **100% Schema 合法率与 100% 工具名准确率**。

## 5. 失败案例与灾难性遗忘检查
* **失败案例分析**：
  1. *自由文本等价差异（`r=8` 占 11/13，`r=32` 占 12/12）*：如 `search_knowledge_base` 的 `query` 参数在空格或日期格式上与标注略有差异（`"2027-03-02"` vs `"2027年3月2日"`），语义完全正确——暴露了纯字符串 Exact Match 对自由文本参数过于严苛，生产评测应区分结构化字段（EM）与自由文本字段（语义/LLM-as-a-judge）。
  2. *Schema 参数幻觉（仅在 `r=8` 出现 1 例，`r=32` 清零）*：`book_hotel` 样本中模型额外编造了 schema 未定义的 `"name": "李女士"`，被 `additionalProperties: False` 精准拦截。
  3. *Base 负样本误调（Base 占 8/26，SFT 后清零）*：未微调模型在缺必填参或超边界请求下强行编造参数调用工具。
* **灾难性遗忘检查**：在 5 条通用 Prompt（LoRA 原理、Python 回文代码、工程数学题、公文改写、HTTP 401/403 辨析）上对比 Base 与 SFT 输出，微调后回答准确简洁、无 JSON 格式污染，未观察到明显通用能力退化。

## 6. 简历参考写法（可直接精简使用）
> **基于 LoRA SFT 的端侧 Function Calling 能力微调（Qwen3.5-4B）**
> * 设计 15 个多类型工具 JSON Schema 与 3 类负样本拒调场景，构建并清洗 2,138 条分层数据集；基于 LLaMA-Factory 验证 `qwen3_5_nothink` 模板与 SFT Loss Mask，在单卡 4080S 完成 `bf16` 全线性层 LoRA SFT 与 `r=8/32` 消融。
> * 通过 `eval_loss` 曲线识别 Epoch 2 后过拟合并实施早停 Merge；200 条独立测试集上 Strict JSON Schema 合法率由 **0% → 100%**，负样本拒调准确率由 **69.2% → 100%**，综合 Exact Match 达 **94.0%**，且 5 类通用探针验证无明显灾难性遗忘。
