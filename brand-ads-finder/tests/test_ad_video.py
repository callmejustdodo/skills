"""ad_video.py를 검증한다. frames 테스트는 ffmpeg가 있을 때만 돈다.

    python3 -m unittest discover -s brand-ads-finder/tests
"""
import contextlib
import csv
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import ad_video  # noqa: E402


def ad(i, bucket, rank, days):
    return {"library": "Meta", "ad_id": str(i), "url": f"https://x/{i}", "account": "A", "start": "2026-01-01",
            "days": str(days), "bucket": bucket, "rank": rank, "angle": "", "copy": ""}


class Pick(unittest.TestCase):
    def test_order(self):
        ads = [ad(1, "30일 미만", "1", 5), ad(2, "90일+", "", 120), ad(3, "30–90일", "3", 40),
               ad(4, "90일+", "2", 95), ad(5, "30–90일", "", 60)]
        self.assertEqual([a["ad_id"] for a in ad_video.pick(ads, 4)], ["4", "2", "3", "5"])

    def test_cli_writes_winners(self):
        out = tempfile.mkdtemp()
        path = os.path.join(out, "ads.csv")
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(ad(1, "", "", 0)))
            w.writeheader()
            w.writerows([ad(1, "30일 미만", "2", 3), ad(2, "30일 미만", "1", 7)])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(ad_video.main(["pick", path, "--out", out, "--top", "1"]), 0)
        self.assertIn("추정", buf.getvalue())
        with open(os.path.join(out, "winners.tsv"), encoding="utf-8") as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        self.assertEqual([r["ad_id"] for r in rows], ["2"])


class Helpers(unittest.TestCase):
    def test_safe_name(self):
        self.assertEqual(ad_video.safe_name("Meta", "(마스킹됨)"), "Meta-_마스킹됨")
        self.assertEqual(ad_video.safe_name("YouTube", "gG67cGdvMWU"), "YouTube-gG67cGdvMWU")

    def test_parse_scene_times(self):
        log = "[Parsed_showinfo_1] n:0 pts:512 pts_time:1.5 duration\n[Parsed_showinfo_1] n:1 pts_time:4.04 x"
        self.assertEqual(ad_video.parse_scene_times(log), [1.5, 4.04])


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg 없음")
class Frames(unittest.TestCase):
    def test_frames_on_generated_video(self):
        tmp = tempfile.mkdtemp()
        src = os.path.join(tmp, "Meta-1.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=red:s=160x284:d=2",
                        "-f", "lavfi", "-i", "color=c=blue:s=160x284:d=2", "-f", "lavfi",
                        "-i", "sine=frequency=440:duration=4", "-filter_complex", "[0:v][1:v]concat=n=2:v=1[v]",
                        "-map", "[v]", "-map", "2:a", "-shortest", "-pix_fmt", "yuv420p", src], check=True)
        out = os.path.join(tmp, "analysis")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ad_video.main(["frames", tmp, "--out", out]), 0)
        folder = os.path.join(out, "Meta-1")
        names = os.listdir(folder)
        self.assertIn("hook-0.0s.jpg", names)
        self.assertIn("hook-3.0s.jpg", names)
        self.assertIn("sheet.jpg", names)
        self.assertIn("audio.wav", names)
        with open(os.path.join(folder, "meta.json"), encoding="utf-8") as f:
            meta = json.load(f)
        self.assertAlmostEqual(meta["duration"], 4.0, delta=0.2)
        self.assertTrue(any(1.8 <= t <= 2.2 for t in meta["scene_changes"]), meta["scene_changes"])


if __name__ == "__main__":
    unittest.main()
