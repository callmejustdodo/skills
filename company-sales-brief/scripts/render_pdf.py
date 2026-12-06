"""리포트 HTML을 A4 PDF로 렌더링하고 페이지 구성을 점검한다.

    python3 render_pdf.py <report.html> <out.pdf> [--preview-dir <DIR>] [--brief]

- 헤드리스 Chrome으로 인쇄한다 (머리글·바닥글은 HTML의 @page 규칙이 그린다).
- 페이지마다 첫 줄, 줄 수, 본문 영역을 얼마나 채웠는지(fill)를 뽑아 페이지 지도를 출력한다 (pdftotext).
- 경고:
  * 장 제목(“01 …”)으로 시작하지 않으면서 본문 영역의 35% 미만만 채운 페이지 → 앞 장이 조금 넘친 페이지.
    줄 수로는 구분이 안 된다 (넘친 페이지와 의도한 2쪽 장의 둘째 쪽이 둘 다 10줄 안팎).
  * --brief: 1페이지 요약이 한 장을 넘으면 (2페이지가 “01 …”로 시작하지 않으면)
  * 렌더링된 글에 {{ 가 남아 있으면 (채우지 않은 자리. HTML 주석 속 {{ }}는 렌더링되지 않으니 상관없다)
- --preview-dir: 1페이지는 100dpi(hi-01.png), 전체는 50dpi(p-NN.png) 미리보기를 만든다.
  경고가 난 페이지와 1페이지는 반드시 이미지를 열어 눈으로 확인할 것.
"""
import argparse
import glob
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capture import run_chrome  # noqa: E402

# 장 제목은 “01 핵심 요약”처럼 두 자리 번호 + 공백 + 글자. “2024.05 …”, “39.9만원”, “15분”은 걸리지 않는다.
SECTION_RE = re.compile(r"^(0[1-9]|1\d)\s+[가-힣A-Za-z]")
FIRST_SECTION_RE = re.compile(r"^01\s+[가-힣A-Za-z]")
MM = 72 / 25.4  # PDF pt per mm


def fills(pdf, margin_mm=18):
    """페이지별로 본문 영역(위아래 여백 제외)의 몇 %까지 글자가 내려왔는지. 바닥글은 여백 안이라 빠진다."""
    xml = subprocess.run(["pdftotext", "-bbox", pdf, "-"], capture_output=True, text=True).stdout
    out = []
    for m in re.finditer(r'<page width="[\d.]+" height="([\d.]+)">(.*?)</page>', xml, re.S):
        h, margin = float(m.group(1)), margin_mm * MM
        bottoms = [float(y) for y in re.findall(r'yMax="([\d.]+)"', m.group(2))]
        bottoms = [y for y in bottoms if y < h - margin + 2]
        out.append(round(max(0.0, (max(bottoms) - margin) / (h - 2 * margin)), 2) if bottoms else 0.0)
    return out


def page_map(pdf, margin_mm=18):
    info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    n = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    fill = fills(pdf, margin_mm)
    pages = []
    for i in range(1, n + 1):
        txt = subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "-layout", pdf, "-"],
                             capture_output=True, text=True).stdout
        lines = [l.strip() for l in txt.splitlines() if l.strip()]
        # 바닥글(문서명 · 날짜 · 쪽번호)은 줄 수에서 뺀다
        body = [l for l in lines if not re.search(r"\d+\s*/\s*\d+\s*$", l)]
        pages.append({"page": i, "first": body[0] if body else "", "lines": len(body),
                      "fill": fill[i - 1] if i <= len(fill) else 0.0, "placeholders": txt.count("{{")})
    return pages


def check(pages, brief=False, min_fill=0.35):
    warnings = []
    for p in pages[1:]:
        if p["fill"] < min_fill and not SECTION_RE.match(p["first"]):
            warnings.append(f"p{p['page']}: 본문 영역의 {round(p['fill'] * 100)}%만 채운 페이지 — 앞 장이 조금 넘친 것으로 "
                            "보여요. 앞 장을 줄이거나 간격을 좁히세요.")
    if brief and len(pages) > 1 and not FIRST_SECTION_RE.match(pages[1]["first"]):
        warnings.append("1페이지 요약이 한 장을 넘었어요 (2페이지가 “01 …”로 시작하지 않음). 1페이지 내용을 줄이세요.")
    holes = [f"p{p['page']}({p['placeholders']})" for p in pages if p.get("placeholders")]
    if holes:
        warnings.append("채우지 않은 {{…}} 자리가 남아 있어요: " + ", ".join(holes))
    return warnings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("pdf")
    ap.add_argument("--preview-dir")
    ap.add_argument("--brief", action="store_true", help="1페이지가 요약 한 장이어야 하는지 점검")
    ap.add_argument("--timeout", type=int, default=120)
    a = ap.parse_args()
    html = os.path.abspath(a.html)
    pdf = os.path.abspath(a.pdf)
    if os.path.exists(pdf):
        os.remove(pdf)
    run_chrome(["--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=3000",
                f"--print-to-pdf={pdf}", Path(html).as_uri()], a.timeout)
    if not os.path.exists(pdf) or os.path.getsize(pdf) == 0:
        sys.exit("PDF가 만들어지지 않았어요. HTML 경로와 Chrome을 확인하세요.")
    pages = page_map(pdf)
    print(f"PDF: {pdf} ({os.path.getsize(pdf) // 1024}KB, {len(pages)}쪽)")
    for p in pages:
        print(f"  p{p['page']:02d} [{p['lines']:3d}줄 · {round(p['fill'] * 100):3d}%] {p['first'][:60]}")
    warnings = check(pages, a.brief)
    for w in warnings:
        print("⚠ " + w)
    if a.preview_dir:
        os.makedirs(a.preview_dir, exist_ok=True)
        for old in glob.glob(os.path.join(a.preview_dir, "*.png")):
            os.remove(old)
        subprocess.run(["pdftoppm", "-r", "100", "-f", "1", "-l", "1", "-png", pdf,
                        os.path.join(a.preview_dir, "hi")], check=True)
        subprocess.run(["pdftoppm", "-r", "50", "-png", pdf, os.path.join(a.preview_dir, "p")], check=True)
        print(f"미리보기 → {a.preview_dir} (hi-01.png = 1페이지 확대본)")
    if not warnings:
        print("페이지 구성 경고 없음")


if __name__ == "__main__":
    main()
