"""TRL GRPOTrainer + LoRA（v2：防格式降级 Reward Hacking + 按调用粒度稠密可验证奖励）。"""

import argparse
import json
import re
import sys
from pathlib import Path

import torch
import transformers
from datasets import Dataset
from jsonschema import ValidationError, validate
from peft import LoraConfig
from transformers import AutoConfig, AutoTokenizer
from trl import GRPOConfig, GRPOTrainer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from schemas import TOOL_MAP


def normalize_value(v):
    if isinstance(v, str):
        v = re.sub(
            r"(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日",
            lambda m: f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}",
            v,
        )
        return re.sub(r"\s+", "", v).strip().lower()
    if isinstance(v, list):
        return [normalize_value(x) for x in v]
    if isinstance(v, dict):
        return {k: normalize_value(val) for k, val in v.items()}
    return v


def canonical_call(c: dict) -> tuple[str, str]:
    return (c["name"], json.dumps(normalize_value(c["arguments"]), sort_keys=True, ensure_ascii=False))


def score_single_completion(text: str, category: str, tools_json: str, expected_json: str) -> float:
    text = text.strip()
    if not text:
        return -0.5

    tools = json.loads(tools_json)
    cand_names = {t["name"] for t in tools}

    # --- 1. 负样本：边界拒调 ---
    if category == "boundary_refusal":
        looks_like_call = ('"name"' in text and '"arguments"' in text)
        try:
            obj = json.loads(text)
            if isinstance(obj, (dict, list)):
                looks_like_call = True
        except Exception:
            pass
        if looks_like_call:
            return -1.0
        if 6 <= len(text) <= 200:
            return 1.2
        return 0.2

    # --- 2. 正样本：双工具链 / 参数歧义 ---
    expected_calls = json.loads(expected_json)
    expect_multi = (category == "dual_tool_chain")

    try:
        obj = json.loads(text)
    except Exception:
        return -0.5

    if expect_multi:
        # 严格禁止格式降级：必须为等长 JSON 数组，否则直接负分惩罚（堵死 Reward Hacking）
        if not isinstance(obj, list) or len(obj) != len(expected_calls):
            return -0.5
        calls = obj
    else:
        if isinstance(obj, dict):
            calls = [obj]
        elif isinstance(obj, list) and len(obj) == 1 and isinstance(obj[0], dict):
            calls = obj
        else:
            return -0.5

    valid_calls = []
    reward = 0.0
    for c in calls:
        if not isinstance(c, dict) or set(c.keys()) != {"name", "arguments"}:
            reward -= 0.3
            continue
        name, args = c.get("name"), c.get("arguments")
        if not isinstance(name, str) or name not in cand_names or not isinstance(args, dict):
            reward -= 0.4
            continue
        allowed_keys = set(TOOL_MAP[name]["parameters"]["properties"].keys())
        if set(args.keys()) - allowed_keys:
            reward -= 0.5  # 幻觉参数负分重罚
            continue
        try:
            validate(instance=args, schema=TOOL_MAP[name]["parameters"])
            reward += 0.3 if expect_multi else 0.4
            valid_calls.append({"name": name, "arguments": args})
        except ValidationError:
            reward -= 0.2

    if len(valid_calls) == len(expected_calls):
        if sorted(c["name"] for c in valid_calls) == sorted(c["name"] for c in expected_calls):
            reward += 0.5
            # 按单个调用精确匹配给稠密奖励（每匹配 1 个调用加分，全对满分 2.0）
            gold_set = [canonical_call(c) for c in expected_calls]
            pred_set = [canonical_call(c) for c in valid_calls]
            matched = 0
            gold_rem = list(gold_set)
            for p in pred_set:
                if p in gold_rem:
                    matched += 1
                    gold_rem.remove(p)
            per_match = 0.45 if expect_multi else 1.1
            reward += matched * per_match

    return round(float(reward), 4)


def fc_reward_func(completions, category, tools_json, expected_json, **kwargs):
    rewards = []
    for comp, cat, t_json, e_json in zip(completions, category, tools_json, expected_json):
        text = comp[0]["content"] if isinstance(comp, list) else str(comp)
        rewards.append(score_single_completion(text, cat, t_json, e_json))
    return rewards


def build_dataset(path: str) -> Dataset:
    rows = []
    for line in Path(path).open(encoding="utf-8"):
        if not line.strip():
            continue
        r = json.loads(line)
        prompt_text = (
            f"<|im_start|>system\n{r['system']}<|im_end|>\n"
            f"<|im_start|>user\n{r['user_query']}<|im_end|>\n"
            f"<|im_start|>assistant\n"
        )
        rows.append(
            {
                "prompt": prompt_text,
                "category": r["category"],
                "tools_json": json.dumps(r["tools"], ensure_ascii=False),
                "expected_json": json.dumps(r["expected_calls"], ensure_ascii=False),
            }
        )
    return Dataset.from_list(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="outputs/qwen3_5_4b_coldstart_merged")
    parser.add_argument("--train-file", default="data/fc_hard_train.jsonl")
    parser.add_argument("--output-dir", default="outputs/qwen3_5_4b_grpo_v2")
    parser.add_argument("--max-steps", type=int, default=-1)
    parser.add_argument("--epochs", type=float, default=2.0)
    parser.add_argument("--lr", type=float, default=1e-5)
    parser.add_argument("--beta", type=float, default=0.02)
    parser.add_argument("--num-generations", type=int, default=4)
    parser.add_argument("--temperature", type=float, default=1.0)
    args = parser.parse_args()

    tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "left"

    cfg = AutoConfig.from_pretrained(args.model, trust_remote_code=True)
    print(f"加载起点模型 {args.model} ({cfg.architectures[0]})...")
    model = getattr(transformers, cfg.architectures[0]).from_pretrained(
        args.model, dtype=torch.bfloat16, trust_remote_code=True, use_kernels=False
    )

    peft_config = LoraConfig(
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )

    train_dataset = build_dataset(args.train_file)

    grpo_args = GRPOConfig(
        output_dir=args.output_dir,
        learning_rate=args.lr,
        per_device_train_batch_size=args.num_generations,
        gradient_accumulation_steps=4,
        num_generations=args.num_generations,
        max_completion_length=256,
        beta=args.beta,
        bf16=True,
        gradient_checkpointing=True,
        num_train_epochs=args.epochs,
        max_steps=args.max_steps,
        logging_steps=1,
        save_strategy="steps",
        save_steps=60,
        save_total_limit=2,
        report_to="none",
        temperature=args.temperature,
    )

    trainer = GRPOTrainer(
        model=model,
        processing_class=tokenizer,
        reward_funcs=fc_reward_func,
        args=grpo_args,
        train_dataset=train_dataset,
        peft_config=peft_config,
    )

    trainer.train()
    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    Path(args.output_dir, "grpo_log.json").write_text(
        json.dumps(trainer.state.log_history, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"GRPO v2 训练完成 -> {args.output_dir}")


if __name__ == "__main__":
    main()
