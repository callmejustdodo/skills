#!/usr/bin/env python3
"""Turn elevenlabs.raw.json into the renderable transcript.

    python3 merge_transcript.py <out_dir> --mode diarize|transcribe

Reads <out_dir>/elevenlabs.raw.json and writes:
- merged.transcript.json: speaker turns ({"segments": [...]}) in diarize mode, or paragraphs
  ({"chunks": [{"chunk": 0, "start": 0.0, "paragraphs": [...]}]}) in transcribe mode
- merged.transcript.txt: the same, flattened for reading ("[MM:SS] speaker_0: text" per turn, or one
  paragraph per line)

The raw file covers the whole recording with absolute timestamps, so no chunk-offset math is needed, and
speaker IDs (speaker_0, speaker_1, ...) are stable across the file. Runs on macOS's stock Python 3.9.
"""
import argparse
import json
import os
import re

PARAGRAPH_CHARS = 1500


def segments_by_speaker(words):
    """Group words into speaker turns. Audio events (laughter, applause) are left out of the turns."""
    segments, buf, speaker, start = [], [], None, None

    def flush():
        text = "".join(w["text"] for w in buf).strip()
        return {"start": start, "end": buf[-1].get("end") or 0, "speaker": speaker or "?", "text": text}

    for w in words:
        if w.get("type") not in ("word", "spacing"):
            continue
        spk = w.get("speaker_id") or "?"
        if speaker is None:
            speaker, start = spk, w.get("start") or 0
        if spk != speaker and buf:
            segments.append(flush())
            buf, speaker, start = [], spk, w.get("start") or 0
        buf.append(w)
    if buf:
        segments.append(flush())
    return segments


def paragraphs_from_text(text, limit=PARAGRAPH_CHARS):
    """Split running text at sentence ends into paragraphs of at most `limit` characters where possible."""
    sentences = re.split(r"(?<=[.!?。!?])\s+", (text or "").strip())
    paragraphs, buf = [], ""
    for s in sentences:
        if not s:
            continue
        if len(buf) + len(s) + 1 > limit:
            if buf:
                paragraphs.append(buf.strip())
            buf = s
        else:
            buf = (buf + " " + s) if buf else s
    if buf:
        paragraphs.append(buf.strip())
    return paragraphs


def clock(seconds):
    seconds = int(seconds or 0)
    return "%02d:%02d" % (seconds // 60, seconds % 60)


def merge(raw, mode):
    if mode == "diarize":
        return {"segments": segments_by_speaker(raw.get("words") or [])}
    if mode == "transcribe":
        # One "chunk" spanning the whole file, kept for rendering parity with older runs.
        return {"chunks": [{"chunk": 0, "start": 0.0, "paragraphs": paragraphs_from_text(raw.get("text"))}]}
    raise ValueError("mode must be diarize or transcribe, got %r" % mode)


def flatten(merged):
    if "segments" in merged:
        return "\n".join("[%s] %s: %s" % (clock(s["start"]), s["speaker"], s["text"]) for s in merged["segments"])
    return "\n\n".join(p for chunk in merged["chunks"] for p in chunk["paragraphs"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("out_dir")
    parser.add_argument("--mode", required=True, choices=["diarize", "transcribe"])
    args = parser.parse_args(argv)

    with open(os.path.join(args.out_dir, "elevenlabs.raw.json")) as f:
        merged = merge(json.load(f), args.mode)
    with open(os.path.join(args.out_dir, "merged.transcript.json"), "w") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.out_dir, "merged.transcript.txt"), "w") as f:
        f.write(flatten(merged) + "\n")
    count = len(merged["segments"]) if "segments" in merged else len(merged["chunks"][0]["paragraphs"])
    print("merged %d %s" % (count, "turns" if args.mode == "diarize" else "paragraphs"))


if __name__ == "__main__":
    main()
