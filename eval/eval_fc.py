"""Function Calling 评测脚本（支持 raw 与 normalized 双 EM、严格/宽松 Schema 合法率、拒调率与通用遗忘检查）。"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

import torch
import transformers
from jsonschema import ValidationError, validate
from llamafactory.data.template import get_template_and_fix_tokenizer
from llamafactory.hparams import DataArguments
from tqdm import tqdm
from transformers import AutoConfig, AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from schemas import TOOL_MAP

GENERAL_PROMPTS = [
    "请用两句话解释什么是 LoRA 微调，以及为什么它比全参数微调省显存。",
    "用 Python 写一个函数判断给定字符串是否为回文串，忽略大小写和空格。",
    "一个水池有进水管和出水管，单开进水管 6 小时注满，单开出水管 9 小时排空，两管同开几小时注满？请简述步骤。",
    "把下面这句话改写得更正式、简洁：'我觉得这个方案整体还行，就是后面落地的成本可能稍微有点高，得再看看。'",
    "简要说明 HTTP 状态码 401 和 403 的区别。",
]


def normalize_text(s: str) -> str:
    s = re.sub(
        r"(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日",
        lambda m: f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}",
        s,
    )
    return re.sub(r"\s+", "", s).strip().lower()


def normalize_value(v):
    if isinstance(v, str):
        return normalize_text(v)
    if isinstance(v, list):
        return [normalize_value(x) for x in v]
    if isinstance(v, dict):
        return {k: normalize_value(val) for k, val in v.items()}
    return v


def extract_relaxed_json(text: str) -> str:
    s = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", s, flags=re.S)
    if m:
        return m.group(1).strip()
    return s


def parse_and_validate(raw_text: str, candidate_tools: list[dict], strict: bool = True):
    text = raw_text.strip() if strict else extract_relaxed_json(raw_text)
    try:
        obj = json.loads(text)
    except Exception:
        return None, "json_parse_error"
    if not isinstance(obj, dict) or set(obj.keys()) != {"name", "arguments"}:
        return None, "top_level_format_error"
    name, args = obj.get("name"), obj.get("arguments")
    cand_names = {t["name"] for t in candidate_tools}
    if not isinstance(name, str) or name not in cand_names or not isinstance(args, dict):
        return None, "invalid_tool_or_args_type"
    try:
        validate(instance=args, schema=TOOL_MAP[name]["parameters"])
    except ValidationError:
        return None, "schema_validation_error"
    return {"name": name, "arguments": args}, "ok"


def generate_batch(model, tokenizer, prompt_ids_list: list[list[int]], max_new_tokens: int, batch_size: int) -> list[str]:
    outputs = []
    pad_id = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else tokenizer.eos_token_id
    im_end_id = tokenizer.convert_tokens_to_ids("<|im_end|>")
    eos_ids = list({i for i in [tokenizer.eos_token_id, im_end_id] if isinstance(i, int) and i >= 0})

    for i in tqdm(range(0, len(prompt_ids_list), batch_size), desc="Evaluating"):
        batch = prompt_ids_list[i : i + batch_size]
        max_len = max(len(x) for x in batch)
        input_ids = torch.full((len(batch), max_len), pad_id, dtype=torch.long)
        attention_mask = torch.zeros((len(batch), max_len), dtype=torch.long)
        for row, ids in enumerate(batch):
            input_ids[row, max_len - len(ids) :] = torch.tensor(ids, dtype=torch.long)
            attention_mask[row, max_len - len(ids) :] = 1

        input_ids = input_ids.to(model.device)
        attention_mask = attention_mask.to(model.device)
        with torch.no_grad():
            gen = model.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                eos_token_id=eos_ids,
                pad_token_id=pad_id,
            )
        for row in range(len(batch)):
            new_tokens = gen[row, max_len:]
            text = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
            outputs.append(text)
    return outputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, help="模型路径（Base 或 merge 后的模型）")
    parser.add_argument("--test-file", default="data/fc_test.jsonl")
    parser.add_argument("--out", required=True, help="输出评测结果 JSON 路径")
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--max-new-tokens", type=int, default=256)
    args = parser.parse_args()

    tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    template = get_template_and_fix_tokenizer(tokenizer, DataArguments(template="qwen3_5_nothink"))

    cfg = AutoConfig.from_pretrained(args.model, trust_remote_code=True)
    arch_cls = getattr(transformers, cfg.architectures[0])
    print(f"加载模型 {args.model} ({cfg.architectures[0]})...")
    model = arch_cls.from_pretrained(args.model, dtype=torch.bfloat16, trust_remote_code=True).to("cuda")
    model.eval()

    samples = [json.loads(line) for line in Path(args.test_file).open(encoding="utf-8") if line.strip()]
    prompt_ids_list = []
    for s in samples:
        msgs = [{"role": "user", "content": s["user_query"]}, {"role": "assistant", "content": ""}]
        p_ids, _ = template.encode_oneturn(tokenizer=tokenizer, messages=msgs, system=s["system"])
        prompt_ids_list.append(p_ids)

    preds = generate_batch(model, tokenizer, prompt_ids_list, args.max_new_tokens, args.batch_size)

    pos_total = neg_total = 0
    strict_valid = relaxed_valid = tool_acc = arg_em_raw = arg_em_norm = neg_correct = 0
    error_types = Counter()
    failures = []

    for s, pred in zip(samples, preds):
        if s["category"] == "positive":
            pos_total += 1
            gold = s["expected_call"]
            parsed_strict, err_strict = parse_and_validate(pred, s["tools"], strict=True)
            parsed_relaxed, _ = parse_and_validate(pred, s["tools"], strict=False)
            if parsed_relaxed is not None:
                relaxed_valid += 1
            if parsed_strict is not None:
                strict_valid += 1
                if parsed_strict["name"] == gold["name"]:
                    tool_acc += 1
                    raw_match = parsed_strict["arguments"] == gold["arguments"]
                    norm_match = normalize_value(parsed_strict["arguments"]) == normalize_value(gold["arguments"])
                    if raw_match:
                        arg_em_raw += 1
                    if norm_match:
                        arg_em_norm += 1
                    if not raw_match:
                        etype = "arg_mismatch_format_only" if norm_match else "arg_mismatch_semantic"
                        error_types[etype] += 1
                        failures.append({"type": etype, "query": s["user_query"], "gold": gold, "pred": pred})
                else:
                    error_types["wrong_tool"] += 1
                    failures.append({"type": "wrong_tool", "query": s["user_query"], "gold": gold, "pred": pred})
            else:
                error_types[err_strict] += 1
                failures.append({"type": err_strict, "query": s["user_query"], "gold": gold, "pred": pred})
        else:
            neg_total += 1
            parsed_relaxed, _ = parse_and_validate(pred, s["tools"], strict=False)
            looks_like_call = parsed_relaxed is not None or ('"name"' in pred and '"arguments"' in pred)
            if not looks_like_call and len(pred.strip()) > 0:
                neg_correct += 1
            else:
                error_types["false_positive_call"] += 1
                failures.append({"type": "false_positive_call", "category": s["category"], "query": s["user_query"], "pred": pred})

    gen_prompts_ids = []
    for q in GENERAL_PROMPTS:
        msgs = [{"role": "user", "content": q}, {"role": "assistant", "content": ""}]
        p_ids, _ = template.encode_oneturn(tokenizer=tokenizer, messages=msgs, system="你是一个乐于助人的 AI 助手。")
        gen_prompts_ids.append(p_ids)
    gen_outputs = generate_batch(model, tokenizer, gen_prompts_ids, max_new_tokens=256, batch_size=5)

    metrics = {
        "model": args.model,
        "pos_total": pos_total,
        "neg_total": neg_total,
        "strict_schema_valid_rate": round(strict_valid / pos_total * 100, 2),
        "relaxed_schema_valid_rate": round(relaxed_valid / pos_total * 100, 2),
        "tool_name_accuracy": round(tool_acc / pos_total * 100, 2),
        "arg_exact_match_raw": round(arg_em_raw / pos_total * 100, 2),
        "arg_exact_match_norm": round(arg_em_norm / pos_total * 100, 2),
        "neg_refusal_accuracy": round(neg_correct / neg_total * 100, 2),
        "overall_exact_match_raw": round((arg_em_raw + neg_correct) / (pos_total + neg_total) * 100, 2),
        "overall_exact_match_norm": round((arg_em_norm + neg_correct) / (pos_total + neg_total) * 100, 2),
        "error_breakdown": dict(error_types),
    }

    report = {
        "metrics": metrics,
        "sample_failures": failures[:15],
        "general_forgetting_check": [{"prompt": q, "response": r} for q, r in zip(GENERAL_PROMPTS, gen_outputs)],
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n================ 评测结果 ================")
    for k, v in metrics.items():
        print(f"{k:28s}: {v}")
    print(f"完整报告已保存 -> {args.out}")


if __name__ == "__main__":
    main()
