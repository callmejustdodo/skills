"""Instagram 릴스 탭에서 모은 '숏코드:조회수' 목록을 날짜별 표로 바꾼다.

    python3 ig_reels.py <reels_raw.txt> --out <RUN>

입력: 공백이나 줄바꿈으로 구분한 `숏코드:조회수` 토큰 (예: `DSukFEfD8bW:527K DcQs2uePvMU:8,993`).
릴스 탭에서 모으는 방법은 references/sources.md의 Instagram 항목에 있다.

게시일은 숏코드에서 계산한다. 숏코드는 미디어 ID의 base64이고, 미디어 ID의 상위 비트(>> 23)는
인스타그램 기준 시각(2011-08-24 21:07:01.721 UTC)부터 흐른 밀리초다. 결과:

    <RUN>/reels.tsv    date, shortcode, views (날짜순)
    <RUN>/reels.md     월별 릴스 수·중앙값·최대·10만+ 개수, 상위 15개

표준 라이브러리만 쓴다.
"""
import argparse
import collections
import datetime
import os
import statistics
import sys

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
IG_EPOCH_MS = 1314220021721
KST = datetime.timezone(datetime.timedelta(hours=9))


def shortcode_date(code, tz=KST):
    n = 0
    for ch in code:
        n = n * 64 + ALPHABET.index(ch)
    return datetime.datetime.fromtimestamp(((n >> 23) + IG_EPOCH_MS) / 1000, tz).date()


def parse_views(text):
    """'8,993' → 8993, '11.5K' → 11500, '1.2M' → 1200000, '1.2만' → 12000."""
    t = text.replace(",", "").strip()
    for suffix, mult in (("K", 1_000), ("M", 1_000_000), ("만", 10_000), ("천", 1_000)):
        if t.upper().endswith(suffix):
            return int(round(float(t[: -len(suffix)]) * mult))
    return int(float(t))


def parse_tokens(raw):
    rows, seen = [], set()
    for tok in raw.split():
        if ":" not in tok:
            continue
        code, views = tok.rsplit(":", 1)
        if code in seen:
            continue
        seen.add(code)
        rows.append((shortcode_date(code), code, parse_views(views)))
    return sorted(rows)


def summarize(rows, top=15):
    by_month = collections.defaultdict(list)
    for d, _, v in rows:
        by_month[d.strftime("%Y-%m")].append(v)
    lines = [f"# 릴스 {len(rows)}개 ({rows[0][0]} → {rows[-1][0]})", "",
             "| 월 | 릴스 수 | 조회 중앙값 | 최대 | 10만+ |", "|---|---|---|---|---|"]
    for month in sorted(by_month):
        vs = by_month[month]
        lines.append(f"| {month} | {len(vs)} | {int(statistics.median(vs)):,} | {max(vs):,} | "
                     f"{sum(v >= 100_000 for v in vs)} |")
    lines += ["", f"## 조회수 상위 {top}", "", "| 날짜 | 릴스 | 조회수 |", "|---|---|---|"]
    for d, code, v in sorted(rows, key=lambda r: -r[2])[:top]:
        lines.append(f"| {d} | https://www.instagram.com/reel/{code}/ | {v:,} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("raw")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    with open(args.raw, encoding="utf-8") as f:
        rows = parse_tokens(f.read())
    if not rows:
        print("릴스 토큰이 없다 ('숏코드:조회수' 형식인지 확인)", file=sys.stderr)
        return 1
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "reels.tsv"), "w", encoding="utf-8") as f:
        f.write("date\tshortcode\tviews\n")
        f.writelines(f"{d}\t{c}\t{v}\n" for d, c, v in rows)
    with open(os.path.join(args.out, "reels.md"), "w", encoding="utf-8") as f:
        f.write(summarize(rows))
    print(f"릴스 {len(rows)}개 → {os.path.join(args.out, 'reels.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
