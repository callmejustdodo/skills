#!/usr/bin/env python3
"""Offline analysis of a recorded HAR. Reads only the file; sends no request.

Run with `python3 -I` because the HAR is untrusted data. Standard library only.

  har_tools.py index     <har> [--out DIR]          one line per API shape: count, mime, size, time
  har_tools.py calls     <har> --match REGEX         POST calls whose URL matches: time, seconds, status, body start
  har_tools.py scan      <har> [--host H ...]        prompt, model, token and cost words in request and response bodies
  har_tools.py events    <har>                       analytics events: GA4, PostHog, Meta pixel, Amplitude, Mixpanel
  har_tools.py firestore <har> --out FILE.json       decode Firestore Listen streams into plain documents
  har_tools.py costs     <docs.json>                 cost and token fields inside decoded documents

Dates (YYYY-MM-DD) and times (HH:MM) inside printed bodies are masked, so birth data does not reach the terminal.
"""
import argparse
import base64
import json
import re
import sys
from collections import Counter, OrderedDict, defaultdict
from urllib.parse import parse_qs, urlsplit

STATIC_MIME = re.compile(r"image|font|css|javascript|video|audio")
STATIC_EXT = re.compile(r"\.(png|jpe?g|webp|svg|woff2?|js|css|ico|mp4|gif|avif|map)$")
ID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f-]{27}|[A-Za-z0-9_-]{20,}(?=/|$)|\d{3,}")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}|\b\d{1,2}:\d{2}\b")
SCAN_RE = re.compile(
    r"(당신은 [^\"\n]{0,40}|you are an? [^\"\n]{0,40}|system_?prompt|\"prompt\"\s*:|\"messages\"\s*:\s*\[|"
    r"\"role\"\s*:\s*\"(?:system|user|assistant)\"|temperature|max_?tokens|"
    r"(?:input|output|prompt|completion|thinking|total)_?[Tt]okens?|\b(?:usd|krw)\b|"
    r"gpt-[0-9a-z.\-]+|gemini-[0-9a-z.\-]+|claude-[0-9a-z.\-]+|openai|anthropic|vertex|\"model\"\s*:\s*\"[^\"]+\")",
    re.I,
)


def load(path):
    with open(path, "rb") as f:
        return json.load(f)["log"]["entries"]


def body(e):
    c = e["response"].get("content", {})
    t = c.get("text") or ""
    if c.get("encoding") == "base64":
        try:
            t = base64.b64decode(t).decode("utf8", "replace")
        except Exception:
            t = ""
    return t


def req_body(e):
    return (e["request"].get("postData") or {}).get("text") or ""


def mask(s):
    return DATE_RE.sub("#", s)


def shape(e):
    u = urlsplit(e["request"]["url"])
    return f"{e['request']['method']} {u.netloc}{ID_RE.sub(':id', u.path)}"


def cmd_index(a):
    E = load(a.har)
    rows = []
    for i, e in enumerate(E):
        u = urlsplit(e["request"]["url"])
        c = e["response"].get("content", {})
        rows.append(dict(i=i, t=e["startedDateTime"], m=e["request"]["method"], host=u.netloc, path=u.path,
                         st=e["response"]["status"], mime=(c.get("mimeType") or "").split(";")[0],
                         size=c.get("size", 0), ms=round(e.get("time", 0)), shape=shape(e)))
    if a.out:
        with open(f"{a.out}/entries.json", "w") as f:
            json.dump(rows, f)
    print("entries", len(rows))
    print("hosts", Counter(r["host"] for r in rows).most_common(25))
    groups = OrderedDict()
    for r in sorted(rows, key=lambda r: r["t"]):
        if STATIC_MIME.search(r["mime"]) or STATIC_EXT.search(r["path"]):
            continue
        groups.setdefault(r["shape"], []).append(r)
    for k, v in groups.items():
        print(f"{len(v):4} {v[0]['mime'][:24]:24} {max(x['size'] for x in v):9} {max(x['ms'] for x in v):7}ms "
              f"{v[0]['t'][11:19]} {k[:150]}")
    return rows


def cmd_calls(a):
    rx = re.compile(a.match)
    for e in load(a.har):
        if e["request"]["method"] == "POST" and rx.search(e["request"]["url"]):
            t = body(e)
            print(e["startedDateTime"][11:19], f"{e['time'] / 1000:.1f}s", e["response"]["status"], len(t),
                  shape(e)[-60:], "|", mask(re.sub(r"\s+", " ", t[:160])))


def cmd_scan(a):
    hits = defaultdict(set)
    for e in load(a.har):
        host = urlsplit(e["request"]["url"]).netloc
        if a.host and not any(h in host for h in a.host):
            continue
        for kind, txt in (("REQ", req_body(e)), ("RES", body(e))):
            for m in SCAN_RE.finditer(txt):
                hits[(kind, m.group(0)[:60])].add(shape(e)[-80:])
    for (kind, h), shapes in sorted(hits.items(), key=lambda x: -len(x[1]))[:80]:
        print(kind, repr(mask(h)), len(shapes), sorted(shapes)[:2])
    return hits


def cmd_events(a):
    ga, ph, meta, other = Counter(), Counter(), Counter(), Counter()
    for e in load(a.har):
        u = e["request"]["url"]
        b = req_body(e)
        if "/g/collect" in u:
            for n in parse_qs(urlsplit(u).query).get("en", []):
                ga[n] += 1
            for n in re.findall(r"(?:^|\n|&)en=([^&\n]+)", b):
                ga[n] += 1
        elif "facebook.com/tr" in u:
            for n in parse_qs(urlsplit(u).query).get("ev", []):
                meta[n] += 1
        elif re.search(r"/(ingest|e|capture|batch)/?(\?|$)", u) and '"event"' in b:
            for n in re.findall(r'"event"\s*:\s*"([^"]+)"', b):
                ph[n] += 1
        elif re.search(r"amplitude|mixpanel", u):
            for n in re.findall(r'"event_?type"\s*:\s*"([^"]+)"|"event"\s*:\s*"([^"]+)"', b):
                other[n[0] or n[1]] += 1
    for name, c in (("GA4", ga), ("PostHog-like", ph), ("Meta pixel", meta), ("Amplitude/Mixpanel", other)):
        print(f"## {name}", c.most_common(80))
    return ga, ph, meta, other


def fs_value(v):
    for k in ("stringValue", "booleanValue", "timestampValue", "doubleValue", "referenceValue"):
        if k in v:
            return v[k]
    if "integerValue" in v:
        return int(v["integerValue"])
    if "nullValue" in v:
        return None
    if "mapValue" in v:
        return {k: fs_value(x) for k, x in v["mapValue"].get("fields", {}).items()}
    if "arrayValue" in v:
        return [fs_value(x) for x in v["arrayValue"].get("values", [])]
    return v


def decode_listen(text):
    """Yield documents from a Firestore WebChannel body: `<len>\\n<json>` chunks."""
    dec = json.JSONDecoder()
    head = re.compile(r"(\d+)\n")
    i = 0
    while True:
        m = head.search(text, i)
        if not m:
            return
        try:
            obj, end = dec.raw_decode(text, m.end())
        except ValueError:
            i = m.end()
            continue
        i = end
        for item in obj if isinstance(obj, list) else []:
            for msg in item[1] if isinstance(item, list) and len(item) > 1 else []:
                if isinstance(msg, dict) and "documentChange" in msg:
                    d = msg["documentChange"]["document"]
                    yield d["name"].split("/documents/", 1)[1], {k: fs_value(x) for k, x in d.get("fields", {}).items()}


def collection(path):
    return "/".join(path.split("/")[0::2])


def cmd_firestore(a):
    docs, versions = OrderedDict(), Counter()
    for e in load(a.har):
        if "Listen/channel" not in e["request"]["url"]:
            continue
        for p, fields in decode_listen(body(e)):
            docs[p] = fields
            versions[p] += 1
    with open(a.out, "w") as f:
        json.dump({"docs": docs, "versions": versions}, f, ensure_ascii=False)
    for p in docs:
        print(versions[p], collection(p), len(json.dumps(docs[p], ensure_ascii=False)), sorted(docs[p])[:12])
    return docs


def find_costs(node, trail=()):
    """Yield (trail, dict) for dicts that carry token or price fields."""
    if isinstance(node, dict):
        keys = {k.lower() for k in node}
        if keys & {"inputtokens", "outputtokens", "prompttokencount", "usd", "krw", "input_tokens", "output_tokens"}:
            yield trail, node
        for k, v in node.items():
            yield from find_costs(v, trail + (k,))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from find_costs(v, trail + (str(i),))


def cmd_costs(a):
    with open(a.docs) as f:
        docs = json.load(f)["docs"]
    out = []
    for p, fields in docs.items():
        for trail, c in find_costs(fields):
            row = {"collection": collection(p), "field": ".".join(trail)}
            row.update({k: v for k, v in c.items() if not isinstance(v, (dict, list))})
            out.append(row)
            print(json.dumps(row, ensure_ascii=False))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("index"); p.add_argument("har"); p.add_argument("--out")
    p = sub.add_parser("calls"); p.add_argument("har"); p.add_argument("--match", required=True)
    p = sub.add_parser("scan"); p.add_argument("har"); p.add_argument("--host", action="append")
    p = sub.add_parser("events"); p.add_argument("har")
    p = sub.add_parser("firestore"); p.add_argument("har"); p.add_argument("--out", required=True)
    p = sub.add_parser("costs"); p.add_argument("docs")
    a = ap.parse_args(argv)
    return globals()[f"cmd_{a.cmd}"](a)


if __name__ == "__main__":
    main()
    sys.exit(0)
