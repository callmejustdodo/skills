"""네트워크 없이 스크립트 로직을 검증한다.

    python3 -m unittest discover -s landing-redesign/tests

배포 확인은 임시 폴더를 localhost http.server로 띄워 끝까지 돌려본다.
글꼴 비교 렌더링은 Chrome이 있고 인터넷이 될 때만 의미가 있어서, 여기서는 HTML 생성까지만 본다.
"""
import functools
import http.server
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
SCRIPTS = os.path.join(SKILL, "scripts")
sys.path.insert(0, SCRIPTS)

import font_compare  # noqa: E402
import make_boards  # noqa: E402
import verify_deploy  # noqa: E402

from PIL import Image  # noqa: E402


def quiet(fn, *args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = fn(*args)
    return code, out.getvalue(), err.getvalue()


class MakeBoardsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        for name, color in (("a.png", "#000000"), ("b.png", "#3f4cff")):
            Image.new("RGB", (1440, 900), color).save(os.path.join(self.dir, name))

    def tearDown(self):
        self.tmp.cleanup()

    def write_spec(self, tiles):
        spec = {"boards": [{"id": "C", "title": "C. 1기 초대장", "subtitle": "검은 바탕에 명조 제목", "tiles": tiles}]}
        path = os.path.join(self.dir, "boards.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(spec, f, ensure_ascii=False)
        return path

    def test_board_is_written_with_relative_paths(self):
        spec = self.write_spec([
            {"image": "a.png", "caption": "peerscale.com 첫 화면", "note": "검정 바탕"},
            {"image": "b.png", "caption": "21st · Waitlist Hero", "note": "가운데 입력칸"},
        ])
        out_dir = os.path.join(self.dir, "boards")
        code, out, _ = quiet(make_boards.main, [spec, "--out-dir", out_dir])
        self.assertEqual(code, 0)
        board = os.path.join(out_dir, "direction-C.jpg")
        self.assertTrue(os.path.exists(board))
        with Image.open(board) as im:
            w, h = im.size
        self.assertEqual(w, 2400)
        self.assertGreater(h, 600)
        self.assertIn("보드 저장", out)

    def test_missing_image_warns_but_still_writes(self):
        spec = self.write_spec([{"image": "nope.png", "caption": "x", "note": "y"}])
        out_dir = os.path.join(self.dir, "boards")
        code, _, err = quiet(make_boards.main, [spec, "--out-dir", out_dir])
        self.assertEqual(code, 1)
        self.assertIn("nope.png", err)
        self.assertTrue(os.path.exists(os.path.join(out_dir, "direction-C.jpg")))

    def test_empty_spec_is_refused(self):
        path = os.path.join(self.dir, "empty.json")
        with open(path, "w") as f:
            json.dump({"boards": []}, f)
        code, _, err = quiet(make_boards.main, [path, "--out-dir", self.dir])
        self.assertEqual(code, 2)
        self.assertIn("보드가 없습니다", err)


class FontCompareTest(unittest.TestCase):
    def test_parse_and_css_url(self):
        fonts = font_compare.parse_fonts("Hahmlet:300, Noto Serif KR:300,Gowun Batang")
        self.assertEqual(fonts, [("Hahmlet", 300), ("Noto Serif KR", 300), ("Gowun Batang", 400)])
        url = font_compare.google_css_url(fonts + [("Hahmlet", 400)])
        self.assertIn("family=Hahmlet:wght@300;400", url)
        self.assertIn("family=Noto+Serif+KR:wght@300", url)

    def test_html_only_marks_accent_line_and_escapes(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "fonts.png")
            code, _, _ = quiet(font_compare.main, [
                "--text", "대표님 회사의 AI팀,|<4주> 만에 출근합니다", "--fonts", "Hahmlet:300",
                "--accent", "#7c88ff", "--accent-line", "2", "--out", out, "--html-only"])
            self.assertEqual(code, 0)
            with open(os.path.join(d, "fonts.html"), encoding="utf-8") as f:
                page = f.read()
            self.assertIn('<span style="color:#7c88ff">&lt;4주&gt; 만에 출근합니다</span>', page)
            self.assertIn("font-family:'Hahmlet';font-weight:300", page)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class VerifyDeployTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = cls.tmp.name
        with open(os.path.join(root, "index.html"), "w", encoding="utf-8") as f:
            f.write('<p class="lead">우리 회사를 위한 맞춤 에이전트 팀을, 4주 동안 같이 만듭니다.</p>')
        os.makedirs(os.path.join(root, "design"))
        with open(os.path.join(root, "design", "logo.png"), "wb") as f:
            f.write(b"png")
        handler = functools.partial(Handler, directory=root)
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.tmp.cleanup()

    def test_all_checks_pass(self):
        code, out, _ = quiet(verify_deploy.main, [
            self.url, "--expect", "4주 동안 같이 만듭니다", "--ok", "design/logo.png",
            "--absent", "index-build3.html", "--retries", "0"])
        self.assertEqual(code, 0, out)
        self.assertIn("결과: 모두 통과", out)

    def test_stale_sentence_fails_after_retries(self):
        code, out, _ = quiet(verify_deploy.main, [
            self.url, "--expect", "옛날 문장", "--retries", "1", "--wait", "0"])
        self.assertEqual(code, 1)
        self.assertIn("실패: 문장 없음 → 옛날 문장", out)
        self.assertIn("대기:", out)

    def test_file_that_should_be_absent_is_reported(self):
        code, out, _ = quiet(verify_deploy.main, [self.url, "--absent", "index.html", "--retries", "0"])
        self.assertEqual(code, 1)
        self.assertIn("실패: 200 index.html (올라가지 않아야 함)", out)


CHROME = next((c for c in [os.environ.get("CHROME_BIN", "")] + font_compare.CHROME_CANDIDATES[1:] if c and os.path.exists(c)), None)


@unittest.skipUnless(CHROME and shutil.which("node"), "Chrome와 Node가 있을 때만")
class BrowserTest(unittest.TestCase):
    PAGE = """<!doctype html><title>폼</title><h1>제목</h1><p>본문</p>
<form id="f"><input id="n"><p id="s"></p></form>
<script>document.getElementById('f').addEventListener('submit', e => { e.preventDefault();
  document.getElementById('s').textContent = document.getElementById('n').value ? '완료' : '성함을 적어 주세요.'; });</script>"""

    def run_browser(self, *args):
        return subprocess.run(["node", os.path.join(SCRIPTS, "browser.mjs"), *args],
                              capture_output=True, text=True, timeout=120)

    def test_eval_shot_and_measure(self):
        with tempfile.TemporaryDirectory() as d:
            page = os.path.join(d, "index.html")
            with open(page, "w", encoding="utf-8") as f:
                f.write(self.PAGE)
            url = "file://" + page
            r = self.run_browser("eval", url, "--wait", "200", "--js",
                                 "const f = document.getElementById('f'); f.requestSubmit();"
                                 " const empty = document.getElementById('s').textContent;"
                                 " document.getElementById('n').value = '홍길동'; f.requestSubmit();"
                                 " return { empty, filled: document.getElementById('s').textContent };")
            self.assertEqual(r.returncode, 0, r.stderr)
            out = json.loads(r.stdout)
            self.assertEqual(out["result"], {"empty": "성함을 적어 주세요.", "filled": "완료"})
            self.assertEqual(out["problems"], [])

            r = self.run_browser("shot", url, "--out", os.path.join(d, "s.png"), "--scroll", "0,300",
                                 "--width", "390", "--height", "844", "--wait", "200")
            self.assertEqual(r.returncode, 0, r.stderr)
            with Image.open(os.path.join(d, "s-y0.png")) as im:
                self.assertEqual(im.size, (390, 844))
            self.assertTrue(os.path.exists(os.path.join(d, "s-y300.png")))

            r = self.run_browser("measure", url, "--wait", "200")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["heading"]["text"], "제목")

    def test_console_error_fails(self):
        with tempfile.TemporaryDirectory() as d:
            page = os.path.join(d, "e.html")
            with open(page, "w", encoding="utf-8") as f:
                f.write("<script>console.error('boom')</script><h1>x</h1>")
            r = self.run_browser("eval", "file://" + page, "--wait", "200", "--js", "return 1")
            self.assertEqual(r.returncode, 1)
            self.assertIn("console.error: boom", r.stdout)


class InspectLocalTest(unittest.TestCase):
    def test_refuses_folder_without_index(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run(["bash", os.path.join(SCRIPTS, "inspect_local.sh"), d, os.path.join(d, "out")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertIn("index.html이 없습니다", r.stderr)


if __name__ == "__main__":
    unittest.main()
