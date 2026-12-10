"""ig_reels.py를 검증한다.

    python3 -m unittest discover -s gtm-reverse-engineering/tests
"""
import datetime
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import ig_reels  # noqa: E402


class IgReels(unittest.TestCase):
    def test_shortcode_date(self):
        # Caption of this reel says "December 26, 2025".
        self.assertEqual(ig_reels.shortcode_date("DSukFEfD8bW"), datetime.date(2025, 12, 26))
        self.assertEqual(ig_reels.shortcode_date("DUsHNMqj-ET"), datetime.date(2026, 2, 13))

    def test_parse_views(self):
        self.assertEqual(ig_reels.parse_views("8,993"), 8993)
        self.assertEqual(ig_reels.parse_views("11.5K"), 11500)
        self.assertEqual(ig_reels.parse_views("1.2M"), 1200000)
        self.assertEqual(ig_reels.parse_views("3.4만"), 34000)

    def test_tokens_dedupe_and_sort(self):
        rows = ig_reels.parse_tokens("DUsHNMqj-ET:397K\nDSukFEfD8bW:527K DSukFEfD8bW:527K junk")
        self.assertEqual([r[1] for r in rows], ["DSukFEfD8bW", "DUsHNMqj-ET"])

    def test_main_writes_files(self):
        out = tempfile.mkdtemp()
        raw = os.path.join(out, "raw.txt")
        with open(raw, "w") as f:
            f.write("DSukFEfD8bW:527K DUsHNMqj-ET:397K DcQs2uePvMU:8,993")
        self.assertEqual(ig_reels.main([raw, "--out", out]), 0)
        with open(os.path.join(out, "reels.md"), encoding="utf-8") as f:
            md = f.read()
        self.assertIn("| 2025-12 | 1 | 527,000 | 527,000 | 1 |", md)


if __name__ == "__main__":
    unittest.main()
