"""Tests for scripts/build_payment_path.py.

    uv run --with python-pptx --with pytest python -m pytest -q tosspayments-review-prep/tests
"""
import json
import sys
from pathlib import Path

import pytest
from PIL import Image
from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_payment_path as bpp  # noqa: E402


def manifest(tmp_path, steps=("footer", "refund", "login", "purchase", "card"), **overrides):
    slides = []
    for step in steps:
        name = f"{step}.png"
        Image.new("RGB", (1600, 900), "white").save(tmp_path / name)
        slides.append({"step": step, "image": name, "note": f"{step} 화면", "boxes": [[0.1, 0.5, 0.4, 0.2]]})
    data = {
        "merchant": {"name": "테스트상점", "business_number": "123-45-67890", "url": "https://example.com"},
        "guest_checkout": False,
        "slides": slides,
    }
    data.update(overrides)
    return data


def texts(pptx_path):
    prs = Presentation(str(pptx_path))
    return [
        "\n".join(s.text_frame.text for s in slide.shapes if s.has_text_frame)
        for slide in prs.slides
    ]


def test_builds_cover_and_one_slide_per_capture(tmp_path):
    out = tmp_path / "out.pptx"
    warnings = bpp.build(manifest(tmp_path), tmp_path, out)
    slides = texts(out)
    assert len(slides) == 6
    assert "테스트상점" in slides[0] and "123-45-67890" in slides[0]
    assert bpp.PLACEHOLDER in slides[0]  # no test account given
    assert warnings and "test account" in warnings[0]
    assert "하단정보" in slides[1] and "카드 결제경로" in slides[5]


def test_picture_keeps_aspect_ratio_and_stays_on_slide(tmp_path):
    out = tmp_path / "out.pptx"
    bpp.build(manifest(tmp_path), tmp_path, out)
    prs = Presentation(str(out))
    pic = next(s for s in prs.slides[1].shapes if s.shape_type == 13)
    assert pic.width / pic.height == pytest.approx(1600 / 900, rel=0.01)
    assert pic.left >= 0 and pic.left + pic.width <= prs.slide_width
    assert pic.top + pic.height <= prs.slide_height


def test_guest_checkout_makes_login_optional(tmp_path):
    data = manifest(tmp_path, steps=("footer", "refund", "purchase", "card"), guest_checkout=True)
    out = tmp_path / "out.pptx"
    assert bpp.build(data, tmp_path, out) == []
    assert "비회원 구매 가능" in texts(out)[0]


def test_missing_step_is_an_error(tmp_path):
    data = manifest(tmp_path, steps=("footer", "refund", "login", "purchase"))
    with pytest.raises(bpp.ManifestError, match="card"):
        bpp.build(data, tmp_path, tmp_path / "out.pptx")


def test_missing_image_and_out_of_order_are_errors(tmp_path):
    data = manifest(tmp_path, steps=("refund", "footer", "login", "purchase", "card"))
    data["slides"][0]["image"] = "nope.png"
    with pytest.raises(bpp.ManifestError) as err:
        bpp.build(data, tmp_path, tmp_path / "out.pptx")
    assert "image not found" in str(err.value) and "out of order" in str(err.value)


def test_keyin_makes_card_optional(tmp_path):
    data = manifest(tmp_path, steps=("footer", "refund", "login", "purchase"), keyin=True)
    bpp.build(data, tmp_path, tmp_path / "out.pptx")


def test_flags_must_be_booleans(tmp_path):
    data = manifest(tmp_path, steps=("footer", "refund", "purchase", "card"), guest_checkout="false")
    with pytest.raises(bpp.ManifestError, match="guest_checkout must be true or false"):
        bpp.build(data, tmp_path, tmp_path / "out.pptx")


@pytest.mark.parametrize("boxes", [[0.1, 0.1, 0.2, 0.2], [[0.9, 0.9, 0.5, 0.5]], [[0, 0, True, 1]], [[0.1, 0.1, 0.2]]])
def test_bad_boxes_are_errors(tmp_path, boxes):
    data = manifest(tmp_path)
    data["slides"][0]["boxes"] = boxes
    with pytest.raises(bpp.ManifestError, match="boxes is a list"):
        bpp.build(data, tmp_path, tmp_path / "out.pptx")


def test_box_is_drawn_inside_the_picture(tmp_path):
    out = tmp_path / "out.pptx"
    bpp.build(manifest(tmp_path), tmp_path, out)
    shapes = list(Presentation(str(out)).slides[1].shapes)
    pic = next(s for s in shapes if s.shape_type == 13)
    box = next(s for s in shapes if s.shape_type == 1)
    assert box.left == pytest.approx(pic.left + 0.1 * pic.width, abs=2)
    assert box.top == pytest.approx(pic.top + 0.5 * pic.height, abs=2)
    assert box.width == pytest.approx(0.4 * pic.width, abs=2)


def test_non_image_file_is_an_error(tmp_path):
    data = manifest(tmp_path)
    (tmp_path / "footer.png").write_text("not an image")
    with pytest.raises(bpp.ManifestError, match="PNG or JPEG"):
        bpp.build(data, tmp_path, tmp_path / "out.pptx")


def test_cli_reports_bad_manifest_without_traceback(tmp_path, capsys):
    path = tmp_path / "manifest.json"
    path.write_text("{not json", encoding="utf-8")
    assert bpp.main(["build", str(path), str(tmp_path / "out.pptx")]) == 1
    assert bpp.main(["build", str(tmp_path / "none.json"), str(tmp_path / "out.pptx")]) == 1
    data = manifest(tmp_path, steps=("footer",))
    path.write_text(json.dumps(data), encoding="utf-8")
    assert bpp.main(["build", str(path), str(tmp_path / "out.pptx")]) == 1
    assert "manifest problems" in capsys.readouterr().err


def test_cli_rejects_non_pptx_output(tmp_path, capsys):
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest(tmp_path)), encoding="utf-8")
    assert bpp.main(["build", str(path), str(tmp_path / "out.pdf")]) == 2
    assert bpp.main(["build", str(path), str(tmp_path / "out.pptx")]) == 0
    assert "6 slides" in capsys.readouterr().out
