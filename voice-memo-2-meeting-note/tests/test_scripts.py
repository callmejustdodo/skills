"""Run with: python3 -m unittest discover -s voice-memo-2-meeting-note/tests"""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import merge_transcript  # noqa: E402
import transcribe  # noqa: E402


def word(text, start, end, speaker, kind="word"):
    return {"text": text, "start": start, "end": end, "type": kind, "speaker_id": speaker}


class TranscribeTest(unittest.TestCase):
    def test_language_is_normalized_to_639_3(self):
        self.assertEqual(transcribe.normalize_lang("ko"), "kor")
        self.assertEqual(transcribe.normalize_lang("kor"), "kor")
        self.assertIsNone(transcribe.normalize_lang(""))

    def test_kwargs_follow_mode_language_and_keyterms(self):
        kwargs = transcribe.build_kwargs("diarize", "ko", ["Acme"])
        self.assertEqual(kwargs, {"model_id": "scribe_v2", "diarize": True, "timestamps_granularity": "word",
                                  "language_code": "kor", "keyterms": ["Acme"]})
        plain = transcribe.build_kwargs("transcribe", None, [])
        self.assertFalse(plain["diarize"])
        self.assertNotIn("language_code", plain)
        self.assertNotIn("keyterms", plain)

    def test_bad_mode_and_too_many_keyterms_are_refused(self):
        with self.assertRaises(ValueError):
            transcribe.build_kwargs("meeting", "kor", [])
        with self.assertRaises(ValueError):
            transcribe.build_kwargs("diarize", "kor", ["t%d" % i for i in range(101)])

    def test_missing_api_key_stops_before_the_sdk_is_needed(self):
        saved = os.environ.pop("ELEVENLABS_API_KEY", None)
        try:
            with self.assertRaises(SystemExit):
                transcribe.main(["a.m4a", "out", "--mode", "diarize"])
        finally:
            if saved is not None:
                os.environ["ELEVENLABS_API_KEY"] = saved


class MergeTest(unittest.TestCase):
    def test_turns_split_on_speaker_change_and_skip_audio_events(self):
        words = [
            word("안녕", 0.0, 0.5, "speaker_0"), word(" ", 0.5, 0.6, "speaker_0", "spacing"),
            word("하세요", 0.6, 1.0, "speaker_0"),
            word("[웃음]", 1.0, 1.5, None, "audio_event"),
            word("네", 61.0, 61.4, "speaker_1"),
        ]
        segments = merge_transcript.segments_by_speaker(words)
        self.assertEqual([(s["speaker"], s["text"]) for s in segments],
                         [("speaker_0", "안녕 하세요"), ("speaker_1", "네")])
        self.assertEqual(segments[1]["start"], 61.0)
        self.assertEqual(segments[0]["end"], 1.0)

    def test_paragraphs_respect_the_length_limit_at_sentence_ends(self):
        text = "첫 문장입니다. 두 번째 문장입니다. 세 번째!"
        self.assertEqual(merge_transcript.paragraphs_from_text(text, limit=20),
                         ["첫 문장입니다. 두 번째 문장입니다.", "세 번째!"])
        self.assertEqual(merge_transcript.paragraphs_from_text(""), [])

    def test_main_writes_json_and_flat_text(self):
        with tempfile.TemporaryDirectory() as out:
            raw = {"text": "", "words": [word("hi", 75.2, 75.5, "speaker_0")]}
            with open(os.path.join(out, "elevenlabs.raw.json"), "w") as f:
                json.dump(raw, f)
            merge_transcript.main([out, "--mode", "diarize"])
            with open(os.path.join(out, "merged.transcript.json")) as f:
                self.assertEqual(json.load(f)["segments"][0]["text"], "hi")
            with open(os.path.join(out, "merged.transcript.txt")) as f:
                self.assertEqual(f.read(), "[01:15] speaker_0: hi\n")

    def test_transcribe_mode_keeps_one_chunk(self):
        merged = merge_transcript.merge({"text": "A. B."}, "transcribe")
        self.assertEqual(merged, {"chunks": [{"chunk": 0, "start": 0.0, "paragraphs": ["A. B."]}]})
        self.assertEqual(merge_transcript.flatten(merged), "A. B.")


if __name__ == "__main__":
    unittest.main()
