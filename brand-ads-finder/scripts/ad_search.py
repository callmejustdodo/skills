"""브랜드의 광고를 모든 광고 라이브러리에서 찾기 위한 검색 URL을 만들고, 찾은 광고를 표로 정리한다.

    python3 ad_search.py urls --brand "<브랜드>" --domain <도메인> [<다른 랜딩 도메인> ...] [--alias "<다른 계정 이름>" ...] [--country KR]
    python3 ad_search.py report <ads_raw.txt> --out <RUN> --brand "<브랜드>" [--as-of YYYY-MM-DD]

urls: 브랜드명, --domain마다(정확히 일치, 국가와 전 세계), --alias마다 Meta·Google·YouTube·TikTok·LinkedIn·네이버
검색 URL을 마크다운 목록으로 출력한다. 광고에서 다른 이름의 계정이나 다른 랜딩 도메인(하위 도메인, 별도 랜딩
도메인, 링크 허브 주소)을 찾을 때마다 --alias나 --domain에 더해 다시 실행한다. 링크 허브(linktr.ee 등)는 경로까지
검색하고 Google 도메인 검색은 하지 않는다(허브 전체가 걸린다).

report: ads_raw.txt (한 줄에 광고 하나)를 읽는다.

    라이브러리|순위|광고ID|시작일(YYYY-MM-DD)|계정|앵글|카피 요지|랜딩URL|화면 훅|마지막 노출일

라이브러리는 Meta, Google, YouTube, TikTok, LinkedIn, Naver 중 하나. 순위는 그 라이브러리의 노출순 정렬
순서(없으면 빈칸), 마지막 노출일은 Google처럼 알려줄 때만 쓴다. 결과:

    <RUN>/ads.csv   광고별 링크·운영일수·기간 구간
    <RUN>/ads.md    계정별·라이브러리별 개수, 기간 구간, 광고 표(링크 포함)

표준 라이브러리만 쓴다.
"""
import argparse
import collections
import csv
import datetime
import os
import re
import sys
import urllib.parse

FIELDS = ["library", "rank", "ad_id", "start", "account", "angle", "copy", "landing", "screen_hook", "last_seen"]
META_SORT = "&sort_data[mode]=total_impressions&sort_data[direction]=desc"


def q(text):
    return urllib.parse.quote(text)


def meta_url(query, country="KR", exact=False):
    """Meta 광고 라이브러리 키워드 검색. 노출 많은 순으로 정렬한다. exact면 따옴표로 묶어 정확히 일치."""
    kind = "keyword_exact_phrase" if exact else "keyword_unordered"
    return ("https://www.facebook.com/ads/library/?active_status=all&ad_type=all"
            f"&country={country}&q={q(chr(34) + query + chr(34) if exact else query)}"
            f"&search_type={kind}&media_type=all{META_SORT}")


LINK_HUBS = {"linktr.ee", "litt.ly", "link.inpock.co.kr", "inpock.co.kr", "bit.ly", "beacons.ai", "lnk.bio",
             "taplink.cc", "linkin.bio", "msha.ke", "url.kr", "han.gl"}


def normalize_domain(value):
    """'https://www.a.com/x' → ('a.com', False). 링크 허브는 경로를 남긴다: ('linktr.ee/brand', True)."""
    v = re.sub(r"^https?://", "", (value or "").strip()).removeprefix("www.").rstrip("/")
    host = v.split("/")[0].lower()
    if host in LINK_HUBS and "/" in v:
        return host + "/" + v.split("/", 1)[1].split("?")[0], True
    return host, False


def search_urls(brand, domains=(), aliases=(), country="KR"):
    """[(라이브러리, 무엇으로, URL)]. 순서대로 열면 된다. domains는 문자열 하나 또는 여러 개."""
    if isinstance(domains, str):
        domains = [domains]
    norm = list(dict.fromkeys(d for d in (normalize_domain(x) for x in domains) if d[0]))
    domain_names = {d for d, _ in norm}
    names = [brand] + [a for a in aliases if a and a != brand and a not in domain_names]
    names = list(dict.fromkeys(n for n in names if n))
    out = []
    for i, name in enumerate(names):
        label = "브랜드명" if i == 0 else f"계정 이름 {name}"
        out.append(("Meta", label, meta_url(name, country, exact=i > 0)))
    if brand:
        out.append(("Meta", "브랜드명 (전 세계)", meta_url(brand, "ALL")))
    for domain, hub in norm:
        kind = "링크 허브" if hub else "웹사이트 주소"
        out.append(("Meta", f"{kind} {domain}", meta_url(domain, country, exact=True)))
        out.append(("Meta", f"{kind} {domain} (전 세계)", meta_url(domain, "ALL", exact=True)))
        if not hub:
            out.append(("Google·YouTube", f"웹사이트 주소 {domain}",
                        f"https://adstransparency.google.com/?region={country}&domain={q(domain)}"))
            out.append(("Google·YouTube", f"웹사이트 주소 {domain} (전 지역)",
                        f"https://adstransparency.google.com/?region=anywhere&domain={q(domain)}"))
    out.append(("Google·YouTube", "광고주 이름 (검색창에 직접 입력)", "https://adstransparency.google.com/"))
    for name in names:
        out.append(("TikTok", f"광고주 {name} (EU 노출분)", f"https://library.tiktok.com/ads?region=all&adv_name={q(name)}"))
        out.append(("LinkedIn", f"회사 {name}", f"https://www.linkedin.com/ad-library/search?companyName={q(name)}"))
    out.append(("TikTok", "Creative Center 인기 광고 (업종별)",
                "https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en"))
    for name in names[:1] + [d for d, hub in norm if not hub]:
        out.append(("Naver", f"검색광고 스냅샷: {name}", f"https://search.naver.com/search.naver?query={q(name)}"))
    return out


def load(path):
    ads = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            parts = (line.rstrip("\n").split("|") + [""] * len(FIELDS))[:len(FIELDS)]
            ads.append(dict(zip(FIELDS, (p.strip() for p in parts))))
    return ads


def ad_link(ad):
    lib, ad_id = ad["library"].lower(), ad["ad_id"]
    if lib == "meta" and ad_id.isdigit():
        return f"https://www.facebook.com/ads/library/?id={ad_id}"
    if ad_id.startswith("http"):
        return ad_id
    if lib in ("youtube", "google") and re.fullmatch(r"[\w-]{11}", ad_id):
        return f"https://www.youtube.com/watch?v={ad_id}"
    return ""


def enrich(ads, as_of):
    for ad in ads:
        try:
            start = datetime.date.fromisoformat(ad["start"])
            end = datetime.date.fromisoformat(ad["last_seen"]) if ad["last_seen"] else as_of
            ad["days"] = (end - start).days
        except ValueError:
            ad["days"] = None
        d = ad["days"]
        ad["bucket"] = "" if d is None else "90일+" if d > 90 else "30–90일" if d >= 30 else "30일 미만"
        ad["url"] = ad_link(ad)
    return ads


def cell(text, width=50):
    t = re.sub(r"\s+", " ", text or "").replace("|", "/")
    return t if len(t) <= width else t[: width - 1] + "…"


def summarize(ads, brand, as_of):
    accounts = collections.Counter((a["account"] or "?", a["library"]) for a in ads)
    libs = collections.Counter(a["library"] for a in ads)
    buckets = collections.Counter(a["bucket"] or "날짜 없음" for a in ads)
    lines = [f"# {brand} 광고 전수 목록", "", f"기준일 {as_of}. 광고 {len(ads)}개, 계정 {len({a['account'] for a in ads})}개.", "",
             "| 라이브러리 | 광고 수 |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in libs.most_common()]
    lines += ["", "| 계정 | 라이브러리 | 광고 수 |", "|---|---|---|"]
    lines += [f"| {acc} | {lib} | {n} |" for (acc, lib), n in accounts.most_common()]
    lines += ["", "기간 구간: " + ", ".join(f"{k} {v}개" for k, v in buckets.most_common()), "",
              "| 라이브러리 | 순위 | 시작 | 운영일 | 계정 | 앵글 | 화면 훅 | 카피 요지 | 랜딩 | 링크 |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    order = sorted(ads, key=lambda a: (a["library"], int(a["rank"]) if a["rank"].isdigit() else 9999, a["start"]))
    for a in order:
        link = f"[열기]({a['url']})" if a["url"] else (a["ad_id"] or "—")
        landing = urllib.parse.urlparse(a["landing"]).netloc + urllib.parse.urlparse(a["landing"]).path \
            if a["landing"].startswith("http") else a["landing"]
        lines.append(f"| {a['library']} | {a['rank']} | {a['start']} | {'' if a['days'] is None else a['days']} | "
                     f"{a['account']} | {a['angle']} | {cell(a['screen_hook'], 30)} | {cell(a['copy'])} | "
                     f"{cell(landing, 30)} | {link} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("urls", help="검색 URL 목록")
    u.add_argument("--brand", required=True)
    u.add_argument("--domain", nargs="*", default=[], help="웹사이트와 광고에서 찾은 다른 랜딩 도메인·링크 허브 주소")
    u.add_argument("--alias", nargs="*", default=[])
    u.add_argument("--country", default="KR")
    r = sub.add_parser("report", help="ads_raw.txt → ads.csv, ads.md")
    r.add_argument("raw")
    r.add_argument("--out", required=True)
    r.add_argument("--brand", required=True)
    r.add_argument("--as-of", default=datetime.date.today().isoformat())
    args = ap.parse_args(argv)

    if args.cmd == "urls":
        for lib, what, url in search_urls(args.brand, args.domain, args.alias, args.country):
            print(f"- {lib} — {what}: {url}")
        return 0

    as_of = datetime.date.fromisoformat(args.as_of)
    ads = enrich(load(args.raw), as_of)
    if not ads:
        print("광고가 없다: ads_raw.txt 형식을 확인한다", file=sys.stderr)
        return 1
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "ads.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS + ["days", "bucket", "url"])
        w.writeheader()
        w.writerows(ads)
    with open(os.path.join(args.out, "ads.md"), "w", encoding="utf-8") as f:
        f.write(summarize(ads, args.brand, as_of))
    print(f"광고 {len(ads)}개 → {os.path.join(args.out, 'ads.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
