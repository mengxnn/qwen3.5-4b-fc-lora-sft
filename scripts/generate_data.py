"""批量合成 Function Calling SFT 原始数据（支持断点续跑 + JSON Schema 实时校验）。"""

import argparse
import json
import os
import random
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from jsonschema import ValidationError, validate
from openai import OpenAI
from tqdm import tqdm

from schemas import TOOL_MAP, TOOLS

LOCK = threading.Lock()


def sample_candidate_tools(target_tool: str | None, rng: random.Random) -> list[dict]:
    k = rng.randint(3, 5)
    if target_tool is None:
        return rng.sample(TOOLS, k)
    others = [t for t in TOOLS if t["name"] != target_tool]
    chosen = [TOOL_MAP[target_tool]] + rng.sample(others, k - 1)
    rng.shuffle(chosen)
    return chosen


def build_prompt(category: str, target_tool: str | None, tools: list[dict], batch_size: int) -> str:
    tools_str = json.dumps(tools, ensure_ascii=False)
    if category == "positive":
        tool_spec = json.dumps(TOOL_MAP[target_tool], ensure_ascii=False)
        return f"""你是高质量 Function Calling 训练数据构造专家。请严格围绕目标工具 `{target_tool}` 生成 {batch_size} 条中文（可自然夹杂英文术语/代码）用户请求与标准工具调用。

目标工具 schema：
{tool_spec}

要求：
1. 每条 `user_query` 表达方式、场景、口吻、具体实体（日期/城市/人名/服务名/参数组合）必须多样化，覆盖仅填必填参数和同时填部分选填参数的情况。
2. `expected_call` 必须严格符合目标工具 schema：不得编造 schema 未定义的参数；必填参数必须齐全且都能从 `user_query` 中直接推出（日期统一为 2026 年 12 月至 2027 年 3 月之间的具体日期）；enum 和类型必须完全合法。
3. 只输出一个 JSON 对象，格式如下：
{{"samples": [{{"user_query": "...", "expected_call": {{"name": "{target_tool}", "arguments": {{...}}}}}}]}}"""

    if category == "neg_missing_param":
        tool_spec = json.dumps(TOOL_MAP[target_tool], ensure_ascii=False)
        return f"""你是高质量 Function Calling 负样本构造专家。请针对工具 `{target_tool}` 生成 {batch_size} 条「缺少至少一个必填参数、因此不应直接调用工具」的中文样本。

目标工具 schema：
{tool_spec}

要求：
1. 用户意图明显想用 `{target_tool}`，但刻意遗漏了 required 列表里的至少 1 个必填参数。
2. `expected_call` 必须为 null；`assistant_text` 应礼貌、简洁地反问用户补充缺失的必填参数，不得输出 JSON 或假装调用工具。
3. 表达方式和缺失的参数组合要多样化。只输出一个 JSON 对象：
{{"samples": [{{"user_query": "...", "expected_call": null, "assistant_text": "..."}}]}}"""

    if category == "neg_out_of_scope":
        return f"""你是高质量 Function Calling 负样本构造专家。当前系统仅提供以下候选工具：
{tools_str}

请生成 {batch_size} 条「用户希望执行某项操作或查询，但上述候选工具都无法完成」的中文样本（例如点外卖、控制空调、删库、查快递、修改密码、买电影票等超出候选工具边界的请求）。

要求：
1. `expected_call` 必须为 null；`assistant_text` 应简洁说明当前工具不支持该操作，不得强行套用无关工具。
2. 只输出一个 JSON 对象：
{{"samples": [{{"user_query": "...", "expected_call": null, "assistant_text": "..."}}]}}"""

    # neg_chitchat
    return f"""你是高质量 Function Calling 负样本构造专家。当前系统虽然挂载了一些外部工具，但请生成 {batch_size} 条「纯通用知识问答、概念解释、代码讨论或日常闲聊，完全不需要调用任何外部工具」的中文样本。

要求：
1. `expected_call` 必须为 null；`assistant_text` 直接给出简洁、准确的自然语言回答（30-120 字）。
2. 只输出一个 JSON 对象：
{{"samples": [{{"user_query": "...", "expected_call": null, "assistant_text": "..."}}]}}"""


def validate_item(item: dict, category: str, target_tool: str | None, tools: list[dict]) -> dict | None:
    if not isinstance(item, dict):
        return None
    query = str(item.get("user_query", "")).strip()
    if len(query) < 4:
        return None

    tool_names = {t["name"] for t in tools}

    if category == "positive":
        call = item.get("expected_call")
        if not isinstance(call, dict):
            return None
        name = call.get("name")
        args = call.get("arguments")
        if name != target_tool or name not in tool_names or not isinstance(args, dict):
            return None
        try:
            validate(instance=args, schema=TOOL_MAP[name]["parameters"])
        except ValidationError:
            return None
        return {
            "category": category,
            "target_tool": target_tool,
            "tools": tools,
            "user_query": query,
            "expected_call": {"name": name, "arguments": args},
            "assistant_text": None,
        }
    else:
        if item.get("expected_call") is not None:
            return None
        reply = str(item.get("assistant_text", "")).strip()
        if len(reply) < 4 or '{"name"' in reply:
            return None
        return {
            "category": category,
            "target_tool": target_tool,
            "tools": tools,
            "user_query": query,
            "expected_call": None,
            "assistant_text": reply,
        }


def run_task(client: OpenAI, model: str, category: str, target_tool: str | None, batch_size: int, seed: int) -> list[dict]:
    rng = random.Random(seed)
    tools = sample_candidate_tools(target_tool, rng)
    prompt = build_prompt(category, target_tool, tools, batch_size)
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.9,
            response_format={"type": "json_object"},
            timeout=60,
        )
        content = resp.choices[0].message.content or "{}"
        data = json.loads(content)
        raw_list = data.get("samples", [])
        if not isinstance(raw_list, list):
            return []
    except Exception:
        return []

    valid = []
    for item in raw_list:
        # 每条样本单独重抽干扰工具（保持 target_tool 在内），增加候选列表多样性
        item_tools = sample_candidate_tools(target_tool, rng) if category != "neg_out_of_scope" else tools
        rec = validate_item(item, category, target_tool, item_tools)
        if rec is not None:
            valid.append(rec)
    return valid


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/raw_samples.jsonl")
    parser.add_argument("--target-total", type=int, default=2050, help="目标有效样本总数（含正负样本）")
    parser.add_argument("--batch-size", type=int, default=8, help="单次 API 调用生成条数")
    parser.add_argument("--workers", type=int, default=8, help="并发线程数")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    api_key = os.getenv("LLM_API_KEY") or os.getenv("DEEPSEEK_API_KEY") or os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
    model = os.getenv("LLM_MODEL", "deepseek-chat")
    if not api_key:
        raise SystemExit("请先设置环境变量 LLM_API_KEY（或 DEEPSEEK_API_KEY / OPENAI_API_KEY）")

    client = OpenAI(api_key=api_key, base_url=base_url)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # 读取已有样本实现断点续跑与去重
    seen_queries: set[str] = set()
    counts: dict[str, int] = {}
    existing = 0
    if out_path.exists():
        with out_path.open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line)
                seen_queries.add(rec["user_query"])
                key = f"pos:{rec['target_tool']}" if rec["category"] == "positive" else rec["category"]
                counts[key] = counts.get(key, 0) + 1
                existing += 1

    # 规划目标配额：85% 正样本均分到 15 个工具，15% 负样本均分到 3 类
    pos_total = int(args.target_total * 0.85)
    neg_total = args.target_total - pos_total
    per_tool = max(1, pos_total // len(TOOLS))
    per_neg = max(1, neg_total // 3)

    tasks: list[tuple[str, str | None]] = []
    for t in TOOLS:
        need = max(0, per_tool - counts.get(f"pos:{t['name']}", 0))
        batches = (need + args.batch_size - 1) // args.batch_size
        tasks.extend([("positive", t["name"])] * max(0, batches + (1 if need > 0 else 0)))

    for neg_cat in ["neg_missing_param", "neg_out_of_scope", "neg_chitchat"]:
        need = max(0, per_neg - counts.get(neg_cat, 0))
        batches = (need + args.batch_size - 1) // args.batch_size
        for i in range(max(0, batches + (1 if need > 0 else 0))):
            t_name = TOOLS[i % len(TOOLS)]["name"] if neg_cat == "neg_missing_param" else None
            tasks.append((neg_cat, t_name))

    if not tasks:
        print(f"已有 {existing} 条样本，已满足目标配额。")
        return

    print(f"使用模型: {model} ({base_url}) | 已有: {existing} 条 | 本次计划调度 {len(tasks)} 个生成批次...")
    added = 0
    with out_path.open("a", encoding="utf-8") as fout, ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [
            pool.submit(run_task, client, model, cat, t_name, args.batch_size, args.seed + idx)
            for idx, (cat, t_name) in enumerate(tasks)
        ]
        for fut in tqdm(as_completed(futures), total=len(futures), desc="Synthesizing"):
            recs = fut.result()
            with LOCK:
                for rec in recs:
                    if rec["user_query"] in seen_queries:
                        continue
                    seen_queries.add(rec["user_query"])
                    fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    added += 1
                fout.flush()

    print(f"完成！本次新增有效样本 {added} 条，文件总计 {existing + added} 条 -> {out_path}")


if __name__ == "__main__":
    main()
