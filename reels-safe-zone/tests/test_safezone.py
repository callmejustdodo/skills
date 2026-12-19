"""Run: uv run --with pillow python -m unittest discover -s reels-safe-zone/tests"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import safezone as sz
from PIL import Image


class Zones(unittest.TestCase):
    def test_slots_stay_out_of_covered_zones(self):
        for name, slot in sz.SLOTS.items():
            for zone, box in sz.DANGER.items():
                self.assertFalse(sz.overlap(slot, box), f"{name} overlaps {zone}")

    def test_button_column_starts_below_the_top(self):
        self.assertTrue(sz.overlap((900, 1200, 1000, 1250), sz.DANGER["right buttons"]))
        self.assertFalse(sz.overlap((900, 500, 1000, 550), sz.DANGER["right buttons"]))

    def test_scale(self):
        self.assertEqual(sz.scale((0, 1500, 1080, 1920), 1440, 2560), (0, 2000, 1440, 2560))

    def test_other_ratios_are_rejected(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            sz.need_916(1080, 1080)
        self.assertEqual(e.exception.code, 3)

    def test_bundled_guides_match_the_coordinates(self):
        for kind in ("safe", "danger", "both"):
            with Image.open(ROOT / "assets" / f"{kind}.png") as im:
                self.assertEqual(im.convert("RGBA").tobytes(), sz.guide(kind, 1080, 1920).tobytes(), kind)


class Srt(unittest.TestCase):
    def parse(self, text):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "a.srt"
            p.write_text(text, encoding="utf-8")
            return sz.parse_srt(p)

    def test_tags_and_line_breaks_are_flattened(self):
        self.assertEqual(self.parse("1\n00:00:01,500 --> 00:00:02,000\n<b>자막은</b>\n여기\n"), [(1.5, 2.0, "자막은 여기")])

    def test_overlapping_cues_are_rejected(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.parse("1\n00:00:00,000 --> 00:00:02,000\n하나\n\n2\n00:00:01,000 --> 00:00:03,000\n둘\n")


if __name__ == "__main__":
    unittest.main()
