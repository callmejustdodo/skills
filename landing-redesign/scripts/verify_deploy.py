#!/usr/bin/env python3
"""배포된 주소가 새 버전을 내보내는지 확인한다.

    python3 verify_deploy.py https://my-landing.vercel.app \
        --expect "우리 회사를 위한 맞춤 에이전트 팀을" \
        --ok design/assets/img/hero-photo.webp --absent index-build3.html PRODUCT.md

- --expect: 첫 페이지 HTML에 있어야 하는 문장(여러 개 가능). 캐시를 피하려고 매번 ?v=<시각>을 붙여 받는다.
- --ok: 200이어야 하는 경로. --absent: 404여야 하는 경로(.vercelignore로 뺀 작업 파일).
- 배포 직후에는 프로덕션 별칭이 몇 초 동안 이전 배포를 가리킬 수 있어 --retries 번 다시 확인한다.
끝나면 통과/실패를 한 줄씩 출력하고, 하나라도 실패하면 종료 코드 1.
"""
import argparse
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "landing-redesign-verify/1.0"


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except (urllib.error.URLError, TimeoutError) as e:
        return None, str(e).encode()


def bust(url):
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}v={int(time.time() * 1000)}"


def check_page(base, expects):
    status, body = fetch(bust(base))
    text = body.decode("utf-8", "replace")
    missing = [e for e in expects if e not in text]
    return status, missing


def main(argv=None):
    ap = argparse.ArgumentParser(description="배포 확인")
    ap.add_argument("url")
    ap.add_argument("--expect", nargs="*", default=[])
    ap.add_argument("--ok", nargs="*", default=[])
    ap.add_argument("--absent", nargs="*", default=[])
    ap.add_argument("--retries", type=int, default=6)
    ap.add_argument("--wait", type=float, default=5.0)
    args = ap.parse_args(argv)

    base = args.url.rstrip("/") + "/"
    failures = 0

    for attempt in range(args.retries + 1):
        status, missing = check_page(base, args.expect)
        if status == 200 and not missing:
            break
        if attempt < args.retries:
            why = f"상태 {status}" if status != 200 else f"아직 이전 문장 ({len(missing)}개 없음)"
            print(f"대기: {why}, {args.wait:.0f}초 뒤 다시 확인 ({attempt + 1}/{args.retries})")
            time.sleep(args.wait)
    if status == 200:
        print(f"통과: 페이지 200 {base}")
    else:
        failures += 1
        print(f"실패: 페이지 상태 {status} {base}")
    for e in args.expect:
        if e in missing:
            failures += 1
            print(f"실패: 문장 없음 → {e}")
        else:
            print(f"통과: 문장 있음 → {e}")

    for path in args.ok:
        st, _ = fetch(urllib.parse.urljoin(base, path.lstrip("/")))
        good = st == 200
        failures += not good
        print(f"{'통과' if good else '실패'}: {st} {path}")
    for path in args.absent:
        st, _ = fetch(urllib.parse.urljoin(base, path.lstrip("/")))
        good = st == 404
        failures += not good
        print(f"{'통과' if good else '실패'}: {st} {path} (올라가지 않아야 함)")

    print("결과: 모두 통과" if not failures else f"결과: 실패 {failures}건")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
