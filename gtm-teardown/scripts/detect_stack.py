"""브랜드 사이트에서 마케팅 스택(광고 픽셀·분석·CRM·앱 어트리뷰션)과 공식 소셜 계정을 찾는다.

    python3 detect_stack.py <url> --out <RUN> [--extra <url> ...] [--brand "<브랜드명>"] [--country KR]
                            [--max-scripts 20] [--no-gtm]

시작 URL과 --extra 페이지의 HTML을 읽고, 그 페이지가 부르는 같은 사이트의 스크립트 번들과 Google Tag Manager
컨테이너(gtm.js)도 받아서 함께 훑는다. 픽셀은 HTML이 아니라 번들(Next.js 등 JS 앱)이나 GTM 안에서 로드되는
경우가 많기 때문이다. 결과:

    <RUN>/stack.json   감지 결과 (도구, 근거 문자열, ID, 소셜 링크, 광고 라이브러리 URL)
    <RUN>/stack.md     사람이 읽을 요약

한계: 자바스크립트로만 그려지는 사이트(SPA)는 HTML에 픽셀이 안 보일 수 있다. 그때는 브라우저의 네트워크
요청 목록으로 확인한다 (SKILL.md Step 2). 표준 라이브러리만 쓴다.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")

# (분류, 이름, 감지 정규식 목록, ID 추출 정규식 또는 None)
# 감지 정규식은 대소문자 무시. ID 정규식의 첫 그룹이 ID다.
SIGNATURES = [
    ("광고 픽셀", "Meta Pixel", [r"connect\.facebook\.net/[^\"']*/fbevents\.js", r"fbq\(\s*['\"]init"],
     r"fbq\(\s*['\"]init['\"]\s*,\s*['\"](\d{6,20})"),
    ("광고 픽셀", "Google Ads", [r"(?-i:\bAW-\d{6,12}\b)", r"googleadservices\.com/pagead/conversion"], r"\b(AW-\d{6,12})\b"),
    ("광고 픽셀", "Kakao Pixel", [r"t1\.daumcdn\.net/kas/static/kp\.js", r"kakaoPixel\("],
     r"kakaoPixel\(\s*['\"](\d{6,25})"),
    ("광고 픽셀", "Naver 광고 전환(wcs)", [r"wcs\.naver\.net/wcslog\.js", r"wcs_add\["],
     r"wcs_add\[\s*['\"]wa['\"]\s*\]\s*=\s*['\"]([\w]+)"),
    ("광고 픽셀", "TikTok Pixel", [r"analytics\.tiktok\.com", r"ttq\.load\("], r"ttq\.load\(\s*['\"]([A-Z0-9]{10,30})"),
    ("광고 픽셀", "LinkedIn Insight", [r"snap\.licdn\.com", r"_linkedin_partner_id"],
     r"_linkedin_partner_id\s*=\s*['\"]?(\d{4,12})"),
    ("광고 픽셀", "X(Twitter) Pixel", [r"static\.ads-twitter\.com", r"twq\(\s*['\"]config"],
     r"twq\(\s*['\"]config['\"]\s*,\s*['\"](\w+)"),
    ("광고 픽셀", "Pinterest Tag", [r"s\.pinimg\.com/ct/core\.js", r"pintrk\("], None),
    ("광고 픽셀", "Snap Pixel", [r"sc-static\.net/scevent", r"snaptr\("], None),
    ("광고 픽셀", "Criteo", [r"static\.criteo\.net"], None),
    ("광고 픽셀", "Reddit Pixel", [r"redditstatic\.com/ads/pixel", r"rdt\(\s*['\"]init"], None),
    ("광고 픽셀", "Microsoft(Bing) UET", [r"bat\.bing\.com/bat\.js"], None),
    ("광고 픽셀", "모비온(Mobon)", [r"mobon\.net", r"enliple"], None),
    ("광고 픽셀", "데이블(Dable)", [r"static\.dable\.io"], None),
    ("광고 픽셀", "와이더플래닛", [r"widerplanet\.com"], None),
    ("분석", "Google Analytics 4", [r"(?-i:\bG-[A-Z0-9]{6,12}\b)", r"gtag/js\?id=G-"], r"\b(G-[A-Z0-9]{6,12})\b"),
    ("분석", "Google Tag Manager", [r"googletagmanager\.com/gtm\.js", r"(?-i:\bGTM-[A-Z0-9]{4,10}\b)"],
     r"\b(GTM-[A-Z0-9]{4,10})\b"),
    ("분석", "Naver Analytics", [r"wcs\.naver\.net"], None),
    ("분석", "Microsoft Clarity", [r"clarity\.ms/tag"], None),
    ("분석", "Hotjar", [r"static\.hotjar\.com"], None),
    ("분석", "뷰저블(Beusable)", [r"beusable\.net"], None),
    ("분석", "Mixpanel", [r"cdn\.mxpnl\.com", r"mixpanel\.init\("], None),
    ("분석", "Amplitude", [r"cdn\.amplitude\.com", r"amplitude\.(getInstance|init)\("], None),
    ("분석", "Segment", [r"cdn\.segment\.com"], None),
    ("분석", "PostHog", [r"posthog\.init\(", r"i\.posthog\.com"], None),
    ("분석", "Heap", [r"heap\.load\(|cdn\.heapanalytics\.com"], None),
    ("앱 어트리뷰션", "Airbridge", [r"static\.airbridge\.io|airbridge\.init"], None),
    ("앱 어트리뷰션", "AppsFlyer", [r"websdk\.appsflyer\.com|onelink\.me"], None),
    ("앱 어트리뷰션", "Adjust", [r"adj\.st|app\.adjust\.com"], None),
    ("앱 어트리뷰션", "Branch", [r"cdn\.branch\.io|app\.link/"], None),
    ("CRM·메시징", "채널톡(Channel Talk)", [r"cdn\.channel\.io"], None),
    ("CRM·메시징", "Braze", [r"js\.appboycdn\.com|braze\.com/web-sdk"], None),
    ("CRM·메시징", "MoEngage", [r"cdn\.moengage\.com"], None),
    ("CRM·메시징", "HubSpot", [r"js\.hs-scripts\.com|js\.hsforms\.net"], None),
    ("CRM·메시징", "Intercom", [r"widget\.intercom\.io"], None),
    ("CRM·메시징", "Klaviyo", [r"static\.klaviyo\.com"], None),
    ("CRM·메시징", "Mailchimp", [r"chimpstatic\.com|list-manage\.com"], None),
    ("CRM·메시징", "스티비(Stibee)", [r"stibee\.com"], None),
    ("CRM·메시징", "카카오 SDK(공유·채널)", [r"developers\.kakao\.com/sdk|t1\.kakaocdn\.net/kakao_js_sdk"], None),
    ("리뷰·UGC", "크리마(CREMA)", [r"crema\.me"], None),
    ("리뷰·UGC", "알파리뷰", [r"alph\.kr|alpha-review"], None),
    ("리뷰·UGC", "브이리뷰(Vreview)", [r"vreview\.tv"], None),
    ("리뷰·UGC", "Yotpo / Judge.me", [r"staticw2\.yotpo\.com|judge\.me"], None),
    ("레퍼럴·제휴", "Rewardful / FirstPromoter / ReferralCandy",
     [r"r\.wdfl\.co|rewardful|firstpromoter|referralcandy"], None),
    ("레퍼럴·제휴", "링크프라이스 / 텐핑 등 제휴", [r"linkprice\.com|tenping\.kr"], None),
    ("플랫폼", "Shopify", [r"cdn\.shopify\.com"], None),
    ("플랫폼", "카페24", [r"cafe24"], None),
    ("플랫폼", "아임웹(imweb)", [r"cdn\.imweb\.me"], None),
    ("플랫폼", "식스샵", [r"sixshop"], None),
    ("플랫폼", "Framer", [r"framerusercontent\.com"], None),
    ("플랫폼", "Webflow", [r"assets\.website-files\.com|webflow\.js"], None),
    ("플랫폼", "Wix", [r"wixstatic\.com"], None),
    ("플랫폼", "WordPress", [r"wp-content/"], None),
    ("플랫폼", "Next.js", [r"/_next/static/"], None),
    ("결제", "네이버페이", [r"pay\.naver\.com|naverpay"], None),
    ("결제", "토스페이먼츠", [r"js\.tosspayments\.com"], None),
    ("결제", "포트원(아임포트)", [r"cdn\.iamport\.kr|cdn\.portone\.io"], None),
    ("결제", "Stripe", [r"js\.stripe\.com"], None),
]

# 소셜·채널 링크: (이름, 정규식). 첫 그룹이 계정 식별자.
SOCIAL_PATTERNS = [
    ("Instagram", r"https?://(?:www\.)?instagram\.com/([A-Za-z0-9_.]{2,30})/?(?=[\"'?#\s<]|$)"),
    ("Facebook", r"https?://(?:www\.|m\.)?facebook\.com/(?!sharer|share|dialog|tr\b|plugins)([A-Za-z0-9_.\-]{2,60})/?(?=[\"'?#\s<]|$)"),
    ("YouTube", r"https?://(?:www\.)?youtube\.com/((?:@|channel/|c/|user/)[A-Za-z0-9_.\-]{2,60})"),
    ("TikTok", r"https?://(?:www\.)?tiktok\.com/(@[A-Za-z0-9_.]{2,30})"),
    ("X(Twitter)", r"https?://(?:www\.)?(?:twitter|x)\.com/(?!intent|share|home)([A-Za-z0-9_]{2,15})/?(?=[\"'?#\s<]|$)"),
    ("Threads", r"https?://(?:www\.)?threads\.(?:net|com)/(@[A-Za-z0-9_.]{2,30})"),
    ("LinkedIn", r"https?://(?:[a-z]{2,3}\.)?linkedin\.com/(company/[A-Za-z0-9_\-%]{2,80}|in/[A-Za-z0-9_\-%]{2,80})"),
    ("네이버 블로그", r"https?://(?:m\.)?blog\.naver\.com/([A-Za-z0-9_\-]{3,30})"),
    ("네이버 카페", r"https?://(?:m\.)?cafe\.naver\.com/([A-Za-z0-9_\-]{2,40})"),
    ("네이버 스마트스토어", r"https?://(?:m\.)?smartstore\.naver\.com/([A-Za-z0-9_\-]{2,40})"),
    ("카카오톡 채널", r"https?://pf\.kakao\.com/(_[A-Za-z0-9]{3,20})"),
    ("브런치", r"https?://brunch\.co\.kr/(@[A-Za-z0-9_\-]{2,40})"),
    ("Discord", r"https?://(?:www\.)?discord\.(?:gg|com/invite)/([A-Za-z0-9\-]{2,40})"),
    ("App Store", r"https?://apps\.apple\.com/[a-z]{2}/app/[^\"'\s<]*?(id\d{6,12})"),
    ("Google Play", r"https?://play\.google\.com/store/apps/details\?id=([A-Za-z0-9_.]{3,120})"),
    ("링크 허브", r"https?://(?:linktr\.ee|litt\.ly|inpk\.link|bio\.link)/([A-Za-z0-9_.\-]{2,40})"),
]

# 링크 허브 사이트 자체의 메뉴 경로 (계정이 아니다)
LINK_HUB_RESERVED = {"og", "s", "sticker", "privacy", "marketplace", "blog", "blogs", "tools", "features",
                     "link-in-bio", "solutions", "digital-business-cards", "help", "discover", "login", "register",
                     "templates", "pricing", "admin", "about", "terms", "careers", "creator", "signup"}
LINK_HUB_HOSTS = ("linktr.ee", "litt.ly", "inpk.link", "bio.link")
UTM_RE = re.compile(r"[?&](utm_(?:source|medium|campaign|content|term)=[^&\"'\s<]+)", re.I)
META_RE = re.compile(r"<meta\s+[^>]*(?:property|name)\s*=\s*[\"'](og:title|og:description|description|og:site_name)"
                     r"[\"'][^>]*content\s*=\s*[\"']([^\"']*)", re.I)
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)
SCRIPT_SRC_RE = re.compile(r"<script[^>]+src\s*=\s*[\"']([^\"']+)", re.I)
GTM_ID_RE = re.compile(r"\b(GTM-[A-Z0-9]{4,10})\b")
MAX_SCRIPT_BYTES = 6 * 1024 * 1024
CHARSET_RE = re.compile(rb"<meta[^>]+charset\s*=\s*[\"']?([\w\-]+)", re.I)


def fetch(url, timeout=20, limit=None):
    """(status, final_url, text). 실패하면 status 0과 오류 문자열. limit 바이트까지만 읽는다."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(limit) if limit else r.read()
            charset = r.headers.get_content_charset()
            return r.status, r.geturl(), decode(body, charset)
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except Exception as e:  # DNS, timeout, TLS
        return 0, url, str(e)


def decode(body, charset=None):
    """응답 헤더 → meta charset → UTF-8 → CP949 순서로 디코딩한다."""
    candidates = []
    if charset:
        candidates.append(charset)
    m = CHARSET_RE.search(body[:4096])
    if m:
        candidates.append(m.group(1).decode("ascii", "ignore"))
    candidates += ["utf-8", "cp949"]
    for enc in candidates:
        try:
            return body.decode(enc)
        except (LookupError, UnicodeDecodeError):
            continue
    return body.decode("utf-8", "replace")


def site_key(host):
    """등록 도메인 근사: shop.29cm.co.kr → 29cm.co.kr, cdn.example.com → example.com."""
    labels = (host or "").lower().split(".")
    if len(labels) >= 3 and len(labels[-1]) == 2 and labels[-2] in {"co", "or", "ne", "go", "ac", "com", "net", "org"}:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def first_party_scripts(page_url, html, limit=20):
    """페이지가 부르는 같은 사이트(서브도메인 포함)의 스크립트 URL. 외부 CDN 스크립트는 URL 자체로 이미 감지된다."""
    key = site_key(urllib.parse.urlparse(page_url).hostname)
    out = []
    for src in SCRIPT_SRC_RE.findall(html):
        url = urllib.parse.urljoin(page_url, src.replace("&amp;", "&"))
        if urllib.parse.urlparse(url).scheme not in ("http", "https"):
            continue
        if site_key(urllib.parse.urlparse(url).hostname) == key and url not in out:
            out.append(url)
    return out[:limit]


def detect_tools(text, source):
    """text에서 SIGNATURES를 찾는다. {이름: {category, ids, evidence, sources}}"""
    found = {}
    for category, name, patterns, id_re in SIGNATURES:
        hit = None
        for p in patterns:
            m = re.search(p, text, re.I)
            if m:
                hit = m
                break
        if not hit:
            continue
        ids = sorted(set(re.findall(id_re, text))) if id_re else []
        start = max(0, hit.start() - 40)
        evidence = re.sub(r"\s+", " ", text[start:hit.end() + 40]).strip()
        found[name] = {"category": category, "ids": ids, "evidence": evidence[:160], "sources": [source]}
    return found


def merge_tools(into, new):
    for name, info in new.items():
        if name not in into:
            into[name] = info
            continue
        cur = into[name]
        cur["ids"] = sorted(set(cur["ids"]) | set(info["ids"]))
        for s in info["sources"]:
            if s not in cur["sources"]:
                cur["sources"].append(s)
    return into


def extract_socials(text, page_host=""):
    """{채널: [식별자, ...]} 순서 유지, 중복 제거. JSON 속 이스케이프된 URL(https:\\/\\/)도 읽는다.
    링크 허브 페이지 자체를 읽을 때는 그 허브의 메뉴 링크를 계정으로 세지 않는다."""
    text = text.replace("\\/", "/").replace("\\u002F", "/")
    on_hub = any((page_host or "").endswith(h) for h in LINK_HUB_HOSTS)
    out = {}
    for name, pattern in SOCIAL_PATTERNS:
        for m in re.finditer(pattern, text, re.I):
            handle = m.group(1).rstrip("/")
            if name == "Instagram" and handle.lower() in {"p", "reel", "explore", "stories", "accounts"}:
                continue
            if name == "링크 허브" and (on_hub or handle.lower() in LINK_HUB_RESERVED):
                continue
            out.setdefault(name, [])
            if handle not in out[name]:
                out[name].append(handle)
    return out


def social_url(name, handle):
    base = {
        "Instagram": "https://www.instagram.com/{}/", "Facebook": "https://www.facebook.com/{}",
        "YouTube": "https://www.youtube.com/{}", "TikTok": "https://www.tiktok.com/{}",
        "X(Twitter)": "https://x.com/{}", "Threads": "https://www.threads.net/{}",
        "LinkedIn": "https://www.linkedin.com/{}", "네이버 블로그": "https://blog.naver.com/{}",
        "네이버 카페": "https://cafe.naver.com/{}", "네이버 스마트스토어": "https://smartstore.naver.com/{}",
        "카카오톡 채널": "https://pf.kakao.com/{}", "브런치": "https://brunch.co.kr/{}",
        "Discord": "https://discord.gg/{}", "Google Play": "https://play.google.com/store/apps/details?id={}",
        "링크 허브": "{}",
    }.get(name)
    if name == "App Store":
        return "https://apps.apple.com/app/{}".format(handle)
    return base.format(handle) if base else handle


def meta_library_url(query, country="KR", exact=False):
    """Meta 광고 라이브러리 키워드 검색 URL. exact면 따옴표로 묶어 정확히 일치하는 문구만 찾는다."""
    q = urllib.parse.quote(f'"{query}"' if exact else query)
    kind = "keyword_exact_phrase" if exact else "keyword_unordered"
    return ("https://www.facebook.com/ads/library/?active_status=all&ad_type=all"
            f"&country={country}&q={q}&search_type={kind}&media_type=all")


def ad_library_urls(brand, domain, country="KR"):
    """광고 라이브러리 첫 검색 URL (브랜드명과 웹사이트 주소). 결과는 로그인 없이 브라우저로 연다.

    다른 이름의 계정까지 따라가는 전체 광고 검색은 brand-ads-finder 스킬이 맡는다.
    """
    q = urllib.parse.quote(brand or domain)
    urls = {
        "Meta 광고 라이브러리 (키워드)": meta_library_url(brand or domain, country),
        "Meta 광고 라이브러리 (전 세계)": meta_library_url(brand or domain, "ALL"),
        "LinkedIn 광고 라이브러리": f"https://www.linkedin.com/ad-library/search?companyName={q}",
        "TikTok 광고 라이브러리 (EU 노출분)": f"https://library.tiktok.com/ads?region=all&adv_name={q}",
        "TikTok Creative Center 인기 광고": "https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en",
    }
    if domain:
        urls["Meta 광고 라이브러리 (웹사이트 주소)"] = meta_library_url(domain, country, exact=True)
    if domain:
        urls["Google 광고 투명성 센터 (도메인)"] = (
            f"https://adstransparency.google.com/?region={country}&domain={urllib.parse.quote(domain)}")
        urls["Google 광고 투명성 센터 (전 지역)"] = (
            f"https://adstransparency.google.com/?region=anywhere&domain={urllib.parse.quote(domain)}")
    return urls


def page_meta(html):
    meta = {}
    t = TITLE_RE.search(html)
    if t:
        meta["title"] = re.sub(r"\s+", " ", t.group(1)).strip()
    for key, value in META_RE.findall(html):
        meta.setdefault(key.lower(), value.strip())
    return meta


def analyze(pages, gtm_texts=None, brand="", country="KR", script_texts=None):
    """pages: [(url, html)], gtm_texts: {GTM-ID: js}, script_texts: {url: js}. 네트워크 없이 결과 dict를 만든다."""
    tools, socials, utms, metas = {}, {}, [], {}
    for url, html in pages:
        merge_tools(tools, detect_tools(html, url))
        for name, handles in extract_socials(html, urllib.parse.urlparse(url).hostname).items():
            for h in handles:
                socials.setdefault(name, [])
                if h not in socials[name]:
                    socials[name].append(h)
        for u in UTM_RE.findall(html):
            if u not in utms:
                utms.append(u)
        metas[url] = page_meta(html)
    for url, js in (script_texts or {}).items():
        merge_tools(tools, detect_tools(js, "스크립트 " + url.split("?")[0].rsplit("/", 1)[-1]))
    for gtm_id, js in (gtm_texts or {}).items():
        merge_tools(tools, detect_tools(js, f"GTM 컨테이너 {gtm_id}"))
    domain = urllib.parse.urlparse(pages[0][0]).hostname if pages else ""
    domain = (domain or "").removeprefix("www.")
    return {
        "domain": domain,
        "brand": brand,
        "pages": metas,
        "tools": tools,
        "socials": {k: [{"handle": h, "url": social_url(k, h)} for h in v] for k, v in socials.items()},
        "utm_params": utms[:40],
        "ad_libraries": ad_library_urls(brand, domain, country),
        "gtm_containers": sorted(gtm_texts or {}),
        "scripts_scanned": list(script_texts or {}),
    }


def to_markdown(result):
    lines = [f"# 마케팅 스택 감지: {result['brand'] or result['domain']}", ""]
    lines.append(f"- 도메인: {result['domain']}")
    for url, meta in result["pages"].items():
        title = meta.get("title") or meta.get("og:title") or "(제목 없음)"
        lines.append(f"- {url} — {title}")
        desc = meta.get("og:description") or meta.get("description")
        if desc:
            lines.append(f"  - 설명: {desc}")
    lines += ["", "## 감지된 도구", ""]
    if not result["tools"]:
        lines.append("감지된 도구 없음. JS로만 그려지는 사이트일 수 있다 → 브라우저 네트워크 요청으로 확인.")
    else:
        lines.append("| 분류 | 도구 | ID | 어디서 | 근거 |")
        lines.append("|---|---|---|---|---|")
        order = sorted(result["tools"].items(), key=lambda kv: (kv[1]["category"], kv[0]))
        for name, info in order:
            ev = info["evidence"].replace("|", "\\|")
            lines.append(f"| {info['category']} | {name} | {', '.join(info['ids']) or '-'} | "
                         f"{', '.join(info['sources'])} | `{ev}` |")
    lines += ["", "## 공식 채널 후보 (사이트에 걸린 링크)", ""]
    if not result["socials"]:
        lines.append("사이트에서 소셜 링크를 찾지 못했다. 검색으로 찾고, 공식 계정인지 확인한다.")
    for name, items in result["socials"].items():
        for item in items:
            lines.append(f"- {name}: {item['url']}")
    if result["utm_params"]:
        lines += ["", "## 사이트 안의 UTM 파라미터 (내부 캠페인 이름 힌트)", ""]
        lines += [f"- `{u}`" for u in result["utm_params"]]
    lines += ["", "## 광고 라이브러리 (브라우저로 연다)", ""]
    lines += [f"- {k}: {v}" for k, v in result["ad_libraries"].items()]
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--out", required=True)
    ap.add_argument("--extra", nargs="*", default=[], help="같이 읽을 페이지 (가격, 랜딩, 이벤트 페이지 등)")
    ap.add_argument("--brand", default="", help="광고 라이브러리 검색어 (기본: 도메인)")
    ap.add_argument("--country", default="KR", help="광고 라이브러리 국가 코드 (기본 KR)")
    ap.add_argument("--max-scripts", type=int, default=20, help="훑을 같은 사이트 스크립트 수 (0이면 끔)")
    ap.add_argument("--no-gtm", action="store_true", help="GTM 컨테이너를 받지 않는다")
    args = ap.parse_args(argv)

    os.makedirs(args.out, exist_ok=True)
    pages = []
    for url in [args.url] + args.extra:
        status, final, html = fetch(url)
        if status == 200 and html:
            pages.append((final, html))
            print(f"✓ 읽음 {final}")
        else:
            print(f"✗ 못 읽음 {url} (상태 {status}) → 브라우저로 확인", file=sys.stderr)
    if not pages:
        print("읽은 페이지가 없다. 브라우저 pane으로 열어 네트워크 요청을 확인한다.", file=sys.stderr)
        return 1

    script_texts = {}
    if args.max_scripts > 0:
        urls = []
        for page_url, html in pages:
            for u in first_party_scripts(page_url, html, args.max_scripts):
                if u not in urls:
                    urls.append(u)
        for u in urls[:args.max_scripts]:
            status, _, js = fetch(u, limit=MAX_SCRIPT_BYTES)
            if status == 200 and js:
                script_texts[u] = js
        print(f"✓ 같은 사이트 스크립트 {len(script_texts)}/{len(urls[:args.max_scripts])}개 훑음")

    gtm_texts = {}
    if not args.no_gtm:
        texts = [html for _, html in pages] + list(script_texts.values())
        ids = sorted({i for t in texts for i in GTM_ID_RE.findall(t)})
        for gid in ids[:5]:
            status, _, js = fetch(f"https://www.googletagmanager.com/gtm.js?id={gid}")
            if status == 200 and js:
                gtm_texts[gid] = js
                print(f"✓ GTM 컨테이너 {gid} ({len(js) // 1024}KB)")
            else:
                print(f"✗ GTM 컨테이너 {gid} 못 받음 (상태 {status})", file=sys.stderr)

    result = analyze(pages, gtm_texts, brand=args.brand, country=args.country, script_texts=script_texts)
    with open(os.path.join(args.out, "stack.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.out, "stack.md"), "w", encoding="utf-8") as f:
        f.write(to_markdown(result))
    print(f"도구 {len(result['tools'])}개, 채널 {sum(len(v) for v in result['socials'].values())}개 → "
          f"{os.path.join(args.out, 'stack.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
