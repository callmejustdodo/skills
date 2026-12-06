"""네트워크 없이 스크립트 로직을 검증한다.

    python3 -m unittest discover -s company-sales-brief/tests

크롤링은 임시 폴더에 만든 가짜 사이트를 localhost http.server로 띄워 끝까지 돌려본다.
이미지 자르기 테스트는 sips가 있을 때, PDF 테스트는 Chrome과 poppler가 있을 때만 돈다.
"""
import functools
import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
SCRIPTS = os.path.join(SKILL, "scripts")
sys.path.insert(0, SCRIPTS)

import capture  # noqa: E402
import crawl  # noqa: E402
import post_slack  # noqa: E402
import render_pdf  # noqa: E402
import slice_images  # noqa: E402

FOOTER = """<footer><p>상호명: 데모랩 | 대표자: 홍길동</p><p>사업자등록번호: 123-45-67890</p>
<p>통신판매업신고번호: 제2026-서울강남-0001호</p></footer>"""
NAV = '<nav><a href="/">홈</a><a href="/camp">부트캠프</a><a href="https://">학원 AX</a><a href="https://">커머스 AX</a></nav>'
HAS_CHROME = any(c and os.path.exists(c) for c in capture.CANDIDATES)


def page(title, body, desc=True):
    meta = '<meta name="description" content="데모 설명">' if desc else ""
    return (f"<html><head><title>{title}</title>{meta}</head><body>{NAV}{body}"
            f"<script>var x='숨김';</script>{FOOTER}</body></html>")


class ParseTest(unittest.TestCase):
    def test_parse_page_basics(self):
        html = page("데모", '<h1>AI팀 구축</h1><img src="https://cdn.imweb.me/upload/S2026091600aa/a.png" alt="배너">'
                          '<svg><title>Instagram icon</title></svg>', desc=False)
        pg = crawl.parse_page(html, "https://demo.test/")
        self.assertEqual(pg["title"], "데모")
        self.assertIn("AI팀 구축", pg["lines"])
        self.assertFalse(any("숨김" in l for l in pg["lines"]))
        self.assertIn("[이미지: 배너]", pg["lines"])
        self.assertEqual(pg["imweb_site_date"], "20260916")
        self.assertIn("아임웹(imweb)", pg["platform"])
        audit = crawl.audit_page(pg)
        self.assertEqual(audit["placeholder_links"], ["학원 AX", "커머스 AX"])
        self.assertTrue(audit["missing_meta_description"])

    def test_unlabeled_link_takes_next_text(self):
        html = ('<div><a href="https://"></a><img src="/i.png" alt="학원 AX"></div>'
                '<div><a href="https://"></a><span>예비창업</span></div>'
                '<a href="https://"><img src="/x.png" alt="마케팅 AX"><p>마케팅 AX</p></a>')
        pg = crawl.parse_page(html, "https://demo.test/")
        self.assertEqual(crawl.audit_page(pg)["placeholder_links"], ["근처: 학원 AX", "근처: 예비창업", "마케팅 AX"])

    def test_template_content_is_read(self):
        pg = crawl.parse_page("<template><p>월매출 평균</p></template>", "https://demo.test/")
        self.assertIn("월매출 평균", pg["lines"])

    def test_boilerplate_and_business_info(self):
        pages = [crawl.parse_page(page(f"p{i}", f"<p>본문 {i}</p>"), f"https://demo.test/{i}") for i in range(3)]
        common, pages = crawl.split_boilerplate(pages)
        self.assertIn("사업자등록번호: 123-45-67890", common)
        self.assertEqual(pages[1]["body"], ["본문 1"])
        self.assertTrue(any(crawl.BIZ_RE.search(l) for l in common))

    def test_image_heavy_and_low_text(self):
        imgs = "".join(f'<img src="/d{i}.jpg">' for i in range(6))
        pg = crawl.parse_page(page("상세", f"<p>짧음</p>{imgs}"), "https://demo.test/p")
        self.assertTrue(crawl.audit_page(pg)["image_heavy"])
        empty = crawl.parse_page('<html><body><div id="root"></div></body></html>', "https://demo.test/app")
        self.assertTrue(crawl.audit_page(empty)["low_text"])

    def test_decode_cp949(self):
        raw = '<html><head><meta charset="euc-kr"><title>데모상회</title></head><body>대표자: 홍길동</body></html>'.encode("cp949")
        text, enc, lossy = crawl.decode_html(raw)
        self.assertEqual(enc, "cp949")
        self.assertFalse(lossy)
        self.assertEqual(crawl.parse_page(text, "https://demo.test/")["title"], "데모상회")
        text, enc, _ = crawl.decode_html(raw.replace(b'<meta charset="euc-kr">', b""))  # 선언 없어도 CP949로
        self.assertIn("홍길동", text)

    def test_robots_and_skip_paths(self):
        self.assertFalse(crawl.allowed("https://demo.test/?mode=privacy", ["/?mode*"]))
        self.assertFalse(crawl.allowed("https://demo.test/shop_cart", ["/shop_cart"]))
        self.assertTrue(crawl.allowed("https://demo.test/16", ["/?mode*", "/shop_cart"]))
        for p in ["/logout.cm", "/login", "/site_join_agree", "/shop_cart", "/mypage/", "/a/report.pdf"]:
            self.assertTrue(crawl.SKIP_PATH_RE.search(p), p)
        for p in ["/bloginfo", "/cartoon-class", "/joiner-story", "/catalog"]:
            self.assertFalse(crawl.SKIP_PATH_RE.search(p), p)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    blocked = set()

    def do_GET(self):
        if self.path in self.blocked:
            self.send_error(403)
            return
        super().do_GET()

    def log_message(self, *a):
        pass


class CrawlEndToEndTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.out = tempfile.mkdtemp()
        QuietHandler.blocked = set()
        handler = functools.partial(QuietHandler, directory=self.root)
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        filler = "".join(f"<url><loc>{self.base}/p{i}.html</loc></url>" for i in range(45))
        files = {
            "index.html": page("데모 AI", "<h2>4주 만에 AI팀</h2>"),
            "camp": page("데모 AI", '<p>스킨 케어 오일</p>'),
            "product.html": page("상품", "<p>짧음</p>" + "".join(f'<img src="/i{i}.jpg">' for i in range(6))),
            "secret.html": page("비공개", "<p>크롤링 금지</p>"),
            "extra.html": page("외부 판매", "<p>추가 페이지</p>"),
            "robots.txt": f"User-agent: *\nDisallow: /secret\nSitemap: {self.base}/sitemap.xml\n",
            "sitemap.xml": f"<urlset><url><loc>{self.base}/product.html</loc></url>"
                           f"<url><loc>{self.base}/secret.html</loc></url>{filler}</urlset>",
        }
        for i in range(45):
            files[f"p{i}.html"] = page(f"p{i}", f"<p>채움 {i}</p>")
        for name, body in files.items():
            with open(os.path.join(self.root, name), "w") as f:
                f.write(body)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        shutil.rmtree(self.root)
        shutil.rmtree(self.out)

    def run_crawl(self, *args):
        return subprocess.run([sys.executable, os.path.join(SCRIPTS, "crawl.py"), *args, "--out", self.out],
                              capture_output=True, text=True, timeout=120)

    def load(self):
        with open(os.path.join(self.out, "crawl.json")) as f:
            data = json.load(f)
        with open(os.path.join(self.out, "crawl.md")) as f:
            return data, f.read()

    def test_crawl(self):
        r = self.run_crawl(self.base + "/", "--max-pages", "6", "--extra", self.base + "/extra.html")
        self.assertEqual(r.returncode, 0, r.stderr)
        data, md = self.load()
        urls = {p["url"] for p in data["pages"]}
        self.assertIn(self.base + "/extra.html", urls)  # --extra는 상한보다 먼저 읽는다
        self.assertIn(self.base + "/camp", urls)  # 메인 링크가 sitemap보다 먼저
        self.assertNotIn(self.base + "/secret.html", urls)
        self.assertEqual(len(data["pages"]), 6)
        self.assertGreater(data["summary"]["skipped"]["over_max_pages"], 0)
        self.assertIn("데모 AI", data["summary"]["duplicate_titles"])
        self.assertTrue(any("123-45-67890" in l for l in data["summary"]["business_info"]))
        self.assertIn("빈 링크(https://) 2개", md)
        self.assertIn("스킨 케어 오일", md)
        self.assertIn("URL을 못 읽었어요", r.stdout)
        self.assertIn("상한 초과 43개", md)

    def test_blocked_home_continues_with_extra(self):
        QuietHandler.blocked = {"/"}
        r = self.run_crawl(self.base + "/")
        self.assertNotEqual(r.returncode, 0)
        r = self.run_crawl(self.base + "/", "--extra", self.base + "/product.html")
        self.assertEqual(r.returncode, 0, r.stderr)
        data, md = self.load()
        self.assertIn(self.base + "/product.html", {p["url"] for p in data["pages"]})
        self.assertIn("읽기 실패 HTTP 403", md)


@unittest.skipUnless(shutil.which("sips"), "sips 없음 (macOS 전용)")
class SliceTest(unittest.TestCase):
    def test_plan_slices(self):
        self.assertEqual(slice_images.plan_slices(900, 1300), [(0, 900)])
        parts = slice_images.plan_slices(3000, 1300, overlap=60)
        self.assertEqual(parts[0], (0, 1300))
        self.assertEqual(parts[-1][0] + parts[-1][1], 3000)
        for (y1, h1), (y2, _) in zip(parts, parts[1:]):
            self.assertLess(y2, y1 + h1)  # 조각끼리 겹친다

    def test_slices_keep_exact_rows(self):
        """행 번호를 색으로 새긴 이미지를 잘라, 조각마다 첫 행·마지막 행이 계획과 같은지 본다.
        (sips --cropOffset은 offset 0에서 가운데를 자르는 등 행 범위가 틀린다)"""
        tmp = tempfile.mkdtemp()
        try:
            w, h = 40, 2400
            rows = [bytes([0, y % 256, y // 256]) * w for y in range(h)]  # BGR: R=y//256, G=y%256
            src_bmp = os.path.join(tmp, "src.bmp")
            slice_images.write_bmp(src_bmp, w, 24, rows)
            src = os.path.join(tmp, "src.png")
            slice_images.sips("-s", "format", "png", src_bmp, "--out", src)
            paths, (ow, oh) = slice_images.slice_file(src, os.path.join(tmp, "t"), 1300, 800)
            self.assertEqual((ow, oh), (w, h))
            for p, (y, sh) in zip(paths, slice_images.plan_slices(h, 1300)):
                chk = p + ".bmp"
                slice_images.sips("-s", "format", "bmp", p, "--out", chk)
                _, ch, _, got = slice_images.read_bmp(chk)
                self.assertEqual(ch, sh)
                self.assertEqual(got[0][2] * 256 + got[0][1], y)
                self.assertEqual(got[-1][2] * 256 + got[-1][1], y + sh - 1)
        finally:
            shutil.rmtree(tmp)


class RenderCheckTest(unittest.TestCase):
    def test_warnings(self):
        # 실제 리포트에서 잰 값: 넘친 페이지 0.23, 의도한 2쪽 장의 둘째 쪽 0.46
        pages = [{"page": 1, "first": "CALL BRIEF", "lines": 80, "fill": 1.0},
                 {"page": 2, "first": "판매 방식의 특징", "lines": 10, "fill": 0.23},
                 {"page": 3, "first": "02 회사 개요", "lines": 29, "fill": 0.8},
                 {"page": 4, "first": "예상 반론과 대응", "lines": 19, "fill": 0.46},
                 {"page": 5, "first": "12 조사 방법과 출처", "lines": 9, "fill": 0.2}]
        w = render_pdf.check(pages, brief=True)
        self.assertEqual(len(w), 2)
        self.assertIn("p2", w[0])
        self.assertIn("1페이지 요약", w[1])
        ok = [{"page": 1, "first": "CALL BRIEF", "lines": 80, "fill": 1.0},
              {"page": 2, "first": "01 핵심 요약", "lines": 40, "fill": 0.7}]
        self.assertEqual(render_pdf.check(ok, brief=True), [])

    def test_numbers_are_not_chapter_titles(self):
        for first in ["2024.05 사이트 개설", "39.9만원 VOD", "15분 통화"]:
            pages = [{"page": 1, "first": "CALL BRIEF", "lines": 80, "fill": 1.0},
                     {"page": 2, "first": first, "lines": 5, "fill": 0.2}]
            w = render_pdf.check(pages, brief=True)
            self.assertEqual(len(w), 2, first)

    def test_placeholders(self):
        pages = [{"page": 1, "first": "CALL BRIEF", "lines": 80, "fill": 1.0, "placeholders": 3},
                 {"page": 2, "first": "01 핵심 요약", "lines": 40, "fill": 0.7, "placeholders": 0}]
        w = render_pdf.check(pages, brief=True)
        self.assertEqual(len(w), 1)
        self.assertIn("p1(3)", w[0])

    @unittest.skipUnless(shutil.which("pdftotext") and HAS_CHROME, "Chrome·poppler 없음")
    def test_template_renders(self):
        out = tempfile.mkdtemp(prefix="t #%")  # 경로에 #, % 가 있어도 렌더링돼야 한다
        try:
            html = os.path.join(out, "report.html")
            shutil.copy(os.path.join(SKILL, "assets", "report-template.html"), html)
            pdf = os.path.join(out, "t.pdf")
            r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "render_pdf.py"), html, pdf, "--brief"],
                               capture_output=True, text=True, timeout=180)
            self.assertEqual(r.returncode, 0, r.stderr)
            pages = render_pdf.page_map(pdf)
            self.assertGreaterEqual(len(pages), 12)
            self.assertTrue(pages[1]["first"].startswith("01"), pages[1]["first"])
            self.assertIn("채우지 않은", r.stdout)  # 빈 템플릿이니 자리 경고가 나야 한다
        finally:
            shutil.rmtree(out)


class SlackTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.creds = os.path.join(self.tmp, "c.json")
        bots = [
            {"name": "김세일즈", "home_channel_id": "CSALES", "slack_credentials": {"SLACK_BOT_TOKEN": "xoxb-sales"}},
            {"name": "김마케터", "home_channel_id": "CMKT", "slack_credentials": {"SLACK_BOT_TOKEN": "xoxb-mkt"}},
        ]
        with open(self.creds, "w") as f:
            json.dump({"bots": bots}, f, ensure_ascii=False)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_bot_by_name(self):
        self.assertEqual(post_slack.resolve_target("김세일즈", None, self.creds, env={}),
                         ("xoxb-sales", "CSALES", "김세일즈"))
        self.assertEqual(post_slack.resolve_target("김세일즈", "COTHER", self.creds, env={})[1], "COTHER")

    def test_unknown_bot_lists_names(self):
        with self.assertRaises(SystemExit) as cm:
            post_slack.resolve_target("김경리", None, self.creds, env={})
        self.assertIn("김세일즈", str(cm.exception))
        self.assertIn("김마케터", str(cm.exception))

    def test_env_bot_needs_flag(self):
        env = {"SLACK_BOT_TOKEN": "xoxb-env", "SLACK_CHANNEL": "CENV"}
        with self.assertRaises(SystemExit):
            post_slack.resolve_target(None, None, None, env=env)
        self.assertEqual(post_slack.resolve_target(None, None, None, env=env, use_env=True)[:2], ("xoxb-env", "CENV"))

    def test_list_bots_hides_tokens(self):
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "post_slack.py"), "--list-bots", "--creds", self.creds],
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("김세일즈", r.stdout)
        self.assertNotIn("xoxb", r.stdout + r.stderr)

    def test_message_file_is_verbatim(self):
        path = os.path.join(self.tmp, "m.txt")
        text = "대표님, $HOME 과 `date` 그리고 \\n 은 그대로!"
        with open(path, "w") as f:
            f.write(text + "\n")
        self.assertEqual(post_slack.read_message(None, path), text)
        with self.assertRaises(SystemExit):
            post_slack.read_message("  ", None)


if __name__ == "__main__":
    unittest.main()
