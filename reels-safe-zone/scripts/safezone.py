# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Reels safe zone: guide PNGs, placement check, captions burned into the caption slot.

  uv run safezone.py zones   [--size 1080x1920]
  uv run safezone.py guide   OUT_DIR [--size 1080x1920]
  uv run safezone.py check   VIDEO_OR_IMAGE OUT_DIR [--every 0.5]
  uv run safezone.py caption VIDEO SRT OUT.mp4 [--font FILE] [--font-size 64]
"""
import argparse, json, re, shutil, statistics, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
# Rectangles are x0, y0, x1, y1 on a 1080x1920 frame.
DANGER = {
    "top": (0, 0, 1080, 138),
    "top-left": (0, 0, 185, 260),
    "top-right": (898, 0, 1080, 260),
    "left edge": (0, 0, 36, 1920),
    "right edge": (1040, 0, 1080, 1920),
    "right buttons": (880, 790, 1080, 1920),
    "bottom caption": (0, 1500, 1080, 1920),
}
# An expanded Instagram caption can reach this high, so text here is a warning, not a failure.
CAUTION = {"bottom 35%": (0, 1248, 1080, 1500)}
SLOTS = {
    "title": (249, 270, 832, 425),
    "caption": (200, 1017, 880, 1132),
    "material": (249, 1174, 832, 1450),
}
EYE_OK, EYE_AIM = (590, 760), 640
TOL = 6  # OCR boxes are a few pixels loose


def die(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(3)  # 1 means "check found covered text"


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        die(f"{cmd[0]} failed: {r.stderr.strip()[-600:]}")
    return r.stdout


def size_arg(s):
    m = re.fullmatch(r"(\d+)x(\d+)", s)
    if not m:
        raise argparse.ArgumentTypeError("use WIDTHxHEIGHT, for example 1080x1920")
    w, h = map(int, m.groups())
    need_916(w, h)
    return w, h


def need_916(w, h):
    if abs(w / h - 9 / 16) > 0.01:
        die(f"{w}x{h} is not 9:16; these zones only describe a full-screen reel")


def scale(box, w, h):
    return tuple(round(v * (w / W if i % 2 == 0 else h / H)) for i, v in enumerate(box))


def guide(kind, w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind in ("danger", "both"):
        for b in DANGER.values():
            x0, y0, x1, y1 = scale(b, w, h)
            d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=(200, 0, 0, 120))
    if kind in ("safe", "both"):
        t = max(2, round(w / 270))
        for name, c in (("title", (0, 220, 60)), ("caption", (255, 200, 0)), ("material", (0, 220, 60))):
            d.rectangle(scale(SLOTS[name], w, h), fill=c + (60,), outline=c + (255,), width=t)
        y0, y1 = (round(v * h / H) for v in EYE_OK)
        d.rectangle((round(w * .23), y0, round(w * .77), y1), outline=(0, 200, 255, 160), width=t)
        y = round(EYE_AIM * h / H)
        d.line((round(w * .23), y, round(w * .77), y), fill=(0, 200, 255, 255), width=t * 2)
    return im


def probe(path):
    s = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]))
    v = next((x for x in s["streams"] if x["codec_type"] == "video"), None)
    if not v:
        die(f"{path} has no video stream")
    return v, float(s["format"].get("duration") or 0)


def overlap(a, b):
    x, y = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    return x > TOL and y > TOL


def vision(files):
    if sys.platform != "darwin" or not shutil.which("swift"):
        return None
    r = subprocess.run(["swift", str(Path(__file__).with_name("vision.swift")), *map(str, files)],
                       capture_output=True, text=True)
    if r.returncode:
        print(f"note: automatic detection failed: {r.stderr.strip()[-300:]}", file=sys.stderr)
        return None
    return json.loads(r.stdout)


def check(a):
    src, out = Path(a.input), Path(a.out)
    if not src.is_file():
        die(f"no such file: {src}")
    if a.every <= 0:
        die("--every must be above 0")
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        still = src.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".heic")
        vf = "scale=1080:-2" if still else f"fps=1/{a.every}:round=up,scale=1080:-2"
        run(["ffmpeg", "-v", "error", "-i", src, "-vf", vf, *(["-frames:v", 1] if still else []), f"{td}/%05d.png"])
        files = sorted(Path(td).glob("*.png"))
        if not files:
            die("no frames could be read")
        w, h = Image.open(files[0]).size
        need_916(w, h)
        found = vision(files)
        step = 0 if still else a.every

        issues, eyes = {}, []
        for i, r in enumerate(found or []):
            for t in r["texts"]:
                if t["conf"] < 0.3:
                    continue
                box = tuple(round(v * (W, H)[k % 2]) for k, v in enumerate(t["box"]))
                hits = [n for n, b in DANGER.items() if overlap(box, b)]
                level = "FAIL" if hits else "WARN"
                hits = hits or [n for n, b in CAUTION.items() if overlap(box, b)]
                if hits:
                    key = (level, t["text"], tuple(hits))
                    e = issues.setdefault(key, {"level": level, "text": t["text"], "zones": hits,
                                                "box": box, "from": i * step, "to": i * step})
                    e["to"] = i * step
            if r["faces"]:
                f = max(r["faces"], key=lambda f: f["box"][3] - f["box"][1])
                if "eye_y" in f:
                    eyes.append((i * step, round(f["eye_y"] * H)))

        pick = files if len(files) <= 20 else [files[round(k * (len(files) - 1) / 19)] for k in range(20)]
        g = guide("both", 270, 480)
        cols = min(5, len(pick))
        sheet = Image.new("RGB", (cols * 276, -(-len(pick) // cols) * 500), "white")
        d = ImageDraw.Draw(sheet)
        for k, f in enumerate(pick):
            im = Image.open(f).convert("RGBA").resize((270, 480))
            im.alpha_composite(g)
            x, y = k % cols * 276, k // cols * 500
            sheet.paste(im.convert("RGB"), (x, y + 18))
            d.text((x + 4, y + 3), f"{(int(f.stem) - 1) * step:.1f}s", fill="black")
        sheet.save(out / "sheet.jpg", quality=88)

    bad = [e for e in eyes if not EYE_OK[0] <= e[1] <= EYE_OK[1]]
    report = {"frames": len(files), "detection": found is not None,
              "issues": sorted(issues.values(), key=lambda e: (e["level"], e["from"])),
              "eyes": {"median_y": round(statistics.median(y for _, y in eyes)), "ok_range": EYE_OK,
                       "aim": EYE_AIM, "outside": bad} if eyes else None}
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    if found is None:
        print("NOT CHECKED: no automatic detection here; judge placement from sheet.jpg")
    else:
        for e in report["issues"]:
            print(f"{e['level']} {e['from']:.1f}-{e['to']:.1f}s {e['text']!r} in {', '.join(e['zones'])}, box {e['box']}")
        if not report["issues"]:
            print("OK: no detected text in a covered zone")
        if eyes:
            print(f"eyes: median y={report['eyes']['median_y']}, ok {EYE_OK[0]}-{EYE_OK[1]}, "
                  f"outside in {len(bad)}/{len(eyes)} frames" + (f", {bad[0][0]:.1f}-{bad[-1][0]:.1f}s" if bad else ""))
        else:
            print("eyes: no face found")
    print(f"sheet: {out / 'sheet.jpg'}")
    if found is None:
        return 2
    return 1 if any(e["level"] == "FAIL" for e in report["issues"]) else 0


def parse_srt(path):
    ts = r"(\d+):(\d\d):(\d\d)[,.](\d{3})"
    cues = []
    for block in re.split(r"\n\s*\n", Path(path).read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip()):
        lines = block.split("\n")
        for i, l in enumerate(lines):
            m = re.match(rf"\s*{ts}\s*-->\s*{ts}", l)
            if m:
                n = list(map(int, m.groups()))
                s, e = (n[k] * 3600 + n[k + 1] * 60 + n[k + 2] + n[k + 3] / 1000 for k in (0, 4))
                text = re.sub(r"<[^>]+>", "", " ".join(lines[i + 1:])).strip()
                if text and e > s:
                    cues.append((s, e, " ".join(text.split())))
                break
    if not cues:
        die(f"no cues found in {path}")
    cues.sort()
    for p, q in zip(cues, cues[1:]):
        if q[0] < p[1] - 0.001:
            die(f"cues overlap at {q[0]:.2f}s: {p[2]!r} and {q[2]!r}")
    return cues


def find_font(given):
    for f in ([given] if given else [
            str(Path.home() / "Library/Fonts/Pretendard-Bold.otf"), "/Library/Fonts/Pretendard-Bold.otf",
            "/System/Library/Fonts/AppleSDGothicNeo.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "C:/Windows/Fonts/malgunbd.ttf"]):
        if Path(f).is_file():
            return f
    die("font not found; pass --font with a Korean font file")


def load_font(path, px):
    if path.endswith("AppleSDGothicNeo.ttc"):
        for i in range(20):
            try:
                f = ImageFont.truetype(path, px, index=i)
            except OSError:
                break
            if f.getname()[1] == "Bold":
                return f
    return ImageFont.truetype(path, px)


def fit(text, font_path, px, bw, bh):
    """Largest size up to px at which text fits the slot in one or two lines, breaking only at spaces."""
    words = text.split()
    options = [[text]] + [[" ".join(words[:i]), " ".join(words[i:])] for i in range(1, len(words))]
    for s in range(px, 39, -2):
        f = load_font(font_path, s)
        pad = 2 * max(2, s // 16)
        ok = [o for o in options if len(o) * s * 1.15 + pad <= bh and max(map(f.getlength, o)) + pad <= bw]
        if ok:
            best = min(ok, key=lambda o: (len(o), max(map(f.getlength, o))))
            return f, s, best
    die(f"caption too long for the slot, split it into shorter cues: {text!r}")


def caption(a):
    cues = parse_srt(a.srt)
    font = find_font(a.font)
    v, dur = probe(a.video)
    if v.get("color_transfer") in ("arib-std-b67", "smpte2084"):
        die("HDR video: export it as SDR first, or colours will shift")
    if Path(a.out).resolve() == Path(a.video).resolve():
        die("output would overwrite the input")
    if cues[0][0] >= dur:
        die("every cue starts after the video ends")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        run(["ffmpeg", "-v", "error", "-i", a.video, "-frames:v", 1, td / "first.png"])
        w, h = Image.open(td / "first.png").size
        need_916(w, h)
        x0, y0, x1, y1 = SLOTS["caption"]
        bw, bh = x1 - x0, y1 - y0
        Image.new("RGBA", (bw, bh), (0, 0, 0, 0)).save(td / "blank.png")
        items, t = [], 0.0
        for i, (s, e, text) in enumerate(cues):
            f, px, lines = fit(text, font, a.font_size, bw, bh)
            im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            lh = px * 1.15
            for k, line in enumerate(lines):
                y = bh / 2 + (k - (len(lines) - 1) / 2) * lh
                d.text((bw / 2, y), line, font=f, anchor="mm", fill="white",
                       stroke_width=max(2, px // 16), stroke_fill=(0, 0, 0, 230))
            im.save(td / f"c{i}.png")
            if s > t:
                items.append(("blank.png", s - t))
            items.append((f"c{i}.png", e - s))
            t = e
        items.append(("blank.png", 1))
        (td / "list.txt").write_text("ffconcat version 1.0\n" + "".join(
            f"file {n}\nduration {d:.3f}\n" for n, d in items) + "file blank.png\n")
        sx0, sy0, sx1, sy1 = scale(SLOTS["caption"], w, h)
        run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-f", "concat", "-i", td / "list.txt",
             "-filter_complex", f"[1:v]format=rgba,scale={sx1 - sx0}:{sy1 - sy0}[c];"
                                f"[0:v][c]overlay={sx0}:{sy0}:eof_action=pass,format=yuv420p[v]",
             "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-crf", 18, "-preset", "medium",
             "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", "-movflags", "+faststart", a.out])
    print(f"wrote {a.out} with {len(cues)} captions")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    for n in ("zones", "guide"):
        q = s.add_parser(n)
        if n == "guide":
            q.add_argument("out")
        q.add_argument("--size", type=size_arg, default=(W, H))
    q = s.add_parser("check")
    q.add_argument("input"); q.add_argument("out"); q.add_argument("--every", type=float, default=0.5)
    q = s.add_parser("caption")
    q.add_argument("video"); q.add_argument("srt"); q.add_argument("out")
    q.add_argument("--font"); q.add_argument("--font-size", type=int, default=64)
    a = p.parse_args()
    if a.cmd == "check":
        return check(a)
    if a.cmd == "caption":
        return caption(a)
    w, h = a.size
    if a.cmd == "guide":
        Path(a.out).mkdir(parents=True, exist_ok=True)
        for k in ("safe", "danger", "both"):
            guide(k, w, h).save(Path(a.out) / f"{k}.png")
        print(f"wrote safe.png, danger.png, both.png to {a.out}")
        return 0
    print(json.dumps({"size": [w, h], **{n: {k: scale(b, w, h) for k, b in z.items()} for n, z in
                      (("slots", SLOTS), ("danger", DANGER), ("caution", CAUTION))},
                      "eye_y": {"ok": [round(v * h / H) for v in EYE_OK], "aim": round(EYE_AIM * h / H)}}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
