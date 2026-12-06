#!/usr/bin/env python3
"""제목 후보 글꼴을 같은 문장, 같은 바탕으로 나란히 렌더링한다 (Google Fonts + headless Chrome).

    python3 font_compare.py --text "대표님 회사의 AI팀,|4주 만에 출근합니다" \
        --fonts "Hahmlet:300,Noto Serif KR:300,Gowun Batang:400,Nanum Myeongjo:400" \
        --bg "#07080c" --fg "#f3f4f7" --accent "#7c88ff" --accent-line 2 --out fonts.png

`|`는 줄바꿈. --accent-line은 강조색을 줄 줄 번호(1부터). --html-only면 HTML만 쓰고 렌더링하지 않는다.
Chrome 경로는 CHROME_BIN으로 바꿀 수 있다. 글꼴을 받으려면 인터넷이 필요하다.
"""
import argparse
import html
import os
import subprocess
import sys
import urllib.parse

CHROME_CANDIDATES = [
    os.environ.get("CHROME_BIN", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
]


def parse_fonts(spec):
    fonts = []
    for item in spec.split(","):
        item = item.strip()
        if not item:
            continue
        family, _, weight = item.partition(":")
        fonts.append((family.strip(), int(weight or 400)))
    return fonts


def google_css_url(fonts):
    weights = {}
    for family, weight in fonts:
        weights.setdefault(family, set()).add(weight)
    parts = []
    for family, ws in weights.items():
        fam = urllib.parse.quote_plus(family)
        parts.append(f"family={fam}:wght@{';'.join(str(w) for w in sorted(ws))}")
    return "https://fonts.googleapis.com/css2?" + "&".join(parts) + "&display=swap"


def build_html(text, fonts, bg, fg, accent, accent_line, size):
    lines = [html.escape(l) for l in text.split("|")]
    if 1 <= accent_line <= len(lines):
        lines[accent_line - 1] = f'<span style="color:{accent}">{lines[accent_line - 1]}</span>'
    body = "<br>".join(lines)
    rows = "\n".join(
        f'<div><small>{html.escape(f)} {w}</small>'
        f'<p style="font-family:\'{html.escape(f)}\';font-weight:{w}">{body}</p></div>'
        for f, w in fonts)
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<link rel="stylesheet" href="{google_css_url(fonts)}">
<style>body{{margin:0;background:{bg};color:{fg};padding:30px 40px;font-family:sans-serif}}
div{{display:grid;grid-template-columns:200px 1fr;align-items:center;border-bottom:1px solid rgba(128,128,128,.25);padding:14px 0}}
small{{opacity:.7;font:14px sans-serif}}
p{{margin:0;font-size:{size}px;line-height:1.15;letter-spacing:-0.02em}}</style></head><body>
{rows}
</body></html>"""


def find_chrome():
    for c in CHROME_CANDIDATES:
        if c and os.path.exists(c):
            return c
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description="제목 글꼴 후보 나란히 보기")
    ap.add_argument("--text", required=True, help="줄바꿈은 |")
    ap.add_argument("--fonts", required=True, help='"Family:weight,Family:weight"')
    ap.add_argument("--bg", default="#ffffff")
    ap.add_argument("--fg", default="#111111")
    ap.add_argument("--accent", default="#3f4cff")
    ap.add_argument("--accent-line", type=int, default=0)
    ap.add_argument("--size", type=int, default=58)
    ap.add_argument("--out", required=True, help="PNG 경로 (옆에 같은 이름의 .html도 남긴다)")
    ap.add_argument("--html-only", action="store_true")
    args = ap.parse_args(argv)

    fonts = parse_fonts(args.fonts)
    if not fonts:
        print("글꼴 후보가 없습니다.", file=sys.stderr)
        return 2
    page = build_html(args.text, fonts, args.bg, args.fg, args.accent, args.accent_line, args.size)
    html_path = os.path.splitext(os.path.abspath(args.out))[0] + ".html"
    os.makedirs(os.path.dirname(html_path), exist_ok=True)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"HTML 저장: {html_path}")
    if args.html_only:
        return 0

    chrome = find_chrome()
    if not chrome:
        print("Chrome을 찾지 못했습니다. CHROME_BIN으로 경로를 지정하세요.", file=sys.stderr)
        return 3
    height = 60 + len(fonts) * int(args.size * 1.15 * (args.text.count("|") + 1) + 40)
    cmd = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=6000",
           f"--window-size=1200,{height}", f"--screenshot={os.path.abspath(args.out)}", f"file://{html_path}"]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    if not os.path.exists(args.out):
        print("렌더링에 실패했습니다.", file=sys.stderr)
        return 1
    print(f"비교 이미지: {os.path.abspath(args.out)}  (글꼴 {len(fonts)}개)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
