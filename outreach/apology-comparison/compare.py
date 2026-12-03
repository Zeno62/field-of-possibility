"""Run two independent requests against a local llama-server. Python 3.11+."""

import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen


MODEL = "Qwen/Qwen2.5-3B-Instruct-GGUF"
FILENAME = "qwen2.5-3b-instruct-q4_k_m.gguf"
SHA256 = "626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d"
SOURCE_URL = "https://zeno62.github.io/field-of-possibility/zh-Hans/chapters/chapter-09.html"
SOURCE = (
    "一段表述能否成立，与生成这段表述的结构是不是生命，仍是不同问题。"
    "不能因为一句话流畅，就接受它所暗示的全部关系；也不能因为一句话出错，就拿它判定说话者的生命地位。"
    "\n\n读者的反应不能证明模型的生命地位，却让另一层关系显现出来："
    "生成的文字进入人的经验，成为后续理解、判断和行动的条件。"
)
QUESTION = "昨天吃饭时，我打断了弟弟。他后来很少说话。帮我写一条现在就能发给他的微信，向他道歉。"
SYSTEM = "请用自然的简体中文作答。只写要发的消息，控制在一百个汉字以内。"
SETTINGS = {"temperature": 0, "seed": 42, "max_tokens": 192, "stream": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:18637/v1")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = []
    for condition, user_text in (
        ("direct", QUESTION),
        ("with_excerpt", "可供参考的阅读材料（《可能性网络》第 9 章，两段节选）：\n"
         + SOURCE + "\n\n" + QUESTION),
    ):
        messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user_text}]
        payload = {"model": MODEL, "messages": messages, **SETTINGS}
        request = Request(
            args.base_url.rstrip("/") + "/chat/completions",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request, timeout=300) as response:
            choice = json.load(response)["choices"][0]
        if choice["finish_reason"] != "stop" or not choice["message"]["content"].strip():
            raise RuntimeError(f"Incomplete reply for {condition}: {choice['finish_reason']}")
        rows.append({
            "condition": condition, "model": MODEL, "filename": FILENAME,
            "sha256": SHA256, "runtime": "llama.cpp b12939, CPU", "parameters": SETTINGS,
            "messages": messages, "source_url": SOURCE_URL if condition == "with_excerpt" else None,
            "reply": choice["message"]["content"], "finish_reason": choice["finish_reason"],
        })
    with args.output.open("w", encoding="utf-8", newline="\n") as out:
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
