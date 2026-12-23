"""Run: uv run --with pillow python -m unittest discover -s bilingual-captions/tests"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import bilingual as b


def parse(text):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "a.srt"
        p.write_text(text, encoding="utf-8")
        return b.parse(p)


class Parse(unittest.TestCase):
    def test_two_lines(self):
        self.assertEqual(parse("1\n00:00:01,500 --> 00:00:02,500\n<b>여기에</b> 두세요\nPut it here\n"),
                         [(1.5, 2.5, "여기에 두세요", "Put it here")])

    def test_three_lines_are_rejected(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            parse("1\n00:00:01,500 --> 00:00:02,500\n하나\n둘\nthree\n")
        self.assertEqual(e.exception.code, 3)

    def test_stamp(self):
        self.assertEqual(b.stamp(3661.5), "01:01:01,500")


class Problems(unittest.TestCase):
    def levels(self, *cues):
        return [l for l, _ in b.problems(list(cues))]

    def test_good(self):
        self.assertEqual(self.levels((0, 1, "여기", "Here"), (1, 2, "저기", "There")), [])

    def test_failures(self):
        self.assertEqual(self.levels((0, 1, "여기", "")), ["FAIL"])
        self.assertEqual(self.levels((0, 1, "Here", "여기")), ["FAIL"])
        self.assertEqual(self.levels((0, 2, "여기", "Here"), (1, 3, "저기", "There")), ["FAIL"])
        self.assertEqual(self.levels((1, 1, "여기", "Here")), ["FAIL"])

    def test_warnings(self):
        self.assertEqual(self.levels((0, 2, "댓글에 '템플릿'", "Comment '템플릿'")), ["WARN"])
        self.assertEqual(self.levels((0, 1, "빠름", "This line is far too long for one second")), ["WARN"])

    def test_short_piece_of_a_slow_sentence_is_fine(self):
        self.assertEqual(self.levels((0, .5, "여기랑", "Here and here"), (.5, 2, "제목을", "are for titles")), [])


class Slot(unittest.TestCase):
    def test_reel_slot_scales(self):
        self.assertEqual(b.slot(1440, 2560, False, None)[:4], (267, 1356, 1173, 1557))

    def test_landscape_sits_at_the_bottom(self):
        x0, y0, x1, y1, _ = b.slot(1920, 1080, False, None)
        self.assertTrue(y0 > 800 and y1 <= 1080 and (x0, x1) == (192, 1728))

    def test_english_outside_the_frame_is_rejected(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            b.slot(1080, 1920, True, 1900)


if __name__ == "__main__":
    unittest.main()
