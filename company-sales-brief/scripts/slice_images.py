"""이미지로만 된 상세 페이지를 읽을 수 있게 내려받아 세로로 자른다.

    python3 slice_images.py --out <DIR> <img_url> [<img_url> ...]
    python3 slice_images.py --out <DIR> --from-crawl <RUN> --page <page_url>
        [--slice-height 1300] [--width 800] [--min-height 600]

이미지는 페이지 순서대로 01, 02 ...로 저장된다. 폭이 --width보다 크면 줄이고,
--slice-height 단위로 조금씩 겹치게 잘라 <DIR>/slices/NN_sMM.png를 만든다. 높이가
--min-height보다 작은 이미지(아이콘·썸네일)는 건너뛴다. 결과 목록은 <DIR>/slices.txt.

자르기는 sips --cropOffset을 쓰지 않는다. macOS에 따라 offset 0이 가운데를 자르고
아래 끝까지 닿는 crop은 원본 전체를 돌려줘서, 이미지 윗부분(헤드라인·가격)이 빠진다.
그래서 sips로는 형식 변환(→ 24비트 BMP, → PNG)과 축소만 하고, 행 자르기는 여기서 직접 한다.
"""
import argparse
import json
import os
import re
import struct
import subprocess
import sys
import urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130.0 Safari/537.36"


def sips(*args):
    r = subprocess.run(["sips", *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or "sips 실패")
    return r.stdout


def size(path):
    out = sips("-g", "pixelWidth", "-g", "pixelHeight", path)
    w = re.search(r"pixelWidth:\s*(\d+)", out)
    h = re.search(r"pixelHeight:\s*(\d+)", out)
    return (int(w.group(1)), int(h.group(1))) if w and h else (0, 0)


def plan_slices(height, slice_h, overlap=60):
    """(offset, height) 목록. 경계에서 글자가 잘리지 않게 조금씩 겹친다."""
    if height <= slice_h:
        return [(0, height)]
    out, y = [], 0
    while y < height:
        h = min(slice_h, height - y)
        out.append((y, h))
        if y + h >= height:
            break
        y += slice_h - overlap
    return out


def read_bmp(path):
    """비압축 BMP를 (width, height, bpp, 위→아래 행 목록)으로 읽는다."""
    with open(path, "rb") as f:
        b = f.read()
    off = struct.unpack_from("<I", b, 10)[0]
    w, h = struct.unpack_from("<ii", b, 18)
    bpp, comp = struct.unpack_from("<HI", b, 28)
    if comp not in (0, 3) or bpp not in (24, 32):
        raise RuntimeError(f"지원하지 않는 BMP ({bpp}bit, compression {comp})")
    stride = ((bpp * w + 31) // 32) * 4
    rows = [b[off + i * stride: off + (i + 1) * stride] for i in range(abs(h))]
    if h > 0:  # 양수 높이 = 아래에서 위로 저장
        rows.reverse()
    return w, abs(h), bpp, rows


def write_bmp(path, w, bpp, rows):
    """위→아래 행 목록을 비압축 BMP로 쓴다 (위에서 아래로 저장되는 음수 높이 형식)."""
    data = b"".join(rows)
    header = struct.pack("<2sIHHI", b"BM", 54 + len(data), 0, 0, 54)
    info = struct.pack("<IiiHHIIiiII", 40, w, -len(rows), 1, bpp, 0, len(data), 2835, 2835, 0, 0)
    with open(path, "wb") as f:
        f.write(header + info + data)


def slice_file(src, out_prefix, slice_h, width):
    """src를 폭 width 이하로 줄이고 slice_h씩 잘라 PNG 경로 목록과 최종 (w, h)를 돌려준다."""
    work = out_prefix + "_work.bmp"
    w, _ = size(src)
    args = ["-s", "format", "bmp"] + (["--resampleWidth", str(width)] if w > width else [])
    sips(*args, src, "--out", work)
    w, h, bpp, rows = read_bmp(work)
    paths = []
    for i, (y, sh) in enumerate(plan_slices(h, slice_h), 1):
        bmp = f"{out_prefix}_s{i:02d}.bmp"
        png = f"{out_prefix}_s{i:02d}.png"
        write_bmp(bmp, w, bpp, rows[y:y + sh])
        sips("-s", "format", "png", bmp, "--out", png)
        os.remove(bmp)
        paths.append(png)
    os.remove(work)
    return paths, (w, h)


def urls_from_crawl(run, page_url):
    with open(os.path.join(run, "crawl.json")) as f:
        data = json.load(f)
    for pg in data["pages"]:
        if pg["url"].rstrip("/") == page_url.rstrip("/"):
            return [i["src"] for i in (pg.get("own_images") or pg["images"])]
    sys.exit(f"crawl.json에 그 페이지가 없어요: {page_url}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--out", required=True)
    ap.add_argument("--from-crawl")
    ap.add_argument("--page")
    ap.add_argument("--slice-height", type=int, default=1300)
    ap.add_argument("--width", type=int, default=800)
    ap.add_argument("--min-height", type=int, default=600)
    a = ap.parse_args()
    urls = a.urls or (urls_from_crawl(a.from_crawl, a.page) if a.from_crawl and a.page else [])
    if not urls:
        sys.exit("이미지 URL이나 --from-crawl/--page를 주세요.")
    os.makedirs(os.path.join(a.out, "slices"), exist_ok=True)
    listing, n = [], 0
    for url in urls:
        ext = os.path.splitext(url.split("?", 1)[0])[1].lower()
        if ext not in (".jpg", ".jpeg", ".png", ".webp", ".gif"):
            ext = ".jpg"
        src = os.path.join(a.out, f"{n + 1:02d}{ext}")
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r, open(src, "wb") as f:
                f.write(r.read())
            _, h = size(src)
        except Exception as e:
            print(f"  실패 {url}: {e}")
            if os.path.exists(src):
                os.remove(src)
            continue
        if h < a.min_height:
            os.remove(src)
            continue
        n += 1
        try:
            paths, (w, h) = slice_file(src, os.path.join(a.out, "slices", f"{n:02d}"), a.slice_height, a.width)
        except Exception as e:
            print(f"  실패 {n:02d} 자르기: {e}")
            continue
        listing += paths
        print(f"  {n:02d} {w}x{h} → {len(paths)}조각 ← {url}")
    with open(os.path.join(a.out, "slices.txt"), "w") as f:
        f.write("\n".join(listing) + "\n")
    print(f"완료: 이미지 {n}장, 조각 {len(listing)}개 → {os.path.join(a.out, 'slices.txt')}")


if __name__ == "__main__":
    main()
