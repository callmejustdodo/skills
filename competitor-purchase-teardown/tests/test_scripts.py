import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import compare_outputs  # noqa: E402
import gemini_run  # noqa: E402
import har_tools  # noqa: E402


def entry(method, url, text="", post="", status=200, mime="application/json", time=120):
    return {
        "startedDateTime": "2026-12-11T15:40:11.000Z",
        "time": time,
        "request": {"method": method, "url": url, "postData": {"text": post} if post else None},
        "response": {"status": status, "content": {"mimeType": mime, "size": len(text), "text": text}},
    }


def listen_body(docs):
    msgs = [[1, [{"documentChange": {"document": {
        "name": f"projects/p/databases/(default)/documents/{path}", "fields": fields}}}]] for path, fields in docs]
    payload = json.dumps(msgs)
    return f"{len(payload)}\n{payload}"


DOC_FIELDS = {
    "title": {"stringValue": "제목"},
    "count": {"integerValue": "3"},
    "costs": {"mapValue": {"fields": {
        "main": {"mapValue": {"fields": {
            "model": {"stringValue": "gemini-3.8-flash"},
            "inputTokens": {"integerValue": "31151"},
            "outputTokens": {"integerValue": "10432"},
            "krw": {"doubleValue": 93.72}}}}}}},
    "parts": {"arrayValue": {"values": [{"stringValue": "a"}, {"booleanValue": True}, {"nullValue": None}]}},
}


class HarToolsTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        entries = [
            entry("GET", "https://example.com/logo.png", mime="image/png"),
            entry("POST", "https://example.com/api/members/0b1c2d3e-1111-2222-3333-444455556666/generate",
                  text='{"status":"done","birth":"1990-01-02 08:30"}', time=57000),
            entry("POST", "https://example.com/api/members/0b1c2d3e-1111-2222-3333-444455557777/generate",
                  text="Part3 생성 중입니다.", status=202),
            entry("GET", "https://firestore.googleapis.com/google.firestore.v1.Firestore/Listen/channel?x=1",
                  text=listen_body([("users/u1/members/m1/loveReports/r1", DOC_FIELDS)])),
            entry("POST", "https://region1.google-analytics.com/g/collect?v=2&en=purchase", post="en=step_view"),
            entry("GET", "https://www.facebook.com/tr?id=1&ev=Purchase"),
            entry("POST", "https://example.com/ingest/e/", post='{"event":"report_done"}'),
        ]
        self.har = os.path.join(self.dir, "network.har")
        with open(self.har, "w") as f:
            json.dump({"log": {"entries": entries}}, f)

    def run_cmd(self, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            result = har_tools.main(list(argv))
        return result, buf.getvalue()

    def test_index_groups_ids_and_skips_static(self):
        rows, out = self.run_cmd("index", self.har, "--out", self.dir)
        self.assertEqual(len(rows), 7)
        self.assertTrue(os.path.exists(os.path.join(self.dir, "entries.json")))
        self.assertIn("   2 ", out)  # both generate calls grouped under one shape
        self.assertIn("/api/members/:id/generate", out)
        self.assertNotIn("logo.png", out)

    def test_calls_masks_dates_and_shows_202(self):
        _, out = self.run_cmd("calls", self.har, "--match", "generate$")
        self.assertIn("57.0s", out)
        self.assertIn("202", out)
        self.assertNotIn("1990-01-02", out)
        self.assertNotIn("08:30", out)

    def test_scan_finds_model_and_tokens(self):
        hits, _ = self.run_cmd("scan", self.har)
        found = {h for _, h in hits}
        self.assertTrue(any("gemini-3.8-flash" in h for h in found))
        self.assertTrue(any(h.lower().startswith("inputtokens") for h in found))

    def test_events(self):
        (ga, ph, meta, _), _ = self.run_cmd("events", self.har)
        self.assertEqual(ga["purchase"], 1)
        self.assertEqual(ga["step_view"], 1)
        self.assertEqual(meta["Purchase"], 1)
        self.assertEqual(ph["report_done"], 1)

    def test_firestore_and_costs(self):
        out = os.path.join(self.dir, "docs.json")
        docs, _ = self.run_cmd("firestore", self.har, "--out", out)
        doc = docs["users/u1/members/m1/loveReports/r1"]
        self.assertEqual(doc["count"], 3)
        self.assertEqual(doc["parts"], ["a", True, None])
        self.assertEqual(har_tools.collection("users/u1/members/m1/loveReports/r1"), "users/members/loveReports")
        rows, _ = self.run_cmd("costs", out)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["inputTokens"], 31151)
        self.assertEqual(rows[0]["field"], "costs.main")

    def test_listen_decoder_skips_garbage(self):
        text = "12\nnot json at all\n" + listen_body([("a/1", {"x": {"stringValue": "y"}})])
        self.assertEqual(list(har_tools.decode_listen(text)), [("a/1", {"x": "y"})])


class CompareTest(unittest.TestCase):
    def test_metrics_and_similarity(self):
        body = "첫 문단 **강조** 내용이 이어집니다. " * 3 + "\n\n둘째 문단 **둘째 강조** 입니다. 길게 씁니다."
        real = {"a": {"title": "짧은 제목", "description": body}}
        gen = {"a": {"title": "다른 제목입니다", "description": body.replace("강조", "포인트")}}
        report = compare_outputs.compare([real, real], [gen], {"강조": r"강조"})
        self.assertEqual(report["real-1"]["paragraphs"], (2, 2))
        self.assertEqual(report["real-1"]["bold"], (4, 4))
        self.assertEqual(report["real-1"]["title_length"], (5, 5))
        self.assertEqual(report["sim real-1~real-2"], 1.0)
        self.assertLess(report["sim gen-1~real-1"], 1.0)
        self.assertEqual(report["gen-1"]["claims"], [])


class GeminiRunTest(unittest.TestCase):
    def test_fill(self):
        out = gemini_run.fill("{name}님 {chart}", {"name": "도도", "chart": {"일간": "갑"}})
        self.assertEqual(out, '도도님 {"일간": "갑"}')


if __name__ == "__main__":
    unittest.main()
