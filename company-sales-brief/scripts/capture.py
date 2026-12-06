"""헤드리스 Chrome으로 페이지 첫 화면 스크린샷을 찍는다.

    python3 capture.py --out <DIR> home=https://example.com menu=https://example.com/19 [...]
        [--width 1280] [--height 860] [--wait-ms 6000] [--timeout 45]

롱폴링·채팅 위젯이 있는 페이지는 Chrome이 PNG를 쓴 뒤에도 종료되지 않을 때가 있다.
그래서 페이지마다 시간 제한을 두고, 제한을 넘기면 프로세스 그룹을 종료한 뒤 PNG가
생겼는지만 확인한다. 첫 화면(viewport)만 찍힌다. 스크롤 아래 섹션이나 숫자가 올라가는
카운터는 브라우저 패널에서 직접 확인할 것.
"""
import argparse
import os
import shutil
import signal
import subprocess
import sys

CANDIDATES = [
    os.environ.get("CHROME_BIN", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
]


def chrome_bin():
    for c in CANDIDATES:
        if c and os.path.exists(c):
            return c
    sys.exit("Chrome을 못 찾았어요. CHROME_BIN 환경변수로 경로를 지정하세요.")


def run_chrome(args, timeout):
    """Chrome을 실행하고 timeout이 지나면 프로세스 그룹째 종료한다. 정상 종료면 True."""
    proc = subprocess.Popen([chrome_bin(), *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            start_new_session=True)
    try:
        proc.wait(timeout=timeout)
        return True
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.wait()
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("targets", nargs="+", help="name=url")
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=860)
    ap.add_argument("--wait-ms", type=int, default=6000)
    ap.add_argument("--timeout", type=int, default=45)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    failed = 0
    for t in a.targets:
        if "=" not in t:
            sys.exit(f"name=url 형식이어야 해요: {t}")
        name, url = t.split("=", 1)
        path = os.path.join(os.path.abspath(a.out), f"{name}.png")
        if os.path.exists(path):
            os.remove(path)
        clean = run_chrome(["--headless=new", "--disable-gpu", "--hide-scrollbars",
                            f"--window-size={a.width},{a.height}", f"--virtual-time-budget={a.wait_ms}",
                            f"--screenshot={path}", url], a.timeout)
        if os.path.exists(path) and os.path.getsize(path) > 0:
            note = "" if clean else " (시간 초과로 Chrome 강제 종료, PNG는 저장됨)"
            print(f"  저장 {name}.png ← {url}{note}")
        else:
            failed += 1
            print(f"  실패 {name} ← {url}")
    print(f"완료: {len(a.targets) - failed}/{len(a.targets)}장 → {a.out}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
