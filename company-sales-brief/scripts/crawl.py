"""회사 웹사이트를 크롤링해 페이지 텍스트와 사이트 진단 신호를 모은다.

    python3 crawl.py <url> --out <RUN> [--max-pages 40] [--extra <url> ...]

수집 순서: 시작 URL → --extra → 메인 페이지 내부 링크 → sitemap. --max-pages는 성공한 페이지만 센다.
robots.txt의 Disallow는 자동으로 찾은 URL(메인 링크, sitemap)에만 적용한다. 시작 URL과 --extra는
사용자가 직접 지정한 페이지라 그대로 읽는다. 시작 URL이 막혀도(403 등) --extra가 있으면 계속한다.

각 페이지에서 제목·메타·본문 텍스트·이미지·링크를 뽑고, 대상 사이트 페이지들에 반복되는
줄(헤더·푸터)과 이미지는 공통 영역으로 분리한다. 문자 인코딩은 응답 헤더 → meta charset →
UTF-8 → CP949 순으로 판단한다. 결과:

    <RUN>/site/*.html   원본 HTML (UTF-8로 저장)
    <RUN>/crawl.json    페이지별 구조화 데이터 + 진단 신호
    <RUN>/crawl.md      사람이 읽을 요약 (사업자 정보, 진단 신호, 페이지별 텍스트)

표준 라이브러리만 쓴다. 일부 사이트는 기본 fetch 도구에 403을 주므로 브라우저 UA로 요청한다.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")
BLOCK = {"p", "div", "li", "br", "h1", "h2", "h3", "h4", "h5", "tr", "section", "article", "header", "footer", "dt", "dd"}
# <template>은 건너뛰지 않는다: 사이트 빌더 위젯(아임웹 등)이 그 안의 내용을 shadow DOM으로 그려서
# 화면에는 보이는데 브라우저 innerText에는 안 잡힌다. HTML에서 읽는 게 유일한 텍스트 경로다.
SKIP = {"script", "style", "noscript", "svg"}
PLACEHOLDER_HREFS = {"https://", "http://", "https:", "http:"}
# 계정·장바구니 같은 기능 링크는 수집하지 않는다 (로그아웃 링크를 따라가면 세션이 바뀔 수도 있다).
# 경로 조각 단위로만 맞춘다: /bloginfo, /cartoon-class 같은 페이지는 건너뛰지 않는다.
SKIP_PATH_RE = re.compile(r"(^|/)(log_?out|log_?in|sign_?(in|up|out)|site_join\w*|join|shop_cart|cart|mypage|"
                          r"my_?account|password)(\.\w+)?(/|$)|\.(pdf|zip|jpe?g|png|gif|webp|mp4)$", re.I)
BIZ_RE = re.compile(r"사업자\s*등록번호|통신판매|대표자|상호명?\s*[:：]|사업장\s*주소|소재지|개인정보\s*(관리)?\s*책임자|호스팅\s*제공")
PLATFORMS = [
    ("아임웹(imweb)", "cdn.imweb.me"), ("카페24", "cafe24"), ("Wix", "wixstatic.com"),
    ("Shopify", "cdn.shopify.com"), ("WordPress", "wp-content"), ("식스샵", "sixshop"),
    ("LiveKlass", "liveklass"), ("oopy(Notion)", "oopy"), ("Framer", "framerusercontent.com"),
    ("Webflow", "webflow"), ("네이버 스마트스토어", "smartstore.naver.com"),
]


def fetch(url, timeout=20):
    """(status, final_url, body bytes, content-type)."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.geturl(), r.read(), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        return e.code, url, b"", ""
    except Exception as e:  # DNS, timeout, TLS
        return 0, url, str(e).encode(), ""


def decode_html(raw, content_type=""):
    """(text, encoding, lossy). 선언된 charset → UTF-8 → CP949(EUC-KR 상위 집합) 순으로 시도한다."""
    declared = re.search(r"charset=([\w-]+)", content_type or "", re.I)
    if not declared:
        declared = re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", raw[:4096], re.I)
    names = []
    if declared:
        name = declared.group(1)
        names.append(name.decode("ascii", "ignore") if isinstance(name, bytes) else name)
    names += ["utf-8", "cp949"]
    for enc in names:
        enc = "cp949" if enc.lower() in ("euc-kr", "ks_c_5601-1987", "ksc5601") else enc
        try:
            return raw.decode(enc), enc, False
        except (LookupError, UnicodeDecodeError):
            continue
    text = raw.decode("utf-8", "replace")
    return text, "utf-8", text.count("�") > 20


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.chunks = []
        self.title = ""
        self._in_title = False
        self._title_done = False
        self.meta = {}
        self.links = []   # [href, text]
        self.images = []  # (src, alt)
        self._a = None
        self._unlabeled = None  # 텍스트 없이 닫힌 링크: 바로 뒤 텍스트를 라벨로 쓴다

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in SKIP:
            self.skip += 1
        if tag == "title":
            # 문서 제목은 첫 <title> 하나만. SVG 아이콘 안의 <title>은 무시한다.
            self._in_title = not self.skip and not self._title_done
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key in ("description", "keywords", "og:title", "og:description", "og:image", "og:url", "generator"):
                self.meta[key] = a.get("content") or ""
        elif tag == "a":
            self._a = [a.get("href") or "", []]
            self._unlabeled = None
        elif tag == "img":
            src = a.get("data-src") or a.get("data-original") or a.get("src") or ""
            alt = (a.get("alt") or "").strip()
            if src and not src.startswith("data:"):
                self.images.append((src, alt))
            if alt and not self.skip:
                self.chunks.append(f"[이미지: {alt}]")
                if self._a is not None:
                    self._add_link_text(alt)
                else:
                    self._label_unlabeled(alt)
        if tag in BLOCK:
            self.chunks.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
        if tag == "title" and self._in_title:
            self._in_title = False
            self._title_done = True
        if tag == "a" and self._a is not None:
            text = " ".join(self._a[1])
            self.links.append([self._a[0].strip(), text])
            self._unlabeled = None if text else len(self.links) - 1
            self._a = None
        if tag in BLOCK:
            self.chunks.append("\n")

    def _add_link_text(self, text):
        """이미지 alt와 같은 글자가 바로 뒤에 또 나오는 경우(아이콘 + 라벨)는 한 번만 쓴다."""
        text = re.sub(r"\s+", " ", text).strip()
        if text and (not self._a[1] or self._a[1][-1] != text):
            self._a[1].append(text)

    def _label_unlabeled(self, text):
        if self._unlabeled is not None and text.strip():
            self.links[self._unlabeled][1] = "근처: " + text.strip()[:40]
            self._unlabeled = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
            return
        if self.skip or not data.strip():
            return
        self.chunks.append(data.strip() + " ")
        if self._a is not None:
            self._add_link_text(data)
        else:
            self._label_unlabeled(data)

    def lines(self):
        out, seen = [], set()
        for line in "".join(self.chunks).split("\n"):
            line = re.sub(r"\s+", " ", line).strip()
            if line and line not in seen:
                seen.add(line)
                out.append(line)
        return out


def parse_page(html, url):
    p = PageParser()
    p.feed(html)
    links = []
    for href, text in p.links:
        abs_href = href if href in PLACEHOLDER_HREFS or href.startswith(("javascript:", "#", "tel:", "mailto:")) \
            else urllib.parse.urljoin(url, href)
        links.append({"href": abs_href, "raw": href, "text": text[:80]})
    images = []
    seen = set()
    for src, alt in p.images:
        u = urllib.parse.urljoin(url, src)
        if u not in seen:
            seen.add(u)
            images.append({"src": u, "alt": alt})
    platform = [name for name, needle in PLATFORMS if needle in html]
    m = re.search(r"cdn\.imweb\.me/upload/S(\d{8})", html)
    return {
        "url": url,
        "host": urllib.parse.urlparse(url).netloc,
        "title": re.sub(r"\s+", " ", p.title).strip(),
        "meta": p.meta,
        "lines": p.lines(),
        "links": links,
        "images": images,
        "platform": platform,
        "imweb_site_date": m.group(1) if m else None,
    }


def split_boilerplate(pages, ratio=0.6):
    """여러 페이지에 반복되는 줄과 이미지를 공통 영역으로 분리한다. 페이지가 3개 미만이면 분리하지 않는다.
    각 페이지에 body(고유 텍스트 줄)와 own_images(고유 이미지)를 채운다."""
    for pg in pages:
        pg["body"], pg["own_images"] = list(pg["lines"]), list(pg["images"])
    if len(pages) < 3:
        return [], pages
    cut = max(2, int(len(pages) * ratio + 0.999))

    def common_of(key):
        count = {}
        for pg in pages:
            for k in set(key(pg)):
                count[k] = count.get(k, 0) + 1
        return {k for k, c in count.items() if c >= cut}

    common = common_of(lambda pg: pg["lines"])
    common_imgs = common_of(lambda pg: [i["src"] for i in pg["images"]])
    for pg in pages:
        pg["body"] = [l for l in pg["lines"] if l not in common]
        pg["own_images"] = [i for i in pg["images"] if i["src"] not in common_imgs]
    return [l for l in pages[0]["lines"] if l in common], pages


def audit_page(pg):
    placeholder = [l for l in pg["links"] if l["raw"] in PLACEHOLDER_HREFS]
    hash_links = [l for l in pg["links"] if l["raw"] == "#" and l["text"]]
    body = pg.get("body", pg["lines"])
    own = pg.get("own_images", pg["images"])
    text_chars = sum(len(l) for l in body if not l.startswith("[이미지:"))
    return {
        "placeholder_links": [l["text"] or "(텍스트 없음)" for l in placeholder],
        "hash_links_with_text": [l["text"] for l in hash_links][:20],
        "text_chars": text_chars,
        "image_count": len(own),
        # 판매 상세는 환불 규정 같은 글이 붙어도 이미지가 본문이다: 고유 이미지 5장 이상 + 글 1,500자 미만
        "image_heavy": len(own) >= 5 and text_chars < 1500,
        # 글도 이미지도 거의 없으면 자바스크립트로 그리는 페이지일 가능성이 크다
        "low_text": text_chars < 100 and len(own) < 5,
        "missing_meta_description": not pg["meta"].get("description"),
    }


def robots_rules(base):
    status, _, body, _ = fetch(urllib.parse.urljoin(base, "/robots.txt"))
    disallow, sitemaps, applies = [], [], False
    if status != 200:
        return disallow, sitemaps
    for raw in body.decode("utf-8", "ignore").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = (s.strip() for s in line.split(":", 1))
        k = k.lower()
        if k == "user-agent":
            applies = v == "*"
        elif k == "disallow" and applies and v:
            disallow.append(v)
        elif k == "sitemap":
            sitemaps.append(v)
    return disallow, sitemaps


def allowed(url, disallow):
    path = urllib.parse.urlparse(url).path or "/"
    q = urllib.parse.urlparse(url).query
    full = path + ("?" + q if q else "")
    for rule in disallow:
        pat = re.escape(rule).replace(r"\*", ".*")
        if re.match(pat, full):
            return False
    return True


def sitemap_urls(urls, depth=0):
    found = []
    for sm in urls:
        status, _, body, _ = fetch(sm)
        if status != 200:
            continue
        locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", body.decode("utf-8", "ignore"))
        nested = [l for l in locs if l.endswith(".xml")]
        found += [l for l in locs if not l.endswith(".xml")]
        if nested and depth < 1:
            found += sitemap_urls(nested, depth + 1)
    return found


def slug(url, host):
    p = urllib.parse.urlparse(url)
    s = (p.path.strip("/") or "index") + ("_" + p.query if p.query else "")
    s = re.sub(r"[^\w가-힣.-]+", "_", s)[:80]
    return s if p.netloc == host else f"{p.netloc}_{s}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-pages", type=int, default=40, help="성공한 페이지 수 상한")
    ap.add_argument("--extra", nargs="*", default=[], help="같이 수집할 추가 URL (외부 판매 페이지, 브라우저에서 찾은 페이지)")
    args = ap.parse_args()

    start = args.url if "://" in args.url else "https://" + args.url
    extras = [u if "://" in u else "https://" + u for u in args.extra]
    os.makedirs(os.path.join(args.out, "site"), exist_ok=True)
    status, final, body, ctype = fetch(start)
    if status != 200:
        if not extras:
            sys.exit(f"메인 페이지를 못 가져왔어요 (HTTP {status}): {start}\n"
                     "브라우저로 읽어서 찾은 페이지 URL을 --extra로 넘겨 다시 실행하세요.")
        print(f"⚠ 메인 페이지를 못 가져왔어요 (HTTP {status}). --extra 페이지만 수집합니다.")
        final = start
    host = urllib.parse.urlparse(final).netloc
    base = f"{urllib.parse.urlparse(final).scheme}://{host}"
    disallow, sm = robots_rules(base)
    from_sitemap = sitemap_urls(sm or [base + "/sitemap.xml"])
    from_home = []
    if status == 200:
        home = parse_page(decode_html(body, ctype)[0], final)
        from_home = [l["href"] for l in home["links"]
                     if urllib.parse.urlparse(l["href"]).netloc == host and l["href"].startswith("http")]
    print(f"메인 확인: {final} · sitemap {len(from_sitemap)}개 · 메인 내부 링크 {len(set(from_home))}개 · 추가 {len(extras)}개")
    if any(r.strip() == "/" for r in disallow):
        print("⚠ robots.txt가 사이트 전체 수집을 막아요. 시작 URL과 --extra만 읽습니다. 나머지는 브라우저로 확인하세요.")

    # (url, 사용자가 직접 지정했는지)
    queue, seen_q = [], set()
    for u, direct in [(final, True)] + [(e, True) for e in extras] + [(h, False) for h in from_home] \
            + [(s, False) for s in from_sitemap]:
        u = u.split("#", 1)[0]
        if u and u not in seen_q:
            seen_q.add(u)
            queue.append((u, direct))

    pages, failed, skipped_robots, skipped_func, left = [], [], 0, 0, 0
    for idx, (u, direct) in enumerate(queue):
        if len(pages) >= args.max_pages:
            left = len(queue) - idx
            break
        path = urllib.parse.urlparse(u).path
        if not direct:
            if urllib.parse.urlparse(u).netloc == host and not allowed(u, disallow):
                skipped_robots += 1
                continue
            if SKIP_PATH_RE.search(path):
                skipped_func += 1
                continue
        if u == final and status == 200:
            st, fu, raw, ct = status, final, body, ctype
        else:
            st, fu, raw, ct = fetch(u)
            time.sleep(0.3)
        if st != 200 or not raw:
            failed.append({"url": u, "status": st})
            print(f"  실패 {st} {u}")
            continue
        html, enc, lossy = decode_html(raw, ct)
        name = slug(fu, host)
        with open(os.path.join(args.out, "site", name + ".html"), "w", encoding="utf-8") as f:
            f.write(html)
        pg = parse_page(html, fu)
        pg.update(status=st, file=f"site/{name}.html", encoding=enc, lossy=lossy)
        pages.append(pg)
        print(f"  수집 {st} {fu}" + (f" ({enc})" if enc != "utf-8" else "") + (" ⚠ 글자 깨짐" if lossy else ""))

    own = [p for p in pages if p["host"] == host]
    other = [p for p in pages if p["host"] != host]
    common, own = split_boilerplate(own)
    split_boilerplate(other)  # 외부 페이지는 body/own_images만 채운다 (서로 다른 사이트라 분리 안 함)
    titles = {}
    for pg in own + other:
        pg["audit"] = audit_page(pg)
    for pg in own:
        titles.setdefault(pg["title"], []).append(pg["url"])
    biz = [l for l in common if BIZ_RE.search(l)] or \
          list(dict.fromkeys(l for pg in own for l in pg["lines"] if BIZ_RE.search(l)))
    biz_other = {}
    for pg in other:
        lines = [l for l in pg["lines"] if BIZ_RE.search(l)]
        if lines:
            biz_other.setdefault(pg["host"], list(dict.fromkeys(lines)))
    summary = {
        "start": start, "final": final, "host": host, "home_status": status,
        "platform": sorted({x for pg in own for x in pg["platform"]}),
        "imweb_site_date": next((pg["imweb_site_date"] for pg in own if pg["imweb_site_date"]), None),
        "robots_disallow": disallow,
        "sitemap_count": len(from_sitemap),
        "pages_ok": len(pages),
        "pages_failed": failed,
        "skipped": {"robots": skipped_robots, "account_or_file": skipped_func, "over_max_pages": left},
        "business_info": biz,
        "business_info_other_hosts": biz_other,
        "duplicate_titles": {t: u for t, u in titles.items() if len(u) > 1},
        "lossy_pages": [p["url"] for p in pages if p["lossy"]],
    }
    data = {"summary": summary, "common_lines": common, "pages": own + other}
    with open(os.path.join(args.out, "crawl.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    with open(os.path.join(args.out, "crawl.md"), "w", encoding="utf-8") as f:
        f.write(render_md(data))
    flagged = sum(1 for pg in own if pg["audit"]["placeholder_links"] or pg["audit"]["image_heavy"]
                  or pg["audit"]["low_text"])
    print(f"완료: 페이지 {len(pages)}개 (실패 {len(failed)}) · 진단 신호 있는 페이지 {flagged}개")
    if left:
        print(f"⚠ --max-pages {args.max_pages}에 걸려 {left}개 URL을 못 읽었어요. 필요하면 값을 올리세요.")
    print(f"→ {os.path.join(args.out, 'crawl.md')}")


def render_md(data):
    s = data["summary"]
    sk = s["skipped"]
    out = [f"# 크롤링 요약: {s['host']}", "",
           f"- 시작 URL: {s['start']} → {s['final']} (HTTP {s['home_status']})",
           f"- 플랫폼 추정: {', '.join(s['platform']) or '알 수 없음'}",
           f"- 아임웹 업로드 폴더 날짜(사이트 구축 시점 힌트): {s['imweb_site_date'] or '-'}",
           f"- sitemap URL {s['sitemap_count']}개 · 수집 성공 {s['pages_ok']}개 · 실패 {len(s['pages_failed'])}개",
           f"- 건너뜀: robots {sk['robots']}개 · 계정/장바구니/파일 {sk['account_or_file']}개 · 상한 초과 {sk['over_max_pages']}개",
           f"- robots Disallow: {', '.join(s['robots_disallow']) or '-'}"]
    if s["lossy_pages"]:
        out.append(f"- ⚠ 글자가 깨졌을 수 있는 페이지: {', '.join(s['lossy_pages'])}")
    out += ["", "## 사업자 정보 (대상 사이트 푸터)", ""]
    out += [f"- {l}" for l in s["business_info"]] or ["- (못 찾음)"]
    for h, lines in s["business_info_other_hosts"].items():
        out += ["", f"### 다른 사이트의 사업자 정보: {h} (대상 회사 정보가 아닐 수 있음)", ""] + [f"- {l}" for l in lines]
    out += ["", "## 진단 신호", ""]
    for f in s["pages_failed"]:
        out.append(f"- 읽기 실패 HTTP {f['status']}: {f['url']}")
    for t, urls in s["duplicate_titles"].items():
        out.append(f"- 제목 중복 '{t}': {len(urls)}개 페이지")
    for pg in data["pages"]:
        a = pg["audit"]
        notes = []
        if a["placeholder_links"]:
            notes.append(f"빈 링크(https://) {len(a['placeholder_links'])}개: {', '.join(a['placeholder_links'][:12])}")
        if a["image_heavy"]:
            notes.append(f"이미지 위주 페이지 (글 {a['text_chars']}자, 고유 이미지 {a['image_count']}장) → 핵심 상품이면 slice_images.py로 판독")
        if a["low_text"]:
            notes.append(f"글이 거의 없음 ({a['text_chars']}자, 자바스크립트로 그리는 페이지로 추정) → 브라우저로 확인")
        if a["missing_meta_description"]:
            notes.append("meta description 없음")
        if notes:
            out.append(f"- {pg['url']}: " + " / ".join(notes))
    out += ["", "## 공통 영역 (헤더·푸터, 여러 페이지 반복)", ""] + [f"    {l}" for l in data["common_lines"]]
    for pg in data["pages"]:
        out += ["", f"## {pg['title'] or '(제목 없음)'} — {pg['url']}", ""]
        if pg["meta"].get("description"):
            out.append(f"> meta description: {pg['meta']['description']}")
        out += pg.get("body", pg["lines"])
        nav = [f"{l['text']} → {l['raw'] if l['raw'] in PLACEHOLDER_HREFS else l['href']}"
               for l in pg["links"] if l["text"] and len(l["text"]) <= 20 and not l["raw"].startswith("javascript")]
        if nav:
            out += ["", "링크:"] + [f"- {n}" for n in dict.fromkeys(nav)][:40]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()
