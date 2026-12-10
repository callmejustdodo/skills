"""위닝 광고를 고르고, 영상 원본을 받고, 분석용 프레임·오디오를 뽑는다. 사용자가 원할 때만 쓴다.

    python3 ad_video.py pick <RUN>/ads.csv --out <RUN> [--top 5]
    python3 ad_video.py download <RUN>/winners.tsv --dest "<사용자가 고른 폴더>"
    python3 ad_video.py frames "<폴더 또는 영상 파일>" --out <RUN>/video-analysis

pick: ad_search.py report가 쓴 ads.csv에서 위닝 광고를 고른다. 오래 돈 순(90일+ → 30–90일 → 30일 미만),
같은 구간에서는 노출 순위가 높은 순, 그다음 운영일이 긴 순이다. → <RUN>/winners.tsv, 화면에 표

download: winners.tsv의 각 광고를 yt-dlp로 받는다 (YouTube·TikTok은 잘 되고, Meta 광고 라이브러리는 yt-dlp가
못 읽을 때가 있다). media_url 열에 영상 파일 주소를 적어 두면 그 주소를 먼저 쓴다. 파일 이름은
<라이브러리>-<광고ID>.<확장자>. 결과와 실패 목록은 <dest>/download.tsv. 실패한 광고는 브라우저로 받는다
(SKILL.md Step 5).

frames: 영상마다 <out>/<파일이름>/ 아래에
    hook-0.0s.jpg … hook-3.0s.jpg   첫 3초 (0, 0.5, 1, 1.5, 2, 3초)
    scene-<초>s.jpg                 장면이 바뀌는 지점 (최대 24장)
    sheet.jpg                       전체 흐름 한 장 (균등 간격 12컷)
    audio.wav                       16kHz 모노 (받아쓰기용)
    meta.json                       길이, 해상도, 장면 전환 시각
iCloud 폴더의 파일은 내용이 비어 있을 수 있어 임시 폴더로 복사한 뒤 읽는다. ffmpeg, ffprobe가 필요하다.
"""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

BUCKET_ORDER = {"90일+": 0, "30–90일": 1, "30일 미만": 2}
VIDEO_EXT = (".mp4", ".mov", ".webm", ".mkv", ".m4v")
HOOK_TIMES = (0.0, 0.5, 1.0, 1.5, 2.0, 3.0)
WINNER_FIELDS = ["library", "ad_id", "url", "media_url", "account", "start", "days", "bucket", "rank", "angle", "copy"]


def winner_key(ad):
    rank = int(ad["rank"]) if str(ad.get("rank", "")).isdigit() else 9999
    days = int(ad["days"]) if str(ad.get("days", "")).lstrip("-").isdigit() else -1
    return (BUCKET_ORDER.get(ad.get("bucket", ""), 3), rank, -days)


def pick(ads, top=5):
    return sorted(ads, key=winner_key)[:top]


def safe_name(library, ad_id):
    return re.sub(r"[^\w.-]+", "_", f"{library}-{ad_id}".strip()).strip("_")[:80] or "ad"


def cmd_pick(args):
    with open(args.ads_csv, encoding="utf-8-sig") as f:
        ads = list(csv.DictReader(f))
    winners = pick(ads, args.top)
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "winners.tsv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=WINNER_FIELDS, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        for ad in winners:
            w.writerow({**ad, "media_url": ad.get("media_url", "")})
    print("| # | 라이브러리 | 계정 | 운영일 | 구간 | 순위 | 앵글 | 링크 |\n|---|---|---|---|---|---|---|---|")
    for i, ad in enumerate(winners, 1):
        print(f"| {i} | {ad['library']} | {ad['account']} | {ad['days']} | {ad['bucket']} | {ad['rank']} | "
              f"{ad['angle']} | {ad['url'] or ad['ad_id']} |")
    if winners and all(ad["bucket"] == "30일 미만" for ad in winners):
        print("\n주의: 30일 넘게 돈 광고가 없다. 노출 순위로만 고른 것이라 '위닝'은 추정이다.")
    print(f"\n→ {path}")
    return 0


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def cmd_download(args):
    with open(args.winners, encoding="utf-8") as f:
        winners = list(csv.DictReader(f, delimiter="\t"))
    os.makedirs(args.dest, exist_ok=True)
    results = []
    for ad in winners:
        name = safe_name(ad["library"], ad["ad_id"])
        sources = [u for u in (ad.get("media_url"), ad.get("url")) if u and u.startswith("http")]
        status, file = "실패", ""
        for src in sources:
            r = run(["yt-dlp", "--no-playlist", "--quiet", "--no-warnings", "-o",
                     os.path.join(args.dest, name + ".%(ext)s"), "--print", "after_move:filepath", src])
            if r.returncode == 0 and r.stdout.strip():
                status, file = "받음", r.stdout.strip().splitlines()[-1]
                break
        results.append((ad["library"], ad["ad_id"], status, file, ad.get("url", "")))
        print(f"{'✓' if status == '받음' else '✗'} {name} {file or '(브라우저로 받기)'}")
    with open(os.path.join(args.dest, "download.tsv"), "w", encoding="utf-8") as f:
        f.write("library\tad_id\tstatus\tfile\turl\n")
        f.writelines("\t".join(r) + "\n" for r in results)
    failed = sum(1 for r in results if r[2] != "받음")
    print(f"받음 {len(results) - failed}개, 실패 {failed}개 → {os.path.join(args.dest, 'download.tsv')}")
    return 0


def probe(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height:format=duration", "-of", "json", path])
    data = json.loads(r.stdout or "{}")
    stream = (data.get("streams") or [{}])[0]
    return {"duration": float(data.get("format", {}).get("duration", 0) or 0),
            "width": stream.get("width"), "height": stream.get("height")}


def parse_scene_times(showinfo_log):
    return [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", showinfo_log)]


def video_files(target):
    if os.path.isfile(target):
        return [target]
    return sorted(os.path.join(target, n) for n in os.listdir(target) if n.lower().endswith(VIDEO_EXT))


def analyze_one(src, out_root, threshold=0.3, max_scenes=24):
    name = os.path.splitext(os.path.basename(src))[0]
    out = os.path.join(out_root, name)
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        local = os.path.join(tmp, os.path.basename(src))
        shutil.copyfile(src, local)  # iCloud 파일을 실제로 내려받게 한다
        meta = probe(local)
        dur = meta["duration"]
        for t in HOOK_TIMES:
            if t < dur or t == 0:
                run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", local, "-frames:v", "1", "-q:v", "3",
                     os.path.join(out, f"hook-{t:.1f}s.jpg")])
        r = run(["ffmpeg", "-v", "info", "-i", local, "-vf", f"select='gt(scene,{threshold})',showinfo",
                 "-fps_mode", "vfr", "-frames:v", str(max_scenes), "-q:v", "4", os.path.join(tmp, "scene-%03d.jpg")])
        times = parse_scene_times(r.stderr)
        for i, t in enumerate(times, 1):
            frame = os.path.join(tmp, f"scene-{i:03d}.jpg")
            if os.path.exists(frame):
                shutil.move(frame, os.path.join(out, f"scene-{t:06.2f}s.jpg"))
        if dur > 0:
            fps = 12 / dur
            run(["ffmpeg", "-y", "-v", "error", "-i", local, "-vf",
                 f"fps={fps:.4f},scale=320:-2,tile=4x3", "-frames:v", "1", os.path.join(out, "sheet.jpg")])
        run(["ffmpeg", "-y", "-v", "error", "-i", local, "-vn", "-ac", "1", "-ar", "16000",
             os.path.join(out, "audio.wav")])
    meta.update(source=src, scene_changes=times, has_audio=os.path.exists(os.path.join(out, "audio.wav")))
    with open(os.path.join(out, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    return out, meta


def cmd_frames(args):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("ffmpeg/ffprobe가 없다: brew install ffmpeg", file=sys.stderr)
        return 1
    files = video_files(args.target)
    if not files:
        print("영상 파일이 없다", file=sys.stderr)
        return 1
    for src in files:
        out, meta = analyze_one(src, args.out, args.threshold)
        print(f"✓ {os.path.basename(src)}: {meta['duration']:.1f}초, 장면 전환 {len(meta['scene_changes'])}번 → {out}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pick")
    p.add_argument("ads_csv")
    p.add_argument("--out", required=True)
    p.add_argument("--top", type=int, default=5)
    d = sub.add_parser("download")
    d.add_argument("winners")
    d.add_argument("--dest", required=True)
    fr = sub.add_parser("frames")
    fr.add_argument("target")
    fr.add_argument("--out", required=True)
    fr.add_argument("--threshold", type=float, default=0.3, help="장면 전환 민감도 (낮을수록 많이 잡는다)")
    args = ap.parse_args(argv)
    return {"pick": cmd_pick, "download": cmd_download, "frames": cmd_frames}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
