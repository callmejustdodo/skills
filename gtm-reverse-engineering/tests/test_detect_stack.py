"""detect_stack.py를 네트워크 없이 검증한다.

    python3 -m unittest discover -s gtm-reverse-engineering/tests

마지막 테스트만 localhost http.server로 가짜 사이트를 띄워 main()을 끝까지 돌린다 (GTM 조회는 끈다).
"""
import functools
import http.server
import json
import os
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import detect_stack  # noqa: E402

HTML = """<!doctype html><html><head><meta charset="utf-8">
<title>데모브랜드 | 하루 10분 습관</title>
<meta property="og:description" content="하루 10분으로 바꾸는 습관">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-ABC1234XYZ"></script>
<script>!function(f,b,e,v,n,t,s){}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
fbq('init', '123456789012345'); fbq('track', 'PageView');</script>
<script src="//wcs.naver.net/wcslog.js"></script><script>wcs_add["wa"] = "s_1a2b3c4d";</script>
<script src="https://cdn.channel.io/plugin/ch-plugin-web.js"></script>
<script src="/static/app.js"></script>
<script src="https://cdn.demo.kr/bundle.js?v=1"></script>
<script src="https://other-cdn.com/lib.js"></script>
</head><body>
<a href="https://www.instagram.com/demobrand/">인스타</a>
<a href="https://www.instagram.com/p/Cxyz123/">게시물</a>
<a href="https://www.youtube.com/@demobrand">유튜브</a>
<a href="https://pf.kakao.com/_xAbCdE">카카오 채널</a>
<a href="https://www.facebook.com/sharer/sharer.php?u=x">공유</a>
<a href="https://www.facebook.com/demobrand.kr">페이스북</a>
<a href="https://blog.naver.com/demobrand">블로그</a>
<a href="https://apps.apple.com/kr/app/demo/id1234567890">앱</a>
<a href="/event?utm_source=insta&utm_campaign=spring_sale">이벤트</a>
</body></html>"""

GTM_JS = "var x='https://analytics.tiktok.com/i18n/pixel/events.js';ttq.load('C9ABCDEF1234567890');" \
         "kakaoPixel('1234567890123456789').pageView();"


class DetectTools(unittest.TestCase):
    def setUp(self):
        self.tools = detect_stack.detect_tools(HTML, "home")

    def test_pixels_and_ids(self):
        self.assertEqual(self.tools["Meta Pixel"]["ids"], ["123456789012345"])
        self.assertEqual(self.tools["Google Analytics 4"]["ids"], ["G-ABC1234XYZ"])
        self.assertEqual(self.tools["Naver 광고 전환(wcs)"]["ids"], ["s_1a2b3c4d"])
        self.assertIn("채널톡(Channel Talk)", self.tools)

    def test_id_patterns_are_case_sensitive(self):
        tools = detect_stack.detect_tools('"alpha-g-box-outline":1,"gtm-abcd":2', "x")
        self.assertNotIn("Google Analytics 4", tools)
        self.assertNotIn("Google Tag Manager", tools)

    def test_absent_tools_not_reported(self):
        self.assertNotIn("TikTok Pixel", self.tools)
        self.assertNotIn("Shopify", self.tools)

    def test_gtm_container_adds_tools_with_source(self):
        result = detect_stack.analyze([("https://www.demo.kr/", HTML)], {"GTM-AB12CD": GTM_JS}, brand="데모브랜드")
        tiktok = result["tools"]["TikTok Pixel"]
        self.assertEqual(tiktok["ids"], ["C9ABCDEF1234567890"])
        self.assertEqual(tiktok["sources"], ["GTM 컨테이너 GTM-AB12CD"])
        self.assertEqual(result["tools"]["Kakao Pixel"]["ids"], ["1234567890123456789"])


class Scripts(unittest.TestCase):
    def test_site_key(self):
        self.assertEqual(detect_stack.site_key("shop.29cm.co.kr"), "29cm.co.kr")
        self.assertEqual(detect_stack.site_key("cdn.example.com"), "example.com")

    def test_first_party_scripts_only(self):
        urls = detect_stack.first_party_scripts("https://www.demo.kr/", HTML)
        self.assertEqual(urls, ["https://www.demo.kr/static/app.js", "https://cdn.demo.kr/bundle.js?v=1"])

    def test_bundle_tools_are_attributed_to_script(self):
        r = detect_stack.analyze([("https://www.demo.kr/", "<html></html>")],
                                 script_texts={"https://www.demo.kr/static/app.js?v=2": GTM_JS})
        self.assertEqual(r["tools"]["TikTok Pixel"]["sources"], ["스크립트 app.js"])


class Socials(unittest.TestCase):
    def test_extracts_accounts_and_skips_post_and_share_links(self):
        s = detect_stack.extract_socials(HTML)
        self.assertEqual(s["Instagram"], ["demobrand"])
        self.assertEqual(s["Facebook"], ["demobrand.kr"])
        self.assertEqual(s["YouTube"], ["@demobrand"])
        self.assertEqual(s["카카오톡 채널"], ["_xAbCdE"])
        self.assertEqual(s["네이버 블로그"], ["demobrand"])
        self.assertEqual(s["App Store"], ["id1234567890"])

    def test_link_hub_menu_links_are_not_accounts(self):
        hub = '<a href="https://linktr.ee/marketplace">x</a><a href="https://linktr.ee/blog">y</a>'
        self.assertNotIn("링크 허브", detect_stack.extract_socials(hub, "linktr.ee"))
        self.assertNotIn("링크 허브", detect_stack.extract_socials('<a href="https://linktr.ee/help">', "demo.kr"))
        self.assertEqual(detect_stack.extract_socials('<a href="https://linktr.ee/demo">', "demo.kr")["링크 허브"],
                         ["demo"])

    def test_escaped_json_urls(self):
        s = detect_stack.extract_socials('{"url":"https:\\/\\/www.instagram.com\\/demobrand\\/"}')
        self.assertEqual(s["Instagram"], ["demobrand"])

    def test_social_url(self):
        self.assertEqual(detect_stack.social_url("Instagram", "demobrand"), "https://www.instagram.com/demobrand/")
        self.assertEqual(detect_stack.social_url("App Store", "id1"), "https://apps.apple.com/app/id1")


class Analyze(unittest.TestCase):
    def test_result_shape(self):
        r = detect_stack.analyze([("https://www.demo.kr/", HTML)], brand="데모브랜드")
        self.assertEqual(r["domain"], "demo.kr")
        self.assertIn("utm_source=insta", r["utm_params"])
        self.assertEqual(r["pages"]["https://www.demo.kr/"]["title"], "데모브랜드 | 하루 10분 습관")
        meta_url = r["ad_libraries"]["Meta 광고 라이브러리 (키워드)"]
        self.assertIn("country=KR", meta_url)
        self.assertIn("q=%EB%8D%B0%EB%AA%A8", meta_url)
        self.assertIn("domain=demo.kr", r["ad_libraries"]["Google 광고 투명성 센터 (도메인)"])
        site = r["ad_libraries"]["Meta 광고 라이브러리 (웹사이트 주소)"]
        self.assertIn("q=%22demo.kr%22", site)
        self.assertIn("search_type=keyword_exact_phrase", site)

        md = detect_stack.to_markdown(r)
        self.assertIn("| 광고 픽셀 | Meta Pixel | 123456789012345 |", md)

    def test_decode_cp949(self):
        body = "<meta charset='euc-kr'><title>한글</title>".encode("cp949")
        self.assertIn("한글", detect_stack.decode(body))


class EndToEnd(unittest.TestCase):
    def test_main_against_local_site(self):
        site = tempfile.mkdtemp()
        with open(os.path.join(site, "index.html"), "w", encoding="utf-8") as f:
            f.write(HTML)
        os.makedirs(os.path.join(site, "static"))
        with open(os.path.join(site, "static", "app.js"), "w", encoding="utf-8") as f:
            f.write(GTM_JS)
        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass

        handler = functools.partial(Quiet, directory=site)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            out = tempfile.mkdtemp()
            url = f"http://127.0.0.1:{server.server_port}/index.html"
            code = detect_stack.main([url, "--out", out, "--brand", "데모브랜드", "--no-gtm"])
            self.assertEqual(code, 0)
            with open(os.path.join(out, "stack.json"), encoding="utf-8") as f:
                data = json.load(f)
            self.assertIn("Meta Pixel", data["tools"])
            self.assertEqual(data["tools"]["TikTok Pixel"]["sources"], ["스크립트 app.js"])
            self.assertTrue(os.path.exists(os.path.join(out, "stack.md")))
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
