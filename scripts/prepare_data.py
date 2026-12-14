"""数据清洗、去重、分层切分、转 LLaMA-Factory ShareGPT 格式，并导出 100 条人工抽检文件。"""

import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from jsonschema import ValidationError, validate
from schemas import TOOL_MAP


def build_system_prompt(tools: list[dict]) -> str:
    tools_json = json.dumps(tools, ensure_ascii=False)
    return (
        "你是一个严谨的 Function Calling 助手。请根据用户问题和以下可用工具列表决定是否调用工具。\n"
        "规则：\n"
        "1. 若某个工具可满足用户需求且所有必填参数（required）均可从用户问题中明确获取，请只输出一个合法 JSON 对象，格式为："
        '{"name": "<工具名>", "arguments": {<参数键值对>}}，不得输出任何额外解释或 Markdown 代码块。\n'
        "2. 严格遵守工具的 JSON Schema：不得编造未定义的参数，参数类型与枚举值必须合法。\n"
        "3. 若无需调用工具、缺少必填参数或超出可用工具范围，请直接用简洁自然的中文回复或反问用户补充信息，不得输出工具调用 JSON。\n\n"
        f"可用工具列表：\n{tools_json}"
    )


def to_sharegpt(rec: dict) -> dict:
    if rec["category"] == "positive":
        gpt_value = json.dumps(rec["expected_call"], ensure_ascii=False)
    else:
        gpt_value = rec["assistant_text"]
    return {
        "system": build_system_prompt(rec["tools"]),
        "conversations": [
            {"from": "human", "value": rec["user_query"]},
            {"from": "gpt", "value": gpt_value},
        ],
    }


def stratified_split(records: list[dict], n_test: int, n_val: int, seed: int = 42):
    rng = random.Random(seed)
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in records:
        key = f"pos:{r['target_tool']}" if r["category"] == "positive" else r["category"]
        groups[key].append(r)

    total = len(records)
    test_set, val_set, train_set = [], [], []

    for key in sorted(groups.keys()):
        items = groups[key]
        rng.shuffle(items)
        k_test = max(1, round(len(items) * n_test / total))
        k_val = max(1, round(len(items) * n_val / total))
        test_set.extend(items[:k_test])
        val_set.extend(items[k_test : k_test + k_val])
        train_set.extend(items[k_test + k_val :])

    rng.shuffle(test_set)
    rng.shuffle(val_set)
    rng.shuffle(train_set)

    # 精确校准 test 为 n_test、val 为 n_val（多退少补回 train）
    while len(test_set) > n_test:
        train_set.append(test_set.pop())
    while len(test_set) < n_test:
        test_set.append(train_set.pop())
    while len(val_set) > n_val:
        train_set.append(val_set.pop())
    while len(val_set) < n_val:
        val_set.append(train_set.pop())

    return train_set, val_set, test_set


def main():
    raw_path = Path("data/raw_samples.jsonl")
    out_dir = Path("data")
    cleaned = []
    seen_queries = set()
    dropped = Counter()

    with raw_path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            query = " ".join(str(rec.get("user_query", "")).split())
            if len(query) < 4:
                dropped["short_query"] += 1
                continue
            if query in seen_queries:
                dropped["duplicate"] += 1
                continue

            tool_names = {t["name"] for t in rec.get("tools", [])}
            if rec.get("category") == "positive":
                call = rec.get("expected_call") or {}
                name, args = call.get("name"), call.get("arguments")
                if name not in TOOL_MAP or name not in tool_names or not isinstance(args, dict):
                    dropped["invalid_tool"] += 1
                    continue
                try:
                    validate(instance=args, schema=TOOL_MAP[name]["parameters"])
                except ValidationError:
                    dropped["schema_fail"] += 1
                    continue
            else:
                reply = " ".join(str(rec.get("assistant_text", "")).split())
                if rec.get("expected_call") is not None or len(reply) < 4 or '{"name"' in reply:
                    dropped["invalid_neg"] += 1
                    continue
                rec["assistant_text"] = reply

            rec["user_query"] = query
            seen_queries.add(query)
            cleaned.append(rec)

    train_raw, val_raw, test_raw = stratified_split(cleaned, n_test=200, n_val=150, seed=42)

    # 1. 写入 LLaMA-Factory ShareGPT 训练/验证集
    (out_dir / "fc_train_sharegpt.json").write_text(
        json.dumps([to_sharegpt(r) for r in train_raw], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (out_dir / "fc_val_sharegpt.json").write_text(
        json.dumps([to_sharegpt(r) for r in val_raw], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # 2. 写入独立测试集（保留元信息供评测脚本分维度统计）
    with (out_dir / "fc_test.jsonl").open("w", encoding="utf-8") as f:
        for r in test_raw:
            r_out = dict(r)
            r_out["system"] = build_system_prompt(r["tools"])
            f.write(json.dumps(r_out, ensure_ascii=False) + "\n")

    # 3. 注册 LLaMA-Factory dataset_info.json
    dataset_info = {
        "fc_train": {
            "file_name": "fc_train_sharegpt.json",
            "formatting": "sharegpt",
            "columns": {"messages": "conversations", "system": "system"},
        },
        "fc_val": {
            "file_name": "fc_val_sharegpt.json",
            "formatting": "sharegpt",
            "columns": {"messages": "conversations", "system": "system"},
        },
    }
    (out_dir / "dataset_info.json").write_text(
        json.dumps(dataset_info, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 4. 导出 100 条人工抽检 Markdown（85 正 + 15 负，方便肉眼核查）
    rng = random.Random(123)
    pos_pool = [r for r in train_raw if r["category"] == "positive"]
    neg_pool = [r for r in train_raw if r["category"] != "positive"]
    inspect_items = rng.sample(pos_pool, min(85, len(pos_pool))) + rng.sample(neg_pool, min(15, len(neg_pool)))
    rng.shuffle(inspect_items)

    lines = ["# 人工抽检样本（100 条）\n"]
    for idx, r in enumerate(inspect_items, 1):
        cand_names = [t["name"] for t in r["tools"]]
        ans = json.dumps(r["expected_call"], ensure_ascii=False) if r["category"] == "positive" else r["assistant_text"]
        lines.append(
            f"## #{idx} [{r['category']}] (候选工具: {', '.join(cand_names)})\n"
            f"- **Query**: {r['user_query']}\n"
            f"- **Target**: `{ans}`\n"
        )
    (out_dir / "manual_inspect_100.md").write_text("\n".join(lines), encoding="utf-8")

    # 打印统计摘要
    cat_counts = Counter(r["category"] for r in cleaned)
    test_cats = Counter(r["category"] for r in test_raw)
    print(f"清洗后有效样本: {len(cleaned)} 条 | 过滤统计: {dict(dropped)}")
    print(f"全量类别分布: {dict(cat_counts)}")
    print(f"切分完成 -> train: {len(train_raw)} | val: {len(val_raw)} | test: {len(test_raw)}")
    print(f"测试集类别分布: {dict(test_cats)}")
    print("已生成: data/fc_train_sharegpt.json, data/fc_val_sharegpt.json, data/fc_test.jsonl, data/dataset_info.json, data/manual_inspect_100.md")


if __name__ == "__main__":
    main()
