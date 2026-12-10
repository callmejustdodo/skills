"""ad_search.py를 검증한다.

    python3 -m unittest discover -s brand-ads-finder/tests
"""
import contextlib
import csv
import io
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import ad_search  # noqa: E402


class Urls(unittest.TestCase):
    def test_brand_domain_alias(self):
        urls = ad_search.search_urls("풀리사주", "https://www.pully.today/saju", ["Wellnessode", "풀리사주", ""])
        by = {(lib, what): url for lib, what, url in urls}
        brand = by[("Meta", "브랜드명")]
        self.assertIn("search_type=keyword_unordered", brand)
        self.assertIn("sort_data[mode]=total_impressions", brand)
        site = by[("Meta", "웹사이트 주소 pully.today")]
        self.assertIn("q=%22pully.today%22", site)
        self.assertIn("keyword_exact_phrase", site)
        self.assertIn("q=%22Wellnessode%22", by[("Meta", "계정 이름 Wellnessode")])
        self.assertIn("domain=pully.today", by[("Google·YouTube", "웹사이트 주소 pully.today")])
        self.assertEqual(sum(1 for lib, what, _ in urls if lib == "Meta" and what.startswith("계정 이름")), 1)
        self.assertIn(("TikTok", "광고주 Wellnessode (EU 노출분)"), by)

    def test_domains_worldwide_and_link_hub(self):
        urls = ad_search.search_urls("풀리", ["pully.today", "https://app.pully.today/x", "https://linktr.ee/pully?a=1"])
        by = {(lib, what): url for lib, what, url in urls}
        self.assertIn("country=ALL", by[("Meta", "웹사이트 주소 pully.today (전 세계)")])
        self.assertIn(("Google·YouTube", "웹사이트 주소 app.pully.today"), by)
        hub = by[("Meta", "링크 허브 linktr.ee/pully")]
        self.assertIn("q=%22linktr.ee/pully%22", hub)
        self.assertFalse(any("linktr.ee" in what for lib, what in by if lib == "Google·YouTube"))
        self.assertFalse(any("linktr.ee" in what for lib, what in by if lib == "Naver"))

    def test_cli_urls(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(ad_search.main(["urls", "--brand", "데모", "--domain", "demo.kr", "lp.demo.kr", "--alias", "다른"]), 0)
        self.assertIn("계정 이름 다른", buf.getvalue())
        self.assertIn("웹사이트 주소 lp.demo.kr (전 세계)", buf.getvalue())


class Report(unittest.TestCase):
    def test_report(self):
        out = tempfile.mkdtemp()
        raw = os.path.join(out, "ads_raw.txt")
        with open(raw, "w", encoding="utf-8") as f:
            f.write("# 주석\n"
                    "Meta|1|2239042817023585|2026-08-01|Wellnessode|평생|연예인 사주 화제|https://pully.today/saju|책 펼치는 손\n"
                    "Meta|2|(마스킹됨)|2026-12-08|Pully|인연|운명의 실|https://pully.today/|\n"
                    "YouTube||gG67cGdvMWU|2026-01-01|주식회사 풀리|재회|재회 Top3|https://pully.today/||2026-02-15\n")
        self.assertEqual(ad_search.main(["report", raw, "--out", out, "--brand", "풀리사주", "--as-of", "2026-12-10"]), 0)
        with open(os.path.join(out, "ads.csv"), encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["bucket"], "90일+")
        self.assertEqual(rows[0]["url"], "https://www.facebook.com/ads/library/?id=2239042817023585")
        self.assertEqual(rows[1]["url"], "")
        self.assertEqual(rows[2]["days"], "45")
        self.assertEqual(rows[2]["url"], "https://www.youtube.com/watch?v=gG67cGdvMWU")
        with open(os.path.join(out, "ads.md"), encoding="utf-8") as f:
            md = f.read()
        self.assertIn("광고 3개, 계정 3개", md)
        self.assertIn("| Wellnessode | Meta | 1 |", md)
        self.assertIn("[열기](https://www.facebook.com/ads/library/?id=2239042817023585)", md)

    def test_empty(self):
        out = tempfile.mkdtemp()
        raw = os.path.join(out, "ads_raw.txt")
        open(raw, "w").close()
        self.assertEqual(ad_search.main(["report", raw, "--out", out, "--brand", "x"]), 1)


if __name__ == "__main__":
    unittest.main()
