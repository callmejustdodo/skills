#!/usr/bin/env python3
"""SETUP.md로 가이드북 PDF를 만든다. 스킬 폴더 전체를 zip으로 첨부하고, 같은 파일들을 부록에 글로 싣는다.

    python3 build_guide.py                      # 스킬 폴더의 "홈페이지 제작 스킬 가이드북.pdf"
    python3 build_guide.py --out guide.pdf

순서: 스킬 zip 만들기(날짜 고정이라 내용이 같으면 해시도 같다) → SETUP.md의 zip 정보 칸 채우기 →
부록을 붙인 HTML을 Chrome으로 PDF 출력 → zip 첨부(pypdf) → PDF에서 첨부를 다시 꺼내 해시 대조.
pypdf가 없으면: python3 -m venv /tmp/guide-venv && /tmp/guide-venv/bin/pip install pypdf 후 그 python으로 실행.
SETUP.md와 PDF는 zip에 넣지 않는다(가이드가 자기 해시를 담을 수 없어서).
"""
import argparse
import hashlib
import html
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
NAME = "landing-redesign"
DEFAULT_OUT = os.path.join(SKILL, "홈페이지 제작 스킬 가이드북.pdf")
APPENDIX_ORDER = [
    "SKILL.md", "references/directions.md", "references/inspector.md", "references/sources.md",
    "references/sheets.md",
    "scripts/browser.mjs", "scripts/make_boards.py", "scripts/font_compare.py", "scripts/inspect_local.sh",
    "scripts/verify_deploy.py", "scripts/build_guide.py", "assets/vercelignore.txt", "assets/apps-script.gs",
    "tests/test_scripts.py",
]
LANG = {".md": "markdown", ".py": "python", ".mjs": "javascript", ".gs": "javascript", ".sh": "bash", ".txt": "text"}
CHROME = [os.environ.get("CHROME_BIN", ""), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
          "/usr/bin/google-chrome", "/usr/bin/chromium"]

CSS = """
@page { size: A4; margin: 18mm 16mm; }
:root { --ink:#16181d; --muted:#5b616e; --line:#e3e1db; --blue:#3f4cff; --code:#f4f3ef; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin:0; color:var(--ink); font: 400 10pt/1.65 "Pretendard Variable", Pretendard, "Apple SD Gothic Neo", sans-serif; word-break: keep-all; overflow-wrap: anywhere; }
h1 { font-size: 22pt; line-height:1.25; margin: 0 0 8pt; letter-spacing:-0.01em; }
h1 + p { color: var(--muted); font-size: 10.5pt; margin-bottom: 14pt; padding-bottom: 12pt; border-bottom: 2px solid var(--ink); }
h2 { font-size: 14pt; margin: 20pt 0 8pt; padding-top: 4pt; break-after: avoid; }
h2::before { content:""; display:inline-block; width:4pt; height:12pt; background:var(--blue); margin-right:7pt; vertical-align:-1pt; border-radius:1pt; }
h3 { font-size: 11pt; margin: 14pt 0 6pt; break-after: avoid; }
p { margin: 0 0 6pt; }
ul, ol { margin: 0 0 8pt; padding-left: 16pt; }
li { margin: 2pt 0; }
blockquote { margin: 4pt 0 10pt; padding: 8pt 12pt; border-left: 3pt solid var(--blue); background: #f6f6ff; }
blockquote p { margin: 0; }
table { width:100%; border-collapse: collapse; margin: 4pt 0 10pt; font-size: 8.6pt; line-height:1.45; }
th { text-align:left; background:#f1f0ec; font-weight:700; }
th, td { border:1px solid var(--line); padding: 4pt 6pt; vertical-align: top; }
tr { break-inside: avoid; }
code { font-family: "SF Mono", Menlo, monospace; font-size: 8.4pt; background: var(--code); padding: 0.5pt 3pt; border-radius: 3pt; }
pre { background: var(--code); border-radius: 6pt; padding: 8pt 10pt; margin: 4pt 0 10pt; white-space: pre-wrap; word-break: break-all; break-inside: avoid; }
pre code { background: none; padding: 0; font-size: 7.9pt; line-height: 1.45; }
a { color: var(--blue); text-decoration: none; }
p:has(+ pre), p:has(+ table), p:has(+ ul), p:has(+ blockquote) { break-after: avoid; }
pre.appendix { break-inside: auto; }
pre.appendix code { font-size: 7pt; line-height: 1.38; }
h3.appendix { font-family: "SF Mono", Menlo, monospace; font-size: 9.5pt; margin-top: 16pt; }
"""

SCRIPT = """
document.getElementById('doc').innerHTML = marked.parse(JSON.parse(document.getElementById('md').textContent));
let inAppendix = false;
for (const el of [...document.getElementById('doc').children]) {
  if (el.tagName === 'H2') { inAppendix = el.textContent.startsWith('부록'); if (inAppendix) el.style.breakBefore = 'page'; }
  if (inAppendix) el.classList.add('appendix');
}
"""


def skill_files():
    out = []
    for root, dirs, files in os.walk(SKILL):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__" and not d.startswith("."))
        for f in sorted(files):
            rel = os.path.relpath(os.path.join(root, f), SKILL)
            if rel == "SETUP.md" or f.endswith(".pdf") or f.startswith("."):
                continue
            out.append(rel)
    return out


def make_zip(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in files:
            info = zipfile.ZipInfo(f"{NAME}/{rel}", date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if rel.startswith("scripts/") else 0o644) << 16
            with open(os.path.join(SKILL, rel), "rb") as f:
                z.writestr(info, f.read())
    return buf.getvalue()


def fill_zip_info(md_path, data, count):
    with open(md_path, encoding="utf-8") as f:
        md = f.read()
    size = f"{len(data) / 1024:.0f}KB"
    block = (f"<!-- zip-info -->\n- 첨부 파일: `{NAME}.zip` ({size}, 파일 {count}개)\n"
             f"- SHA-256: `{hashlib.sha256(data).hexdigest()}`\n<!-- /zip-info -->")
    md, n = re.subn(r"<!-- zip-info -->.*?<!-- /zip-info -->", block, md, flags=re.S)
    if n != 1:
        raise SystemExit("SETUP.md에 zip-info 칸이 없습니다.")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)
    return md


def appendix(files):
    parts = []
    for rel in [r for r in APPENDIX_ORDER if r in files] + [r for r in files if r not in APPENDIX_ORDER]:
        with open(os.path.join(SKILL, rel), encoding="utf-8") as f:
            text = f.read()
        fence = "`" * max(4, max((len(m) for m in re.findall(r"`+", text)), default=0) + 1)
        lang = LANG.get(os.path.splitext(rel)[1], "")
        parts.append(f"\n### {NAME}/{rel}\n\n{fence}{lang}\n{text.rstrip()}\n{fence}\n")
    return "".join(parts)


def extract_zip(pdf_bytes):
    """가이드 3-2의 추출 코드와 같은 방법(표준 라이브러리만)으로 첨부 zip을 찾는다."""
    for m in re.finditer(rb"stream\r?\n", pdf_bytes):
        body = pdf_bytes[m.end():pdf_bytes.find(b"endstream", m.end())].rstrip(b"\r\n")
        try:
            data = body if body[:4] == b"PK\x03\x04" else zlib.decompressobj().decompress(body)
        except zlib.error:
            continue
        if data[:4] == b"PK\x03\x04":
            return data
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description="가이드북 PDF 만들기")
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args(argv)
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError:
        print("pypdf가 필요합니다: python3 -m venv /tmp/guide-venv && /tmp/guide-venv/bin/pip install pypdf", file=sys.stderr)
        return 2
    chrome = next((c for c in CHROME if c and os.path.exists(c)), None)
    if not chrome:
        print("Chrome을 찾지 못했습니다. CHROME_BIN으로 지정하세요.", file=sys.stderr)
        return 2

    files = skill_files()
    data = make_zip(files)
    md = fill_zip_info(os.path.join(SKILL, "SETUP.md"), data, len(files))
    md += appendix(files)
    page = ('<!doctype html><html lang="ko"><head><meta charset="utf-8">'
            '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">'
            f'<style>{CSS}</style></head><body><main id="doc"></main>'
            '<script id="md" type="application/json">' + json.dumps(md).replace("</", "<\\/") + '</script>'
            '<script src="https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js"></script>'
            f'<script>{SCRIPT}</script></body></html>')

    with tempfile.TemporaryDirectory() as tmp:
        html_path, raw_pdf = os.path.join(tmp, "guide.html"), os.path.join(tmp, "guide.pdf")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(page)
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=10000",
                        f"--print-to-pdf={raw_pdf}", f"file://{html_path}"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
        if not os.path.exists(raw_pdf):
            print("PDF 출력에 실패했습니다.", file=sys.stderr)
            return 1
        writer = PdfWriter(clone_from=PdfReader(raw_pdf))
        writer.add_attachment(f"{NAME}.zip", data)
        writer.add_metadata({"/Title": "홈페이지 제작 스킬 가이드북", "/Subject": f"{NAME} skill"})
        with open(args.out, "wb") as f:
            writer.write(f)

    with open(args.out, "rb") as f:
        pdf_bytes = f.read()
    back = extract_zip(pdf_bytes)
    ok = back is not None and hashlib.sha256(back).hexdigest() == hashlib.sha256(data).hexdigest()
    pages = len(PdfReader(args.out).pages)
    print(f"가이드북: {args.out} ({pages}쪽, {len(pdf_bytes) / 1024:.0f}KB)")
    print(f"첨부: {NAME}.zip 파일 {len(files)}개, SHA-256 {hashlib.sha256(data).hexdigest()}")
    print("첨부 다시 꺼내기:", "통과 (해시 같음)" if ok else "실패")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
