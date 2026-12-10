"""post_inventory.py를 검증한다.

    python3 -m unittest discover -s gtm-reverse-engineering/tests
"""
import csv
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import post_inventory as inv  # noqa: E402


def write(folder, name, text):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


class Helpers(unittest.TestCase):
    def test_tiktok_date_from_id(self):
        self.assertEqual(inv.tiktok_date("7616668356770385173"), "2026-03-13")

    def test_hook_format(self):
        self.assertEqual(inv.hook_format("재회할 사주 TOP 3 🔮"), "랭킹(TOP N)")
        self.assertEqual(inv.hook_format("4장 중 어떤 카드가 먼저 보이나요"), "참여형(고르기)")
        self.assertEqual(inv.hook_format("2026년은 병오년의 기운이"), "시의성 오프닝")
        self.assertEqual(inv.hook_format("화가 강한 사람 특징:"), "특징·유형")
        self.assertEqual(inv.hook_format("연락은 이어지는데"), "기타")

    def test_topic_first_match(self):
        topics = [("재회", "재회|헤어"), ("연애", "연애|인연")]
        self.assertEqual(inv.topic_of("헤어진 인연", topics), "재회")
        self.assertEqual(inv.topic_of("새 인연", topics), "연애")
        self.assertEqual(inv.topic_of("돈", topics), "")


class Main(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        d = self.dir
        self.args = [
            "--out", os.path.join(d, "out"), "--brand", "테스트",
            "--ig", write(d, "ig.txt", "DSukFEfD8bW|R|849|5085||풀리|어떤 사주는 인연을 정리하는 순간\n"
                                       "DUsHNMqj-ET|R|508|30|||2026년은 매력이 드러나는 해\n"
                                       "DPducl5D52W|P|||||비밀.zip\n"),
            "--ig-views", write(d, "reels.tsv", "date\tshortcode\tviews\n2025-12-26\tDSukFEfD8bW\t527000\n"
                                                "2026-02-13\tDUsHNMqj-ET\t397000\n"),
            "--tiktok", write(d, "tt.tsv", "7616668356770385173\t30700\t863\t146\t조상님 띠 TOP3\n"),
            "--tiktok-handle", "brand",
            "--youtube", write(d, "yt.tsv", "gG67cGdvMWU\t20260213\t2768\t7\tNA\t40\t재회할 사주 Top3\n"
                                            "kJW8JAVkGPI\t20260622\t31\t2\tNA\t284\t목이 많으면\n"),
            "--threads", write(d, "th.txt", "DWI8A0FEycI|14|[재회운] 다시 만날 수 있을까\n"
                                            "DdpJKCgkziw|4|brand.today/saju… 브랜드\n"),
            "--threads-handle", "brand",
            "--topics", write(d, "topics.json", json.dumps({"재회": "재회|헤어", "연애": "인연|연애"})),
        ]

    def test_outputs(self):
        self.assertEqual(inv.main(self.args), 0)
        out = os.path.join(self.dir, "out")
        with open(os.path.join(out, "all_posts.csv"), encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 8)
        ig = {r["id"]: r for r in rows if r["platform"] == "Instagram"}
        self.assertEqual(ig["DSukFEfD8bW"]["views"], "527000")
        self.assertEqual(ig["DSukFEfD8bW"]["reactions"], "5934")
        self.assertEqual(ig["DSukFEfD8bW"]["topic"], "연애")
        self.assertEqual(ig["DPducl5D52W"]["type"], "게시물")
        yt = {r["id"]: r for r in rows if r["platform"] == "YouTube"}
        self.assertEqual(yt["gG67cGdvMWU"]["type"], "쇼츠")
        self.assertEqual(yt["kJW8JAVkGPI"]["type"], "롱폼")
        th = {r["id"]: r for r in rows if r["platform"] == "Threads"}
        self.assertEqual(th["DdpJKCgkziw"]["type"], "링크 답글")
        self.assertEqual(th["DWI8A0FEycI"]["type"], "글")
        tt = [r for r in rows if r["platform"] == "TikTok"][0]
        self.assertEqual(tt["url"], "https://www.tiktok.com/@brand/video/7616668356770385173")

        with open(os.path.join(out, "inventory.md"), encoding="utf-8") as f:
            md = f.read()
        self.assertIn("# 테스트 게시물 전수 목록 요약", md)
        self.assertIn("[열기](https://www.instagram.com/p/DSukFEfD8bW/)", md)
        self.assertIn("| 댓글 키워드 CTA 있음 | 1 | 527,000 |", md)
        self.assertNotIn("## 광고", md)

    def test_no_input(self):
        self.assertEqual(inv.main(["--out", self.dir, "--brand", "x"]), 1)


if __name__ == "__main__":
    unittest.main()
