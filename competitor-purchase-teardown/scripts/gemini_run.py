#!/usr/bin/env python3
"""Run a draft prompt on Gemini with a JSON schema, to test an inferred prompt against the real output.

  gemini_run.py --prompt draft.md --vars vars.json --schema schema.json --out gen.json [--model M]
                [--max-tokens 32000] [--temperature 1.0]

- {key} placeholders in the prompt are replaced from vars.json (values that are not strings are dumped as JSON).
- The key comes from GEMINI_API_KEY and goes in a header; it is never printed.
- Thinking is off (thinkingBudget 0), matching services whose cost records show 0 thinking tokens.
- Prints finishReason and usageMetadata. MAX_TOKENS means raise --max-tokens.
"""
import argparse
import json
import os
import sys
import time
import urllib.request


def fill(template, values):
    for k, v in values.items():
        template = template.replace("{" + k + "}", v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
    return template


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--vars", required=True)
    ap.add_argument("--schema", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="gemini-3.8-flash")
    ap.add_argument("--max-tokens", type=int, default=32000)
    ap.add_argument("--temperature", type=float, default=1.0)
    a = ap.parse_args()
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("GEMINI_API_KEY is not set")
    with open(a.prompt) as f:
        template = f.read()
    with open(a.vars) as f:
        values = json.load(f)
    with open(a.schema) as f:
        schema = json.load(f)
    body = {
        "contents": [{"role": "user", "parts": [{"text": fill(template, values)}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": schema,
            "maxOutputTokens": a.max_tokens,
            "temperature": a.temperature,
            "thinkingConfig": {"thinkingBudget": 0},
        },
    }
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{a.model}:generateContent",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    t = time.time()
    with urllib.request.urlopen(req, timeout=600) as r:
        res = json.load(r)
    cand = res["candidates"][0]
    text = cand["content"]["parts"][0]["text"]
    print("finish", cand.get("finishReason"), "sec", round(time.time() - t, 1), "usage", res.get("usageMetadata"))
    try:
        out = json.loads(text)
    except json.JSONDecodeError:
        with open(a.out + ".raw.txt", "w") as f:
            f.write(text)
        sys.exit(f"output is not JSON; raw text saved to {a.out}.raw.txt")
    with open(a.out, "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
