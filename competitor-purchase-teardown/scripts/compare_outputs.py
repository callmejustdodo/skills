#!/usr/bin/env python3
"""Compare the shape of real outputs with generated ones, to judge an inferred prompt.

  compare_outputs.py --real real1.json [--real real2.json] --gen gen1.json [--gen ...]
                     [--claims claims.json] [--chars 6000]

For every long text field (40+ characters) it measures: paragraphs (blank-line split), bold spans (**...**),
length, and the length of short sibling fields named title/head/label. It then prints text similarity
(difflib ratio on the first --chars characters) between each generated file and the first real one, and
between the two real ones when there are two: that real-vs-real figure is the ceiling to aim at, since the
same prompt run twice does not reproduce itself.

claims.json maps a label to a regex for a specific conclusion in the real output ("금 결핍": "금.{0,6}(없|부족)");
the report shows which conclusions each file reached.
"""
import argparse
import difflib
import json
import re


def texts(node, key=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from texts(v, k)
    elif isinstance(node, list):
        for v in node:
            yield from texts(v, key)
    elif isinstance(node, str):
        yield key, node


def metrics(doc):
    long_ = [t for k, t in texts(doc) if len(t) >= 40]
    short = [t for k, t in texts(doc) if k.lower() in ("title", "head", "label") and len(t) < 40]
    paras = [len([p for p in t.split("\n\n") if p.strip()]) for t in long_]
    bolds = [t.count("**") // 2 for t in long_]
    lens = [len(t) for t in long_]
    rng = lambda xs: (min(xs), max(xs)) if xs else None
    return {
        "fields": len(long_),
        "paragraphs": rng(paras),
        "bold": rng(bolds),
        "length": rng(lens),
        "title_length": rng([len(t) for t in short]),
        "chars": sum(lens),
    }


def full_text(doc):
    return "\n".join(t for _, t in texts(doc))


def sim(a, b, n):
    return round(difflib.SequenceMatcher(None, a[:n], b[:n], autojunk=False).ratio(), 3)


def compare(real, gen, claims=None, n=6000):
    claims = claims or {}
    rows = [(f"real-{i + 1}", d) for i, d in enumerate(real)] + [(f"gen-{i + 1}", d) for i, d in enumerate(gen)]
    report = {}
    for name, d in rows:
        t = full_text(d)
        report[name] = {**metrics(d), "claims": [k for k, rx in claims.items() if re.search(rx, t)]}
    base = full_text(real[0])
    if len(real) > 1:
        report["sim real-1~real-2"] = sim(base, full_text(real[1]), n)
    for i, d in enumerate(gen):
        report[f"sim gen-{i + 1}~real-1"] = sim(full_text(d), base, n)
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--real", action="append", required=True)
    ap.add_argument("--gen", action="append", required=True)
    ap.add_argument("--claims")
    ap.add_argument("--chars", type=int, default=6000)
    a = ap.parse_args()
    load = lambda p: json.load(open(p))
    claims = load(a.claims) if a.claims else {}
    for k, v in compare([load(p) for p in a.real], [load(p) for p in a.gen], claims, a.chars).items():
        print(k, v)


if __name__ == "__main__":
    main()
