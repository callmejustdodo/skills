#!/usr/bin/env python3
"""디자인 방향마다 레퍼런스 보드 한 장을 만든다.

    python3 make_boards.py spec.json --out-dir boards/

spec.json:
{
  "boards": [
    {
      "id": "A",
      "title": "A. 강사 포스터",
      "subtitle": "강사의 얼굴과 화면을 채우는 큰 글자로 엽니다.",
      "tiles": [
        {"image": "idr/a/s01/top.png", "caption": "danmall.com 첫 화면", "note": "인물 사진 위에 화면을 꽉 채운 이름"}
      ]
    }
  ]
}

이미지 경로는 spec.json이 있는 폴더 기준 상대 경로나 절대 경로. 타일은 16:10으로 위쪽 기준 잘라 붙인다.
없는 이미지는 회색 타일로 두고 경고만 낸다(보드 전체를 멈추지 않는다).
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

FONT_CANDIDATES = [
    os.environ.get("BOARD_FONT", ""),
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
]

W, PAD, GAP, CAP, HEAD = 2400, 56, 28, 96, 220
GROUND, INK, NOTE, FRAME = "#f4f3ef", "#141414", "#555555", "#d6d4cd"


def find_font():
    for path in FONT_CANDIDATES:
        if path and os.path.exists(path):
            return path
    return None


def load_font(path, size, bold=False):
    """.ttc 안에서 Bold/Regular 얼굴을 고른다. 찾지 못하면 첫 얼굴, 그것도 없으면 PIL 기본 글꼴."""
    if not path:
        return ImageFont.load_default()
    fallback = None
    for i in range(16):
        try:
            f = ImageFont.truetype(path, size, index=i)
        except OSError:
            break
        fallback = fallback or f
        style = " ".join(f.getname())
        if bold and "Bold" in style and not any(w in style for w in ("Extra", "Semi", "Heavy")):
            return f
        if not bold and "Regular" in style:
            return f
    return fallback or ImageFont.truetype(path, size)


def tile(path, size):
    if path and os.path.exists(path):
        with Image.open(path) as src:
            im = src.convert("RGB")
        return ImageOps.fit(im, size, Image.LANCZOS, centering=(0.5, 0.0)), True
    return Image.new("RGB", size, "#c9c7c1"), False


def build(board, base_dir, out_dir, columns, font_path):
    tiles = board.get("tiles", [])
    cols = max(1, min(columns, len(tiles) or 1))
    tw = (W - 2 * PAD - (cols - 1) * GAP) // cols
    th = int(tw * 10 / 16)
    rows = (len(tiles) + cols - 1) // cols
    height = HEAD + rows * (th + CAP + GAP) + PAD
    canvas = Image.new("RGB", (W, height), GROUND)
    d = ImageDraw.Draw(canvas)
    d.text((PAD, 52), board.get("title", ""), font=load_font(font_path, 64, True), fill=INK)
    d.text((PAD, 140), board.get("subtitle", ""), font=load_font(font_path, 32), fill="#3a3a3a")
    cap_font, note_font = load_font(font_path, 28, True), load_font(font_path, 26)
    missing = []
    for i, t in enumerate(tiles):
        r, c = divmod(i, cols)
        x, y = PAD + c * (tw + GAP), HEAD + r * (th + CAP + GAP)
        src = t.get("image", "")
        path = src if os.path.isabs(src) else os.path.join(base_dir, src)
        im, ok = tile(path, (tw, th))
        if not ok:
            missing.append(src)
            ImageDraw.Draw(im).text((24, 24), "이미지 없음", font=note_font, fill=INK)
        canvas.paste(im, (x, y))
        d.rectangle([x, y, x + tw - 1, y + th - 1], outline=FRAME)
        d.text((x, y + th + 14), t.get("caption", ""), font=cap_font, fill=INK)
        d.text((x, y + th + 52), t.get("note", ""), font=note_font, fill=NOTE)
    out = os.path.join(out_dir, f"direction-{board.get('id', 'X')}.jpg")
    canvas.save(out, quality=88)
    return out, canvas.size, missing


def main(argv=None):
    ap = argparse.ArgumentParser(description="방향별 레퍼런스 보드 만들기")
    ap.add_argument("spec", help="보드 정의 JSON")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--columns", type=int, default=3)
    args = ap.parse_args(argv)

    with open(args.spec, encoding="utf-8") as f:
        spec = json.load(f)
    boards = spec.get("boards", [])
    if not boards:
        print("보드가 없습니다: spec.json에 boards 배열을 넣어 주세요.", file=sys.stderr)
        return 2
    os.makedirs(args.out_dir, exist_ok=True)
    font_path = find_font()
    if not font_path:
        print("경고: 한글 글꼴을 찾지 못해 기본 글꼴로 씁니다. BOARD_FONT로 경로를 지정하세요.", file=sys.stderr)
    base_dir = os.path.dirname(os.path.abspath(args.spec))
    any_missing = False
    for board in boards:
        out, size, missing = build(board, base_dir, args.out_dir, args.columns, font_path)
        print(f"보드 저장: {out} {size[0]}x{size[1]}")
        for m in missing:
            any_missing = True
            print(f"  경고: 이미지 없음 → {m}", file=sys.stderr)
    return 1 if any_missing else 0


if __name__ == "__main__":
    sys.exit(main())
