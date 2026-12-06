#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["python-pptx>=1.0"]
# ///
"""Build the 결제경로 (payment path) PPTX that Toss Payments asks for in card-company review.

    uv run scripts/build_payment_path.py manifest.json 결제경로.pptx

The manifest lists the merchant details for the cover slide and one entry per screen capture.
See ../references/payment-path.md for the manifest format and what each capture must show.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Emu, Inches, Pt

# Step key -> slide heading, in the order the guide wants the captures.
STEPS = {
    "footer": "② 하단정보 캡처",
    "refund": "③ 환불규정 캡처",
    "login": "④ 로그인 / 회원가입 캡처",
    "purchase": "⑤ 상품 선택 / 구매과정 캡처",
    "card": "⑥ 카드 결제경로 캡처",
}
ORDER = list(STEPS)
PLACEHOLDER = "[직접 입력]"
IMAGE_FORMATS = {"PNG", "JPEG"}

SLIDE_W, SLIDE_H = Inches(13.333), Inches(7.5)
MARGIN = Inches(0.4)
IMAGE_TOP = Inches(1.35)
BLUE = RGBColor(0x31, 0x82, 0xF6)
RED = RGBColor(0xE5, 0x1F, 0x1F)
GRAY = RGBColor(0x4E, 0x59, 0x68)


class ManifestError(ValueError):
    """The manifest cannot produce a deck the reviewers would accept."""


def validate(manifest: dict, base: Path) -> list[str]:
    """Return warnings; raise ManifestError for problems that must be fixed first."""
    errors: list[str] = []
    warnings: list[str] = []

    merchant = manifest.get("merchant") or {}
    for key in ("name", "business_number", "url"):
        if not str(merchant.get(key) or "").strip():
            errors.append(f"merchant.{key} is missing")

    for flag in ("guest_checkout", "keyin"):
        if not isinstance(manifest.get(flag, False), bool):
            errors.append(f"{flag} must be true or false")
    guest = manifest.get("guest_checkout") is True
    keyin = manifest.get("keyin") is True
    slides = manifest.get("slides") or []
    seen: list[str] = []
    for i, slide in enumerate(slides, 1):
        step = slide.get("step")
        if step not in STEPS:
            errors.append(f"slide {i}: step must be one of {', '.join(ORDER)} (got {step!r})")
            continue
        seen.append(step)
        image = slide.get("image")
        if not image:
            errors.append(f"slide {i} ({step}): image is missing")
        elif not (base / image).is_file():
            errors.append(f"slide {i} ({step}): image not found: {base / image}")
        elif _image_format(base / image) not in IMAGE_FORMATS:
            errors.append(f"slide {i} ({step}): {image} must be a PNG or JPEG image")
        boxes = slide.get("boxes") or []
        if not isinstance(boxes, list) or not all(_valid_box(b) for b in boxes):
            errors.append(
                f"slide {i} ({step}): boxes is a list of [x, y, w, h], each value from 0 to 1 "
                "and the box inside the image"
            )

    optional = {"login"} if guest else set()
    if keyin:
        optional.add("card")
    required = [s for s in ORDER if s not in optional]
    for step in required:
        if step not in seen:
            errors.append(f"no capture for step '{step}' ({STEPS[step]})")
    if seen != sorted(seen, key=ORDER.index):
        errors.append(f"slides are out of order; expected {' -> '.join(ORDER)}")

    if not guest and not (merchant.get("test_id") and merchant.get("test_pw")):
        warnings.append(
            "guest checkout is off and no test account is set: the cover shows "
            f"{PLACEHOLDER}; type the test ID/PW into the PPTX before sending"
        )
    if errors:
        raise ManifestError("\n".join(errors))
    return warnings


def _image_format(path: Path) -> str | None:
    try:
        with Image.open(path) as im:
            return im.format
    except Exception:
        return None


def _valid_box(box) -> bool:
    if not isinstance(box, list) or len(box) != 4:
        return False
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 1 for v in box):
        return False
    x, y, w, h = box
    return w > 0 and h > 0 and x + w <= 1 and y + h <= 1


def _text(slide, left, top, width, height, lines, size=18, bold=False, color=None):
    frame = slide.shapes.add_textbox(left, top, width, height).text_frame
    frame.word_wrap = True
    for i, line in enumerate(lines):
        para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        run = para.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        if color is not None:
            run.font.color.rgb = color
    return frame


def _cover(prs, manifest):
    merchant = manifest["merchant"]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _text(slide, MARGIN, Inches(0.5), SLIDE_W - 2 * MARGIN, Inches(0.8),
          ["① 가맹점 정보"], size=28, bold=True, color=BLUE)
    lines = [
        f"(1) 상호명 : {merchant['name']}",
        f"(2) 사업자번호 : {merchant['business_number']}",
        f"(3) URL : {merchant['url']}",
    ]
    if manifest.get("guest_checkout"):
        lines.append("(4) 테스트 계정 : 비회원 구매 가능 (생략)")
    else:
        lines.append(f"(4) Test ID : {merchant.get('test_id') or PLACEHOLDER}")
        lines.append(f"(5) Test PW : {merchant.get('test_pw') or PLACEHOLDER}")
    _text(slide, Inches(2.5), Inches(2.2), SLIDE_W - Inches(5), Inches(4), lines, size=24)


def _capture(prs, entry, base):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _text(slide, MARGIN, Inches(0.25), SLIDE_W - 2 * MARGIN, Inches(0.55),
          [STEPS[entry["step"]]], size=22, bold=True, color=BLUE)
    if entry.get("note"):
        _text(slide, MARGIN, Inches(0.8), SLIDE_W - 2 * MARGIN, Inches(0.5),
              [entry["note"]], size=13, color=GRAY)

    path = base / entry["image"]
    with Image.open(path) as im:
        px_w, px_h = im.size
    box_w, box_h = SLIDE_W - 2 * MARGIN, SLIDE_H - IMAGE_TOP - MARGIN
    scale = min(box_w / px_w, box_h / px_h)
    w, h = int(px_w * scale), int(px_h * scale)
    left, top = int((SLIDE_W - w) / 2), int(IMAGE_TOP)
    slide.shapes.add_picture(str(path), Emu(left), Emu(top), Emu(w), Emu(h))

    for x, y, bw, bh in entry.get("boxes") or []:
        rect = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Emu(left + int(x * w)), Emu(top + int(y * h)),
            Emu(int(bw * w)), Emu(int(bh * h)),
        )
        rect.fill.background()
        rect.line.color.rgb = RED
        rect.line.width = Pt(3)


def build(manifest: dict, base: Path, out: Path) -> list[str]:
    warnings = validate(manifest, base)
    prs = Presentation()
    prs.slide_width, prs.slide_height = SLIDE_W, SLIDE_H
    _cover(prs, manifest)
    for entry in manifest["slides"]:
        _capture(prs, entry, base)
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return warnings


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    manifest_path, out = Path(argv[1]), Path(argv[2])
    if out.suffix.lower() != ".pptx":
        print("output must end in .pptx: reviewers do not accept a PDF", file=sys.stderr)
        return 2
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        print(f"cannot read manifest {manifest_path}: {err}", file=sys.stderr)
        return 1
    if not isinstance(manifest, dict):
        print("manifest must be a JSON object", file=sys.stderr)
        return 1
    try:
        warnings = build(manifest, manifest_path.parent, out)
    except ManifestError as err:
        print(f"manifest problems:\n{err}", file=sys.stderr)
        return 1
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    print(f"wrote {out} ({1 + len(manifest['slides'])} slides)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
