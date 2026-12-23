# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Korean captions with English underneath. Input is one SRT: first text line Korean, second line English.

  uv run bilingual.py check CUES.srt
  uv run bilingual.py split CUES.srt OUT_DIR
  uv run bilingual.py burn  VIDEO CUES.srt OUT.mp4 [--english-only --top PIXELS] [--font FILE]
"""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HANGUL = re.compile(r"[\uac00-\ud7a3\u3131-\u318e]")
MAX_CPS = 20          # English characters per second a viewer can follow
KO_PX, KO_MIN = 60, 44  # sizes on a frame whose short side is 1080
EN_PX, EN_MIN = 38, 32
EN_ALONE_PX = 48      # English added under Korean that is already in the picture
LINE = 1.15
# 9:16 slot between Instagram's buttons and caption; same place as the reels-safe-zone caption slot,
# extended down to 1168 for a second English line.
REEL = (200, 1017, 880, 1168)


def die(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(3)  # 1 means "check found a problem"


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        die(f"{cmd[0]} failed: {r.stderr.strip()[-600:]}")
    return r.stdout


def parse(path):
    """Return [(start, end, korean, english)]; english is '' when the second line is missing."""
    if not Path(path).is_file():
        die(f"no such file: {path}")
    ts = r"(\d+):(\d\d):(\d\d)[,.](\d{3})"
    cues = []
    text = Path(path).read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip()
    for block in re.split(r"\n\s*\n", text):
        lines = block.split("\n")
        at = next((i for i, l in enumerate(lines) if "-->" in l), None)
        m = at is not None and re.match(rf"\s*{ts}\s*-->\s*{ts}", lines[at])
        if not m:
            die(f"not an SRT cue: {block[:60]!r}")
        n = list(map(int, m.groups()))
        s, e = (n[k] * 3600 + n[k + 1] * 60 + n[k + 2] + n[k + 3] / 1000 for k in (0, 4))
        body = [" ".join(re.sub(r"<[^>]+>", "", l).split()) for l in lines[at + 1:]]
        body = [l for l in body if l]
        if not body or len(body) > 2:
            die(f"cue at {s:.2f}s needs one Korean line and one English line, found {len(body)}")
        cues.append((s, e, body[0], body[1] if len(body) == 2 else ""))
    return cues


def problems(cues):
    out = []
    for i, (s, e, ko, en) in enumerate(cues):
        def add(level, msg):
            out.append((level, f"{s:.2f}s {ko!r}: {msg}"))
        if e <= s:
            add("FAIL", "ends before it starts")
            continue
        if i and s < cues[i - 1][1] - 0.001:
            add("FAIL", "overlaps the cue before it")
        if not en:
            add("FAIL", "no English line")
            continue
        if HANGUL.search(en) and not HANGUL.search(ko):
            add("FAIL", "the languages are swapped")
        elif HANGUL.search(en):
            add("WARN", f"Korean left in the English line: {en!r}")
        # Judged with the cues touching it: a short piece of a sentence reads on into the next one.
        near = [c for c in cues[max(0, i - 1):i + 2] if c[0] <= e + 0.1 and c[1] >= s - 0.1 and c[1] > c[0]]
        cps = min(len(en) / (e - s), sum(len(c[3]) for c in near) / sum(c[1] - c[0] for c in near))
        if cps > MAX_CPS:
            add("WARN", f"English runs at {cps:.0f} characters a second, aim for {MAX_CPS} or less: {en!r}")
    return out


def check(a):
    cues = parse(a.srt)
    found = problems(cues)
    for level, msg in found:
        print(level, msg)
    fails = sum(l == "FAIL" for l, _ in found)
    print(f"{len(cues)} cues, {fails} failures, {len(found) - fails} warnings")
    return 1 if fails else 0


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def usable(path):
    cues = parse(path)
    fails = [m for l, m in problems(cues) if l == "FAIL"]
    if fails:
        die("fix these first:\n  " + "\n  ".join(fails))
    return cues


def split(a):
    cues, out = usable(a.srt), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, k in (("ko", 2), ("en", 3)):
        (out / f"{name}.srt").write_text("\n".join(
            f"{i}\n{stamp(c[0])} --> {stamp(c[1])}\n{c[k]}\n" for i, c in enumerate(cues, 1)), encoding="utf-8")
    print(f"wrote ko.srt and en.srt to {out}")
    return 0


def font_files(given):
    if given:
        if not Path(given).is_file():
            die(f"no such font: {given}")
        return given, given
    home = Path.home() / "Library/Fonts"
    for bold, medium in ((home / "Pretendard-Bold.otf", home / "Pretendard-SemiBold.otf"),
                         ("/Library/Fonts/Pretendard-Bold.otf", "/Library/Fonts/Pretendard-SemiBold.otf"),
                         ("/System/Library/Fonts/AppleSDGothicNeo.ttc",) * 2,
                         ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",) * 2,
                         ("C:/Windows/Fonts/malgunbd.ttf",) * 2):
        if Path(bold).is_file() and Path(medium).is_file():
            return str(bold), str(medium)
    die("no Korean font found; pass --font")


def load(path, px):
    if path.endswith("AppleSDGothicNeo.ttc"):
        for i in range(20):
            try:
                f = ImageFont.truetype(path, px, index=i)
            except OSError:
                break
            if f.getname()[1] == "Bold":
                return f
    return ImageFont.truetype(path, px)


def wrap(text, font, width, rows):
    """Fewest lines that fit, broken at a space and as even as possible; None if it does not fit."""
    if font.getlength(text) <= width:
        return [text]
    w = text.split()
    two = [[" ".join(w[:i]), " ".join(w[i:])] for i in range(1, len(w))] if rows > 1 else []
    two = [o for o in two if max(map(font.getlength, o)) <= width]
    return min(two, key=lambda o: max(map(font.getlength, o))) if two else None


def choose(texts, path, px, least, width, rows, what):
    """One size for the whole video, so captions do not change size from cue to cue."""
    for s in range(px, least - 1, -1):
        f = load(path, s)
        lines = [wrap(t, f, width - 2 * edge(s), rows) for t in texts]
        if all(lines):
            return f, s, lines
    bad = [t for t, l in zip(texts, lines) if not l]
    die(f"{what} too long even at the smallest size; shorten or split: " + " | ".join(map(repr, bad)))


def edge(px):
    return max(2, round(px / 14))


def slot(w, h, english_only, top):
    u = min(w, h) / 1080
    if abs(w / h - 9 / 16) <= 0.01:
        x0, y0, x1, y1 = (v * w / 1080 for v in REEL)
    else:
        x0, x1, y1 = w * 0.1, w * 0.9, h * 0.94
        y0 = y1 - (REEL[3] - REEL[1]) * u
    if english_only:
        y0, y1 = top, top + 2 * EN_ALONE_PX * LINE * u + 8 * u
    if y0 < 0 or y1 > h:
        die(f"captions would leave the frame (y {y0:.0f}-{y1:.0f} of {h})")
    return round(x0), round(y0), round(x1), round(y1), u


def burn(a):
    if a.english_only != (a.top is not None):
        die("--english-only and --top go together: give the y where the English should start")
    cues = usable(a.srt)
    if not Path(a.video).is_file():
        die(f"no such file: {a.video}")
    if Path(a.out).resolve() == Path(a.video).resolve():
        die("output would overwrite the input")
    info = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", a.video]))
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None) or die("no video stream")
    if v.get("color_transfer") in ("arib-std-b67", "smpte2084"):
        die("HDR video: export it as SDR first, or colours will shift")
    dur = float(info["format"]["duration"])
    if cues[-1][0] >= dur:
        die(f"a cue starts at {cues[-1][0]:.2f}s but the video ends at {dur:.2f}s")
    bold, medium = font_files(a.font)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        run(["ffmpeg", "-v", "error", "-i", a.video, "-frames:v", 1, td / "first.png"])
        w, h = Image.open(td / "first.png").size
        x0, y0, x1, y1, u = slot(w, h, a.english_only, a.top)
        bw, bh = x1 - x0, y1 - y0
        ko_px = 0
        if not a.english_only:
            kf, ko_px, kl = choose([c[2] for c in cues], bold, round(KO_PX * u), round(KO_MIN * u), bw, 1, "Korean")
        room = (bh - ko_px * LINE) / 2 / LINE
        ef, en_px, el = choose([c[3] for c in cues], medium, round(min((EN_ALONE_PX if a.english_only else EN_PX) * u, room)), round(EN_MIN * u), bw, 2, "English")

        def draw(d, y, text, font, px):
            d.text((bw / 2, y + px * LINE / 2), text, font=font, anchor="mm", fill="white",
                   stroke_width=edge(px), stroke_fill=(0, 0, 0, 230))

        Image.new("RGBA", (bw, bh), (0, 0, 0, 0)).save(td / "blank.png")
        items, t = [], 0.0
        for i, (s, e, _, _) in enumerate(cues):
            im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            # Anchored at the top, so the Korean line stays put whether the English takes one line or two.
            y = 0
            if ko_px:
                draw(d, y, kl[i][0], kf, ko_px)
                y += ko_px * LINE
            for line in el[i]:
                draw(d, y, line, ef, en_px)
                y += en_px * LINE
            im.save(td / f"c{i}.png")
            if s > t:
                items.append(("blank.png", s - t))
            items.append((f"c{i}.png", e - s))
            t = e
        items.append(("blank.png", 1))
        (td / "list.txt").write_text("ffconcat version 1.0\n" + "".join(
            f"file {n}\nduration {d:.3f}\n" for n, d in items) + "file blank.png\n")
        run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-f", "concat", "-i", td / "list.txt", "-filter_complex",
             f"[1:v]format=rgba[c];[0:v][c]overlay={x0}:{y0}:eof_action=pass,format=yuv420p[v]",
             "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-crf", 18, "-preset", "medium",
             "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", "-movflags", "+faststart", a.out])
        # One frame per cue (at most 20), so placement can be judged at a glance.
        pick = cues if len(cues) <= 20 else [cues[round(k * (len(cues) - 1) / 19)] for k in range(20)]
        tw = 270 if h >= w else 480
        th = round(h * tw / w)
        cols = min(5 if h >= w else 3, len(pick))
        sheet = Image.new("RGB", (cols * (tw + 6), -(-len(pick) // cols) * (th + 6)), "white")
        for k, c in enumerate(pick):
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(c[0] + min(c[1], dur)) / 2:.3f}", "-i", a.out,
                 "-frames:v", 1, "-vf", f"scale={tw}:{th}", td / "s.png"])
            sheet.paste(Image.open(td / "s.png").convert("RGB"), (k % cols * (tw + 6), k // cols * (th + 6)))
        preview = Path(a.out).with_suffix(".sheet.jpg")
        sheet.save(preview, quality=88)
    sizes = f"English {en_px}px" if a.english_only else f"Korean {ko_px}px, English {en_px}px"
    print(f"wrote {a.out}: {len(cues)} cues, {sizes}, y {y0}-{y1}\nsheet: {preview}")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("check"); q.add_argument("srt")
    q = s.add_parser("split"); q.add_argument("srt"); q.add_argument("out")
    q = s.add_parser("burn")
    for n in ("video", "srt", "out"):
        q.add_argument(n)
    q.add_argument("--english-only", action="store_true", help="the Korean is already burned into the picture")
    q.add_argument("--top", type=int, help="y in video pixels where the English starts")
    q.add_argument("--font", help="font file used for both languages")
    a = p.parse_args()
    return {"check": check, "split": split, "burn": burn}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
