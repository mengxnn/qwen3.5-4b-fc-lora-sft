"""极轻量 Cold-Start LoRA SFT：用 30 条双工具链 + 15 条单工具回放注入 JSON 数组先验（约 2 分钟）。"""

import json
import random
from pathlib import Path

import torch
import transformers
from peft import LoraConfig, get_peft_model
from transformers import AutoConfig, AutoTokenizer

BASE_MODEL = "outputs/qwen3_5_4b_fc_r32_merged"
OUT_DIR = "outputs/qwen3_5_4b_coldstart_merged"


def main():
    rng = random.Random(42)
    hard_train = [json.loads(l) for l in Path("data/fc_hard_train.jsonl").open(encoding="utf-8") if l.strip()]
    dual_samples = [r for r in hard_train if r["category"] == "dual_tool_chain"]
    rng.shuffle(dual_samples)
    dual_30 = dual_samples[:30]

    # 混入 15 条原 SFT 单工具/负样本做轻量 Data Replay 防遗忘
    orig_train = json.loads(Path("data/fc_train_sharegpt.json").read_text(encoding="utf-8"))
    replay_15 = rng.sample(orig_train, 15)

    train_pairs = []
    for r in dual_30:
        train_pairs.append((r["system"], r["user_query"], json.dumps(r["expected_calls"], ensure_ascii=False)))
    for r in replay_15:
        train_pairs.append((r["system"], r["conversations"][0]["value"], r["conversations"][1]["value"]))

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
    cfg = AutoConfig.from_pretrained(BASE_MODEL, trust_remote_code=True)
    model = getattr(transformers, cfg.architectures[0]).from_pretrained(
        BASE_MODEL, dtype=torch.bfloat16, trust_remote_code=True, use_kernels=False
    ).to("cuda")

    model.gradient_checkpointing_enable()
    model.enable_input_require_grads()

    lora_cfg = LoraConfig(
        r=8,
        lora_alpha=16,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora_cfg)
    model.train()

    optimizer = torch.optim.AdamW(model.parameters(), lr=5e-5, weight_decay=0.01)
    grad_accum = 4
    epochs = 2
    step = 0

    for ep in range(epochs):
        rng.shuffle(train_pairs)
        optimizer.zero_grad()
        total_loss = 0.0
        for idx, (sys_p, user_q, ans) in enumerate(train_pairs, 1):
            prompt = (
                f"<|im_start|>system\n{sys_p}<|im_end|>\n"
                f"<|im_start|>user\n{user_q}<|im_end|>\n"
                f"<|im_start|>assistant\n"
            )
            target = f"{ans}<|im_end|>\n"
            p_ids = tokenizer.encode(prompt, add_special_tokens=False)
            t_ids = tokenizer.encode(target, add_special_tokens=False)

            input_ids = torch.tensor([p_ids + t_ids], dtype=torch.long, device="cuda")
            labels = torch.tensor([[-100] * len(p_ids) + t_ids], dtype=torch.long, device="cuda")

            loss = model(input_ids=input_ids, labels=labels).loss / grad_accum
            loss.backward()
            total_loss += loss.item() * grad_accum

            if idx % grad_accum == 0 or idx == len(train_pairs):
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                optimizer.zero_grad()
                step += 1
        print(f"Epoch {ep + 1}/{epochs} | avg_loss={total_loss / len(train_pairs):.4f} | steps={step}")

    print(f"正在合并 Cold-Start LoRA -> {OUT_DIR} ...")
    merged = model.merge_and_unload()
    merged.save_pretrained(OUT_DIR)
    tokenizer.save_pretrained(OUT_DIR)
    print("Cold-Start 模型保存完成！")


if __name__ == "__main__":
    main()
