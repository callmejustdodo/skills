#!/usr/bin/env python3
"""Transcribe one audio file with ElevenLabs Scribe v2 in a single request.

    python3 transcribe.py <audio> <out_dir> --mode diarize|transcribe [--lang kor] [--keyterms '["Name"]']

Writes <out_dir>/elevenlabs.raw.json: text, language, word list (text, start, end, type, speaker_id) and the
elapsed time. Reads ELEVENLABS_API_KEY from the environment. Runs on macOS's stock Python 3.9.
"""
import argparse
import json
import os
import sys
import time

# Scribe v2 accepts ISO 639-1 or 639-3. Normalize to 639-3 for consistency.
LANG_MAP = {"ko": "kor", "en": "eng", "ja": "jpn", "zh": "zho"}
MAX_KEYTERMS = 100
# Hour-long files take 4-5 min server-side; the SDK's default httpx read timeout (~60 s) raises ReadTimeout
# long before the result is ready. 1200 s (20 min) covers anything up to the 10-hr cap with margin.
TIMEOUT_SEC = 1200


def normalize_lang(lang):
    if not lang:
        return None
    return LANG_MAP.get(lang, lang)


def build_kwargs(mode, lang, keyterms):
    if mode not in ("diarize", "transcribe"):
        raise ValueError("mode must be diarize or transcribe, got %r" % mode)
    if len(keyterms) > MAX_KEYTERMS:
        raise ValueError("Scribe v2 takes at most %d keyterms, got %d" % (MAX_KEYTERMS, len(keyterms)))
    kwargs = {
        "model_id": "scribe_v2",
        "diarize": mode == "diarize",
        "timestamps_granularity": "word",
    }
    lang = normalize_lang(lang)
    if lang:
        kwargs["language_code"] = lang
    if keyterms:
        kwargs["keyterms"] = keyterms
    return kwargs


def to_payload(result, elapsed):
    return {
        "text": getattr(result, "text", ""),
        "language_code": getattr(result, "language_code", None),
        "language_probability": getattr(result, "language_probability", None),
        "words": [
            {
                "text": w.text,
                "start": getattr(w, "start", None),
                "end": getattr(w, "end", None),
                "type": getattr(w, "type", None),
                "speaker_id": getattr(w, "speaker_id", None),
            }
            for w in (getattr(result, "words", None) or [])
        ],
        "elapsed_sec": elapsed,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("audio")
    parser.add_argument("out_dir")
    parser.add_argument("--mode", required=True, choices=["diarize", "transcribe"])
    parser.add_argument("--lang", default=None, help="language hint, e.g. kor or ko")
    parser.add_argument("--keyterms", default="[]", help="JSON array of up to 100 names and terms")
    args = parser.parse_args(argv)

    if not os.environ.get("ELEVENLABS_API_KEY"):
        sys.exit("ELEVENLABS_API_KEY is not set.")
    kwargs = build_kwargs(args.mode, args.lang, json.loads(args.keyterms or "[]"))

    # Imported here so the helpers above can be tested without the SDK installed.
    from elevenlabs import ElevenLabs

    # Plain .convert(): the openai-py with_raw_response pattern does not exist on speech_to_text.convert
    # (SDK 2.47.0) and raises AttributeError. For request-level accounting, look the call up by timestamp in the
    # ElevenLabs dashboard.
    client = ElevenLabs(timeout=TIMEOUT_SEC)
    started = time.time()
    with open(args.audio, "rb") as audio:
        result = client.speech_to_text.convert(file=audio, **kwargs)
    payload = to_payload(result, time.time() - started)

    os.makedirs(args.out_dir, exist_ok=True)
    with open(os.path.join(args.out_dir, "elevenlabs.raw.json"), "w") as out:
        json.dump(payload, out, ensure_ascii=False, indent=2)
    print("scribe_v2 done in %.1fs - %d words, lang=%s (%s)" % (
        payload["elapsed_sec"], len(payload["words"]), payload["language_code"], payload["language_probability"]))


if __name__ == "__main__":
    main()
