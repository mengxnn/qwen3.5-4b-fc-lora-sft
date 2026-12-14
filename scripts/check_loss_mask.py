"""直接调用 LLaMA-Factory 的 qwen3_5_nothink 模板，打印单条样本的 input_ids 与 labels，验证 SFT loss mask。"""

import json
from transformers import AutoTokenizer
from llamafactory.data.template import get_template_and_fix_tokenizer
from llamafactory.hparams import DataArguments


def main():
    model_path = "models/Qwen3.5-4B"
    tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
    template = get_template_and_fix_tokenizer(tokenizer, DataArguments(template="qwen3_5_nothink"))

    train_data = json.loads(open("data/fc_train_sharegpt.json", encoding="utf-8").read())
    # 找第一条正样本（输出 JSON 的）
    sample = next(s for s in train_data if s["conversations"][1]["value"].startswith("{"))

    messages = [
        {"role": "user", "content": sample["conversations"][0]["value"]},
        {"role": "assistant", "content": sample["conversations"][1]["value"]},
    ]
    prompt_ids, response_ids = template.encode_oneturn(
        tokenizer=tokenizer, messages=messages, system=sample["system"]
    )

    input_ids = prompt_ids + response_ids
    labels = [-100] * len(prompt_ids) + response_ids

    print(f"Total tokens   : {len(input_ids)}")
    print(f"Prompt tokens  : {len(prompt_ids)} (labels 全为 -100，不计入 loss)")
    print(f"Response tokens: {len(response_ids)} (labels == input_ids，计入 loss)")
    print("\n--- 边界 Token 逐项检查（Prompt 末尾 15 个 + Response 全部）---")
    start = max(0, len(prompt_ids) - 15)
    for idx in range(start, len(input_ids)):
        tid = input_ids[idx]
        lbl = labels[idx]
        tok_str = tokenizer.decode([tid], skip_special_tokens=False)
        flag = "MASK(-100)" if lbl == -100 else "LOSS      "
        print(f"[{idx:4d}] {flag} | id={tid:7d} | label={lbl:7d} | {tok_str!r}")

    print("\n--- 计入 Loss 的完整文本（含特殊结束符）---")
    print(repr(tokenizer.decode(response_ids, skip_special_tokens=False)))


if __name__ == "__main__":
    main()
