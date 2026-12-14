"""绘制 train_loss / eval_loss 曲线，并输出失败案例与 5 条通用题灾难性遗忘对比。"""

import json
from pathlib import Path

# 1. 绘制 loss 曲线
log_path = Path("outputs/qwen3_5_4b_lora_r8/trainer_log.jsonl")
train_steps, train_losses = [], []
eval_steps, eval_losses = [], []

for line in log_path.open(encoding="utf-8"):
    if not line.strip():
        continue
    row = json.loads(line)
    if "loss" in row:
        train_steps.append(row["current_steps"])
        train_losses.append(row["loss"])
    if "eval_loss" in row:
        eval_steps.append(row["current_steps"])
        eval_losses.append(row["eval_loss"])

try:
    import matplotlib.pyplot as plt

    Path("docs").mkdir(exist_ok=True)
    plt.figure(figsize=(8, 4.5), dpi=150)
    plt.plot(train_steps, train_losses, label="train_loss", marker="o", markersize=3)
    plt.plot(eval_steps, eval_losses, label="eval_loss", marker="s", markersize=4, linewidth=2)
    best_idx = min(range(len(eval_losses)), key=lambda i: eval_losses[i])
    plt.axvline(eval_steps[best_idx], color="green", linestyle="--", alpha=0.7, label=f"min eval_loss (step {eval_steps[best_idx]})")
    plt.axvline(240, color="orange", linestyle=":", alpha=0.8, label="merged ckpt (step 240)")
    plt.xlabel("Training Steps")
    plt.ylabel("Cross-Entropy Loss")
    plt.title("Qwen3.5-4B LoRA (r=8) SFT Loss Curve")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("docs/loss_curve_r8.png")
    print("Loss 曲线已保存 -> docs/loss_curve_r8.png")
except ImportError:
    print("未安装 matplotlib，可运行 uv pip install matplotlib 后重跑以生成曲线图。")

# 2. 打印 SFT 失败案例（按错误类型抽样 5 条）
base = json.loads(Path("eval/base_eval.json").read_text(encoding="utf-8"))
sft = json.loads(Path("eval/sft_r8_eval.json").read_text(encoding="utf-8"))

print("\n================ SFT 失败案例（全部，共 %d 条）================" % len(sft["sample_failures"]))
for i, f in enumerate(sft["sample_failures"][:6], 1):
    print(f"\n[Case {i}] type={f['type']}")
    print(f"  Query: {f['query']}")
    print(f"  Gold : {json.dumps(f.get('gold'), ensure_ascii=False)}")
    print(f"  Pred : {f['pred']}")

# 3. 5 条通用题灾难性遗忘前后对比
print("\n================ 灾难性遗忘检查（Base vs SFT r=8）================")
for i, (b_item, s_item) in enumerate(zip(base["general_forgetting_check"], sft["general_forgetting_check"]), 1):
    print(f"\n--- 通用题 {i}: {b_item['prompt']} ---")
    print(f"[Base]: {b_item['response'][:220].replace(chr(10), ' ')}")
    print(f"[SFT ]: {s_item['response'][:220].replace(chr(10), ' ')}")
