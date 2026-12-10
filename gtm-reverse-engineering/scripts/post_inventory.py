"""채널별로 모은 게시물 원자료를 하나의 전수 목록과 성과 요약으로 합친다. 광고는 brand-ads-finder가 맡는다.

    python3 post_inventory.py --out <RUN> --brand "<브랜드>" \
        --ig ig_raw.txt --ig-views reels.tsv --tiktok tt.tsv --youtube yt.tsv \
        --threads threads_raw.txt [--topics topics.json]

입력은 모두 선택이고, 수집 방법은 references/sources.md의 "Full inventory" 항목에 있다.

    --ig        한 줄에 하나: 숏코드|R 또는 P|좋아요|댓글|협업계정|댓글CTA키워드|첫줄
    --ig-views  ig_reels.py가 쓴 reels.tsv (date, shortcode, views)
    --tiktok    yt-dlp 탭 구분: id, 조회, 좋아요, 댓글, 제목
    --youtube   yt-dlp 탭 구분: id, 업로드일(YYYYMMDD), 조회, 좋아요, 댓글, 길이(초), 제목
    --threads   한 줄에 하나: 숏코드|반응수|본문 첫부분   (반응 = 좋아요+답글+리포스트+공유)
    --topics    {"주제 이름": "정규식", ...} 순서대로 처음 맞는 주제를 붙인다. 없으면 주제 열은 비운다.

날짜는 인스타·스레드는 숏코드에서, 틱톡은 영상 ID(상위 32비트 = 유닉스 초)에서 계산한다. 결과:

    <RUN>/all_posts.csv   채널·날짜·형식·링크·조회·좋아요·댓글·반응·CTA·주제·훅 형식·첫 줄
    <RUN>/inventory.md    채널 요약, 채널별 상위 게시물(링크), 훅 형식·주제·월별 중앙값,
                          인스타 댓글 게이트 비교

표준 라이브러리만 쓴다.
"""
import argparse
import collections
import csv
import datetime
import json
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ig_reels import KST, shortcode_date  # noqa: E402

# 첫 줄에서 훅 형식을 고른다. 위에서부터 처음 맞는 것.
FORMATS = [
    ("랭킹(TOP N)", r"(?i)\btop ?\d|\d ?위\b"),
    ("참여형(고르기)", r"카드|\d번 중|골라|고르|(?i:pick)"),
    ("경고·자극", r"🚨|⚠|소름|팩트|절대|경고"),
    ("시의성 오프닝", r"^\W*(20\d\d년|올해|이번 ?(주|달|달엔)|\d{1,2}월)"),
    ("특징·유형", r"특징|유형|이유"),
    ("질문형", r"\?|까\s*$|까[ .!]"),
]
COLUMNS = ["platform", "date", "type", "id", "url", "views", "likes", "comments", "reactions",
           "cta_keyword", "collab", "topic", "hook_format", "hook"]


def num(text):
    try:
        return int(float(str(text).replace(",", "")))
    except ValueError:
        return None


def tiktok_date(video_id):
    return datetime.datetime.fromtimestamp(int(video_id) >> 32, KST).date().isoformat()


def hook_format(text):
    for name, pattern in FORMATS:
        if re.search(pattern, text or ""):
            return name
    return "기타"


def topic_of(text, topics):
    for name, pattern in topics:
        if re.search(pattern, text or ""):
            return name
    return ""


def read_lines(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return [line.rstrip("\n") for line in f if line.strip()]


def load_ig(path, views_path=None):
    views = {}
    if views_path:
        with open(views_path, encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                views[row["shortcode"]] = num(row["views"])
    rows = []
    for line in read_lines(path):
        p = (line.split("|") + [""] * 7)[:7]
        code, kind, likes, comments, collab, keyword, hook = p
        rows.append(dict(platform="Instagram", id=code, url=f"https://www.instagram.com/p/{code}/",
                         date=shortcode_date(code).isoformat(), type="릴스" if kind == "R" else "게시물",
                         views=views.get(code), likes=num(likes), comments=num(comments),
                         cta_keyword=keyword, collab=collab, hook=hook))
    return rows


def load_tiktok(path, handle):
    rows = []
    for line in read_lines(path):
        p = line.split("\t")
        if len(p) < 5 or not p[0].isdigit():
            continue
        rows.append(dict(platform="TikTok", id=p[0], url=f"https://www.tiktok.com/@{handle}/video/{p[0]}",
                         date=tiktok_date(p[0]), type="영상", views=num(p[1]), likes=num(p[2]),
                         comments=num(p[3]), hook=p[4]))
    return rows


def load_youtube(path):
    rows = []
    for line in read_lines(path):
        p = line.split("\t")
        if len(p) < 7:
            continue
        d = p[1]
        rows.append(dict(platform="YouTube", id=p[0], url=f"https://www.youtube.com/watch?v={p[0]}",
                         date=f"{d[:4]}-{d[4:6]}-{d[6:8]}" if d.isdigit() else "",
                         type="쇼츠" if (num(p[5]) or 0) <= 180 else "롱폼",
                         views=num(p[2]), likes=num(p[3]), comments=num(p[4]), hook=p[6]))
    return rows


def load_threads(path, handle):
    rows = []
    for line in read_lines(path):
        p = (line.split("|", 2) + ["", ""])[:3]
        link_only = re.match(r"\S+\.\w{2,}/?\S*…?\s", p[2] + " ") and len(p[2]) < 60
        rows.append(dict(platform="Threads", id=p[0], url=f"https://www.threads.com/@{handle}/post/{p[0]}",
                         date=shortcode_date(p[0]).isoformat(), type="링크 답글" if link_only else "글",
                         reactions=num(p[1]), hook=p[2]))
    return rows


def finish(rows, topics):
    for r in rows:
        for key in ("views", "likes", "comments", "reactions", "cta_keyword", "collab"):
            r.setdefault(key, None if key in ("views", "likes", "comments", "reactions") else "")
        if r["reactions"] is None and r["likes"] is not None:
            r["reactions"] = r["likes"] + (r["comments"] or 0)
        r["topic"] = topic_of(f"{r['hook']} {r['cta_keyword']}", topics)
        r["hook_format"] = hook_format(r["hook"])
    return sorted(rows, key=lambda r: (r["platform"], r["date"]))


def med(values):
    vs = [v for v in values if v is not None]
    return int(statistics.median(vs)) if vs else None


def fmt(n):
    return "—" if n is None else f"{n:,}"


def metric(rows):
    return "views" if any(r["views"] is not None for r in rows) else "reactions"


def cell(text, width=45):
    t = re.sub(r"\s+", " ", text or "").replace("|", "/")
    return t if len(t) <= width else t[: width - 1] + "…"


def group_table(rows, key, label, m):
    groups = collections.defaultdict(list)
    for r in rows:
        groups[r[key] or "—"].append(r[m])
    lines = [f"| {label} | 개수 | 중앙값 |", "|---|---|---|"]
    for name, vs in sorted(groups.items(), key=lambda kv: -(med(kv[1]) or 0)):
        lines.append(f"| {name} | {len(vs)} | {fmt(med(vs))} |")
    return lines


def summarize(rows, brand, top=10):
    by = collections.OrderedDict()
    for r in rows:
        by.setdefault(r["platform"], []).append(r)
    out = [f"# {brand} 게시물 전수 목록 요약", "",
           "| 채널 | 게시물 | 기간 | 기준 지표 | 중앙값 | 합계 | 반응 0 |", "|---|---|---|---|---|---|---|"]
    for pf, rs in by.items():
        m = metric(rs)
        dates = sorted(r["date"] for r in rs if r["date"])
        span = f"{dates[0]} ~ {dates[-1]}" if dates else "—"
        zero = sum(1 for r in rs if not r["reactions"])
        out.append(f"| {pf} | {len(rs)} | {span} | {'조회' if m == 'views' else '반응'} | "
                   f"{fmt(med(r[m] for r in rs))} | {fmt(sum(r[m] or 0 for r in rs))} | {zero} |")
    for pf, rs in by.items():
        m = metric(rs)
        out += ["", f"## {pf}", "", f"### 상위 {top} ({'조회' if m == 'views' else '반응'}순)", "",
                "| 날짜 | 형식 | 조회 | 좋아요 | 댓글 | 반응 | CTA | 첫 줄 | 링크 |",
                "|---|---|---|---|---|---|---|---|---|"]
        for r in sorted(rs, key=lambda r: -(r[m] or 0))[:top]:
            out.append(f"| {r['date']} | {r['type']} | {fmt(r['views'])} | {fmt(r['likes'])} | "
                       f"{fmt(r['comments'])} | {fmt(r['reactions'])} | {r['cta_keyword'] or ''} | "
                       f"{cell(r['hook'])} | [열기]({r['url']}) |")
        out += ["", "### 훅 형식별", ""] + group_table(rs, "hook_format", "훅 형식", m)
        if any(r["topic"] for r in rs):
            out += ["", "### 주제별", ""] + group_table(rs, "topic", "주제", m)
        months = collections.defaultdict(list)
        for r in rs:
            months[r["date"][:7]].append(r[m])
        out += ["", "### 월별", "", "| 월 | 개수 | 중앙값 | 최대 |", "|---|---|---|---|"]
        for mo in sorted(months):
            out.append(f"| {mo} | {len(months[mo])} | {fmt(med(months[mo]))} | "
                       f"{fmt(max((v or 0) for v in months[mo]))} |")
        if pf == "Instagram":
            gated = [r for r in rs if r["cta_keyword"]]
            open_ = [r for r in rs if not r["cta_keyword"] and r["likes"] is not None]
            if gated and open_:
                out += ["", "### 댓글 게이트 비교", "", "| 구분 | 개수 | 조회 중앙값 | 좋아요 중앙값 | 댓글 중앙값 |",
                        "|---|---|---|---|---|"]
                for label, grp in (("댓글 키워드 CTA 있음", gated), ("없음", open_)):
                    out.append(f"| {label} | {len(grp)} | {fmt(med(r['views'] for r in grp))} | "
                               f"{fmt(med(r['likes'] for r in grp))} | {fmt(med(r['comments'] for r in grp))} |")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--brand", required=True)
    ap.add_argument("--ig")
    ap.add_argument("--ig-views")
    ap.add_argument("--tiktok")
    ap.add_argument("--tiktok-handle", default="")
    ap.add_argument("--youtube")
    ap.add_argument("--threads")
    ap.add_argument("--threads-handle", default="")
    ap.add_argument("--topics")
    ap.add_argument("--top", type=int, default=10)
    args = ap.parse_args(argv)

    topics = []
    if args.topics:
        with open(args.topics, encoding="utf-8") as f:
            topics = list(json.load(f).items())
    rows = []
    if args.ig:
        rows += load_ig(args.ig, args.ig_views)
    if args.tiktok:
        rows += load_tiktok(args.tiktok, args.tiktok_handle)
    if args.youtube:
        rows += load_youtube(args.youtube)
    if args.threads:
        rows += load_threads(args.threads, args.threads_handle)
    if not rows:
        print("입력이 없다: --ig, --tiktok, --youtube, --threads 중 하나 이상", file=sys.stderr)
        return 1
    rows = finish(rows, topics)

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "all_posts.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(args.out, "inventory.md"), "w", encoding="utf-8") as f:
        f.write(summarize(rows, args.brand, args.top))
    print(f"게시물 {len(rows)}개 → {os.path.join(args.out, 'inventory.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
