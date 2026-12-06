# 홈페이지 제작 스킬 가이드북

랜딩페이지를 새로 디자인할 때, 만들기 전에 실제 사이트 레퍼런스를 먼저 보여 주고 방향을 고르게 한 뒤, 고른 방향으로 다시 만들어 검사하고 Vercel에 배포하는 스킬(landing-redesign)입니다. Claude Code와 Codex에서 똑같이 쓸 수 있고, 스킬 파일 전체가 이 PDF 안에 들어 있어 PDF 하나로 설치부터 배포까지 할 수 있습니다. 버전 1.2.0. 확인한 환경: macOS, Claude Code, Codex CLI 0.154, Node.js 24, Google Chrome.

## 0. 빠른 시작

1. 공통 프로그램을 설치합니다 (2장).
2. 이 PDF에 들어 있는 스킬을 꺼내 설치합니다. Claude Code나 Codex에게 맡겨도 됩니다 (3장).
3. 쓰는 에이전트에 맞춰 A1 Gallery와 검사 도구를 연결합니다 (4장).
4. 랜딩페이지 폴더에서 에이전트를 열고 "이 랜딩페이지 디자인 새로 하자. 괜찮아 보이는 후보 찾아줘"라고 말합니다 (5장).
5. 다 되면 "배포해줘"라고 하고(7장), 신청을 실제로 받으려면 구글 시트를 연결합니다(8장).

## 1. 이 스킬이 하는 일

| 단계 | 하는 일 | 결과물 |
| --- | --- | --- |
| 0. 사실 고정 | 지금 페이지와 PRODUCT.md를 읽고 날짜, 가격, 정원, 성과 수치, 신청서 항목을 그대로 가져갑니다 | 바뀌지 않는 사실 목록 |
| 1. 레퍼런스 수집 | A1 Gallery에서 실제 사이트 12~16곳, 21st에서 섹션 컴포넌트를 찾습니다 | 후보 전체 보드 |
| 2. 방향 3개 | 사이트를 렌더링하고 색과 글꼴을 측정해 이름 붙인 방향 3개로 묶습니다 | 방향별 비교 보드 3장 |
| 3. 선택 | 방향마다 핵심, 참고, 다른 점, 위험을 정리하고 하나를 추천한 뒤 고르게 합니다 | 사용자의 선택 |
| 4. 제작 | 이전 버전을 백업하고, 고른 방향으로 단일 HTML 페이지를 다시 만듭니다 | index.html, index-buildN.html |
| 5. 검사 | 1440, 768, 390px에서 렌더링해 검사하고 고칩니다. 신청서 동작과 콘솔 오류도 확인합니다 | 검사 스크린샷, 수정 |
| 6. 기록 | 고른 방향과 이유, 색, 글꼴을 프로젝트에 남깁니다 | style-lock.md, decisions.log, README |
| 7. 배포 | 요청할 때만 Vercel에 배포하고 공개 주소를 확인합니다 | 배포 URL |
| 8. 문구 수정 | 문구를 바꾸면 다시 배포하고 새 문장이 공개 주소에 나오는지 확인합니다 | 갱신된 페이지 |

이런 말로 시작합니다. Codex에서는 스킬 이름을 넣어 말하는 편이 확실합니다(9장 참고).

- "이 랜딩페이지 디자인 새로 하자. 괜찮아 보이는 후보 찾아줘"
- "landing-redesign 스킬로 레퍼런스 찾아서 방향 몇 개 보여줘"
- "이 페이지 다른 느낌으로 바꾸고 배포까지 해줘"
- 배포 뒤: "첫 문장 이걸로 바꿔줘", "다시 배포해줘"

방향을 고르기 전에는 만들지 않고, 배포는 요청이 있을 때만 합니다. 신청서를 구글 시트에 연결하는 일은 스킬이 대신하지 않습니다. 8장 순서대로 직접 한 번 연결하면 됩니다.

## 2. 준비물

### 2-1. 공통 프로그램

| 준비물 | 쓰는 곳 | 설치 | 확인 |
| --- | --- | --- | --- |
| Node.js 22 이상 | 브라우저 스크립트, 검사, 렌더링 | nodejs.org 또는 mise | `node --version` |
| Python 3 + Pillow | 보드 만들기, 배포 확인, 테스트 | `pip install pillow` | `python3 -c "import PIL"` |
| Google Chrome | 스크린샷, 검사, 글꼴 비교 | 일반 설치 | 앱 폴더에 있으면 됨 |
| 21st CLI | 섹션 컴포넌트 찾기 (선택) | 4-1 | `21st usage` |
| Vercel CLI | 배포 | 4-1 | `vercel whoami` |

### 2-2. 에이전트 (둘 중 하나, 또는 둘 다)

| 에이전트 | 설치 | 확인 |
| --- | --- | --- |
| Claude Code | claude.com/claude-code 안내대로 설치 | `claude --version` |
| Codex CLI | `npm i -g @openai/codex` | `codex --version` |

에이전트마다 따로 연결하는 도구가 있습니다. A1 Gallery, Image Deep Research, 검사용 디자인 스킬 두 개(taste-skill, tastemaker)입니다. 4-2(Claude Code)와 4-3(Codex)에 나눠 적었습니다. 이 중 하나가 없어도 스킬은 대안으로 진행합니다. 예를 들어 Image Deep Research가 없으면 스킬에 들어 있는 `browser.mjs`로 렌더링하고, A1이 없으면 디자인 갤러리에서 사이트를 직접 고릅니다.

### 2-3. 계정

| 서비스 | 쓰는 곳 | 필요한 때 | 만드는 법 |
| --- | --- | --- | --- |
| Claude 또는 ChatGPT | Claude Code 또는 Codex 사용 | 항상 | 에이전트를 처음 실행할 때 로그인 |
| A1 Gallery | 레퍼런스 사이트 찾기 | 권장 (없으면 직접 고른 사이트로 대신) | 4-2 또는 4-3에서 연결할 때 로그인하거나 가입 |
| 21st | 섹션 컴포넌트 찾기 | 선택 | `21st login`이 브라우저를 열면 가입하거나 로그인. 무료 플랜으로 충분 |
| Vercel | 배포 | 배포할 때 | vercel.com에서 가입한 뒤 `vercel login` |
| Google | 신청을 시트로 받기 | 실제로 신청을 받을 때 | 평소 쓰는 구글 계정 |

### 2-4. 운영체제

macOS에서 확인했습니다. Windows나 Linux에서는 세 가지를 직접 맞춰야 할 수 있습니다.

- **보드의 한글 글꼴:** macOS의 Apple SD Gothic Neo를 씁니다. 다른 운영체제에서는 `BOARD_FONT=/경로/한글글꼴.ttc`로 지정합니다(예: Noto Sans CJK).
- **Chrome 경로:** 다른 위치에 있으면 `CHROME_BIN`에 실행 파일 경로를 넣습니다(사이트 렌더링을 Image Deep Research로 할 때는 `IDR_BROWSER`도).
- **로컬 검사 스크립트:** `inspect_local.sh`는 bash로 돌아갑니다. Windows에서는 WSL이나 Git Bash에서 실행합니다.

## 3. PDF에서 스킬 설치하기

이 PDF에는 스킬 폴더 전체가 `landing-redesign.zip` 첨부 파일로 들어 있고, 같은 내용이 부록 A에 글로도 실려 있습니다.

<!-- zip-info -->
- 첨부 파일: `landing-redesign.zip` (34KB, 파일 14개)
- SHA-256: `04a7d7b490184603421bbbc1eab0374fef4f9b29b36b135846118c5a6b31f02a`
<!-- /zip-info -->

### 3-1. 에이전트에게 맡기기

PDF를 작업 폴더에 두고, Claude Code나 Codex를 그 폴더에서 연 뒤 이렇게 말합니다. 에이전트가 홈 폴더에 파일을 쓰는 권한을 물으면 허용합니다.

> 이 폴더의 "홈페이지 제작 스킬 가이드북.pdf" 3-2장대로, PDF에 첨부된 landing-redesign.zip을 꺼내서 SHA-256을 확인하고 landing-redesign 스킬로 설치해줘. 너(Claude Code 또는 Codex)가 읽는 스킬 폴더에 설치하고, 끝나면 테스트를 돌려 결과를 알려줘.

### 3-2. 직접 설치하기

**가. 첨부 파일 꺼내기.** 아래 Python 코드는 추가 설치 없이 어느 컴퓨터에서나 돌아갑니다. `extract.py`로 저장한 뒤 PDF 경로를 주고 실행합니다.

```python
import re, sys, zlib

pdf = open(sys.argv[1], "rb").read()
for m in re.finditer(rb"stream\r?\n", pdf):
    body = pdf[m.end():pdf.find(b"endstream", m.end())].rstrip(b"\r\n")
    try:
        data = body if body[:4] == b"PK\x03\x04" else zlib.decompressobj().decompress(body)
    except zlib.error:
        continue
    if data[:4] == b"PK\x03\x04":
        open("landing-redesign.zip", "wb").write(data)
        print("저장: landing-redesign.zip")
        break
else:
    print("첨부 파일을 찾지 못했습니다")
```

```bash
python3 extract.py "홈페이지 제작 스킬 가이드북.pdf"
```

poppler가 있으면 `pdfdetach -saveall "홈페이지 제작 스킬 가이드북.pdf"`로도 꺼낼 수 있습니다.

**나. 파일 확인.** 출력이 3장 맨 위의 SHA-256과 같아야 합니다.

```bash
shasum -a 256 landing-redesign.zip      # Linux: sha256sum landing-redesign.zip
```

**다. 설치 위치에 풀기.** 쓰는 에이전트에 맞춰 고릅니다. 둘 다 쓰면 두 줄 모두 실행합니다.

```bash
python3 -m zipfile -e landing-redesign.zip ~/.claude/skills/    # Claude Code
python3 -m zipfile -e landing-redesign.zip ~/.codex/skills/     # Codex
```

zip 안에 `landing-redesign/` 폴더가 들어 있어서, 위 명령이 `~/.claude/skills/landing-redesign`, `~/.codex/skills/landing-redesign`을 만듭니다. Codex는 `~/.agents/skills`도 읽으므로 그곳에 풀어도 됩니다.

**라. 테스트.**

```bash
python3 -m unittest discover -s ~/.claude/skills/landing-redesign/tests    # Codex라면 ~/.codex/skills/...
```

테스트 11개가 통과하면 됩니다. Chrome이 없으면 브라우저 테스트 2개는 건너뜁니다.

### 3-3. 첨부 파일을 꺼낼 수 없을 때

부록 A에 스킬 파일이 경로별로 모두 실려 있습니다. 각 파일을 제목에 적힌 경로(`landing-redesign/…`) 그대로 저장한 뒤 3-2의 다와 라를 따릅니다. PDF에서 글자를 복사하면 들여쓰기 칸 수와 접힌 긴 줄이 원본과 달라질 수 있습니다. 그래서 이 방법은 첨부 파일을 꺼낼 수 없을 때만 쓰고, 에이전트에게 "부록 A의 파일들을 원래 들여쓰기대로 되살려 저장해줘"라고 맡긴 뒤 테스트 11개가 통과하는지로 확인합니다.

### 3-4. GitHub에서 받을 때

dodo-skills 레포에 `landing-redesign` 폴더가 올라가 있으면 이렇게도 설치할 수 있습니다.

```bash
git clone https://github.com/callmejustdodo/dodo-skills.git && cd dodo-skills && ./link.sh landing-redesign
npx skills add callmejustdodo/dodo-skills --skill landing-redesign    # 또는 이 한 줄
```

## 4. 도구 연결

### 4-1. 공통

```bash
pip install pillow
npm i -g vercel && vercel login && vercel whoami
npm i -g @21st-dev/cli && 21st login      # 선택
```

`vercel whoami`에 나오는 계정(팀)으로 배포됩니다. 팀이 여러 개라면 배포 전에 원하는 팀이 맞는지 확인합니다. 21st 무료 플랜은 컴포넌트 코드 받기(`21st get`)가 하루 2번이고 AI 생성은 꺼져 있는데, 이 스킬은 검색과 미리보기만 쓰므로 충분합니다.

### 4-2. Claude Code

```bash
claude plugin install a1-gallery@anthropic-plugin-directory
claude plugin install image-deep-research@anthropic-plugin-directory
npx skills add leonxlnx/taste-skill -g -a claude-code -y
npx skills add codeswithroh/tastemaker -g -a claude-code -y
```

`anthropic-plugin-directory`는 Claude Code에 기본으로 들어 있는 마켓플레이스입니다. 설치한 뒤 Claude Code에서 `/reload-plugins`를 실행하거나 새 세션을 엽니다. A1이 로그인을 요구하면 `/mcp`에서 A1을 골라 인증합니다. claude.ai에서 켜 둔 플러그인은 Claude Code에 자동으로 깔리지 않으니 여기서 따로 설치합니다.

### 4-3. Codex

```bash
codex mcp add a1 --url https://www.a1.gallery/api/mcp
codex mcp login a1                                     # 브라우저에서 A1 로그인
codex plugin marketplace add ridelink0/image-deep-research
codex plugin add image-deep-research@image-deep-research
npx skills add leonxlnx/taste-skill -g -a codex -y
npx skills add codeswithroh/tastemaker -g -a codex -y
```

A1은 Codex에 MCP 서버(`a1`)로 붙습니다. Image Deep Research는 `npx skills add ridelink0/image-deep-research`로 스킬만 설치해도 됩니다. taste-skill은 `design-taste-frontend`라는 이름으로 설치되고, 검사 스크립트 `inspect.mjs`가 여기에 들어 있습니다. tastemaker에는 `check_contrast.py`, `anti_slop_scan.py`, `audit_motion.py`가 들어 있습니다.

### 4-4. 설치 확인

터미널에서 스킬이 쓰는 것과 같은 확인을 합니다. Claude Code와 Codex 어느 쪽에 설치했든 스킬 폴더를 찾습니다.

```bash
for d in ~/.claude/skills ~/.codex/skills ~/.agents/skills; do
  [ -f "$d/landing-redesign/SKILL.md" ] && { SKILL_DIR="$(cd "$d/landing-redesign" && pwd -P)"; break; }
done
echo "SKILL_DIR=$SKILL_DIR"
which node python3 vercel; node --version
python3 -m unittest discover -s "$SKILL_DIR/tests"
```

마지막으로 에이전트가 스킬을 보는지 확인합니다.

- Claude Code: 새 세션에서 "landing-redesign 스킬 있어?"라고 묻습니다.
- Codex: 아래 명령이 `YES`와 폴더 경로를 답하면 됩니다.

```bash
codex exec --skip-git-repo-check -s read-only "Is a skill named landing-redesign available to you? Answer YES or NO and the folder path."
```

## 5. 쓰는 법

### 프로젝트 폴더

에이전트를 랜딩페이지 폴더에서 열고 시작합니다. 스킬은 이런 모양의 정적 페이지 폴더를 기준으로 움직입니다.

```text
my-landing/
├── index.html              지금 페이지 (다시 만들 대상)
├── PRODUCT.md              사실: 일정, 가격, 정원, 담당자, 성과와 출처
├── design/assets/          이미지, 로고, 스크립트
├── .redesign/              레퍼런스 렌더링, 보드 (스킬이 만듦, 배포 제외)
├── .taste-skill/           검사 결과 스크린샷 (배포 제외)
├── index-build1.html       다시 만들기 전 버전 백업 (배포 제외)
└── .vercelignore           배포에서 뺄 작업 파일 목록
```

PRODUCT.md가 없으면 스킬이 필요한 사실을 물어봅니다. 후기, 고객 로고, 수치는 만들어 넣지 않습니다. 아직 페이지가 없으면 빈 폴더와 PRODUCT.md만 있어도 됩니다.

### 대화 흐름

1. "이 랜딩페이지 디자인 새로 하자. 괜찮아 보이는 후보 찾아줘"
2. 스킬이 방향 보드 3장을 만들고, 방향마다 핵심과 위험을 설명한 뒤 하나를 추천하며 고르게 합니다. Claude Code에서는 보드가 화면에 바로 뜨고 선택지 버튼이 나옵니다. Codex에서는 보드 파일 경로를 알려 주고 A, B, C 중 고르라고 묻습니다.
3. 하나를 고르면 이전 버전을 백업하고 다시 만든 뒤, 세 가지 폭에서 검사하고 고칩니다.
4. "배포해줘"라고 하면 Vercel에 올리고 공개 주소에서 문장과 이미지를 확인합니다.
5. "첫 문장 너무 길어" 또는 "이걸로 바꿔줘: …"라고 하면 고치고 다시 배포합니다.

## 6. 함께 들어 있는 스크립트

스킬이 알아서 부르지만 직접 써도 됩니다. `$SKILL_DIR`는 4-4에서 구한 경로입니다.

**브라우저** — 설치된 Chrome을 직접 띄워 스크린샷, 측정, 동작 확인을 합니다. Claude Code와 Codex 어디서나 같습니다.

```bash
node "$SKILL_DIR/scripts/browser.mjs" shot https://example.com --out shots/example.png --scroll 0,900
node "$SKILL_DIR/scripts/browser.mjs" measure https://example.com
node "$SKILL_DIR/scripts/browser.mjs" eval "file://$PWD/index.html" --width 390 --height 844 \
  --js "document.querySelector('form').requestSubmit(); return document.title"
```

`shot`은 스크롤 위치마다 한 장씩(`example-y0.png`, `example-y900.png`) 저장하고, `--clip x,y,w,h`로 일부만 자릅니다. `measure`는 제목과 본문 글꼴, 화면 면적 기준 바탕색을 알려 줍니다. `eval`은 코드 결과와 함께 콘솔 오류를 보고하고, 오류가 있으면 실패로 끝납니다.

**방향별 비교 보드** — 보드 정의 JSON에서 방향마다 이미지 한 장을 만듭니다. 이미지가 없으면 회색 칸으로 두고 경고만 냅니다.

```bash
python3 "$SKILL_DIR/scripts/make_boards.py" .redesign/boards.json --out-dir .redesign/boards
```

**제목 글꼴 비교** — 실제 제목 문장을 후보 글꼴로 나란히 렌더링합니다. `|`는 줄바꿈입니다.

```bash
python3 "$SKILL_DIR/scripts/font_compare.py" --text "첫째 줄 제목,|둘째 줄 제목" \
  --fonts "Hahmlet:300,Noto Serif KR:300,Gowun Batang:400" \
  --bg "#07080c" --fg "#f3f4f7" --accent "#7c88ff" --accent-line 2 --out .redesign/fonts.png
```

**로컬 검사** — 폴더를 잠깐 로컬 서버로 띄워 1440, 768, 390px에서 검사하고 서버를 끕니다. 포트가 쓰이고 있으면 세 번째 인자로 다른 포트를 줍니다.

```bash
bash "$SKILL_DIR/scripts/inspect_local.sh" ~/my-landing ~/my-landing/.taste-skill/r1
```

**배포 확인** — 공개 주소를 캐시를 피해 받아, 문장이 있는지, 이미지가 200인지, 빼야 할 파일이 404인지 봅니다. 배포 직후 이전 버전이 보이면 몇 번 다시 확인합니다.

```bash
python3 "$SKILL_DIR/scripts/verify_deploy.py" https://my-landing.vercel.app \
  --expect "첫 화면에 있어야 하는 문장" --ok design/assets/img/hero.webp --absent index-build1.html PRODUCT.md
```

## 7. 배포

```bash
cp "$SKILL_DIR/assets/vercelignore.txt" .vercelignore
vercel deploy --prod --yes --cwd ~/my-landing
```

- `.vercelignore` 기본값은 `.redesign`, `.taste-skill`, `.tastemaker`, `.21st`, `assets/generated`, `index-build*.html`, `PRODUCT.md`, `README.md`, `apps-script.gs` 등 작업 파일을 뺍니다. 프로젝트마다 더 뺄 파일이 있으면 추가합니다.
- 프로덕션 주소(`<프로젝트>.vercel.app`)는 누구나 볼 수 있습니다. 배포마다 생기는 개별 주소(`<프로젝트>-<해시>-<팀>.vercel.app`)는 Vercel 로그인이 있어야 열립니다.
- 배포 직후 몇 초 동안 프로덕션 주소가 이전 배포를 보여 줄 수 있습니다. `verify_deploy.py`가 기다렸다가 다시 확인합니다.
- 자기 도메인을 붙이려면 Vercel 대시보드의 프로젝트 설정 → Domains에서 추가합니다.

## 8. 신청을 구글 시트로 받기

페이지의 신청서는 `index.html` 맨 아래 스크립트의 `WAITLIST_ENDPOINT`로 보냅니다. 이 값이 비어 있으면 데모 모드라서, 신청 완료 문구는 나오지만 아무 데도 저장되지 않습니다. 아래 순서로 한 번 연결하면 신청이 시트에 한 줄씩 쌓입니다.

1. 구글 시트를 새로 만듭니다.
2. 시트 메뉴에서 [확장 프로그램] → [Apps Script]를 엽니다.
3. 편집기의 내용을 모두 지우고, 스킬 폴더의 `assets/apps-script.gs`(부록 A에 전체 코드) 내용을 붙여 넣은 뒤 저장합니다.
4. [배포] → [새 배포]에서 유형 "웹 앱"을 고르고, 실행 계정 "나", 액세스 권한 "모든 사용자"로 배포합니다. 처음 배포할 때 구글이 권한 승인을 묻습니다. 본인이 만든 스크립트이므로 [고급] → [(프로젝트 이름)(으)로 이동]을 눌러 승인합니다.
5. 받은 웹 앱 URL(`https://script.google.com/macros/s/…/exec`)을 `index.html`의 `WAITLIST_ENDPOINT = ''` 따옴표 안에 넣습니다. 에이전트에게 URL을 주고 "시트 연결해줘"라고 해도 됩니다.
6. 다시 배포한 뒤, 공개 페이지에서 직접 한 번 신청해 시트에 `대기명단` 탭과 줄이 생기는지 확인합니다.

알아 둘 점:

- 브라우저는 `no-cors`로 보내기 때문에 페이지는 저장에 성공했는지 알 수 없고, 항상 완료 문구를 보여 줍니다. 처음 연결했을 때와 신청서를 바꿨을 때는 꼭 시트를 직접 확인합니다.
- 성함, 연락처, 동의가 없으면 스크립트가 저장하지 않습니다. 값이 `=`, `+`, `-`, `@`로 시작하면 시트 수식으로 실행되지 않게 앞에 `'`를 붙이고, 500자에서 자릅니다.
- 신청서 항목을 바꾸면 스크립트의 `FIELDS`와 `HEADERS`도 같은 순서로 고칩니다. 스크립트를 고친 뒤에는 [배포] → [배포 관리]에서 기존 배포를 새 버전으로 바꿔야 반영됩니다. 새 배포를 만들면 URL이 바뀌니 그때는 5번을 다시 합니다.

## 9. 자주 막히는 곳

| 증상 | 원인과 해결 |
| --- | --- |
| Claude Code에서 스킬이 안 켜짐 | 새 세션을 엽니다. `ls ~/.claude/skills/landing-redesign/SKILL.md`로 위치를 확인합니다 |
| Codex에서 스킬이 안 켜짐 | 스킬이 많으면 Codex가 설명을 빼고 이름만 넘깁니다. "landing-redesign 스킬로 …"처럼 이름을 넣어 말합니다 |
| Codex가 모델을 지원하지 않는다고 함 | ChatGPT 계정에서 기본 모델이 막힌 경우입니다. `codex -m <다른 모델>`로 엽니다 (예: `-m gpt-6-astra`) |
| A1 도구가 안 보임 | Claude Code: 플러그인 설치 뒤 `/reload-plugins` 또는 새 세션, `/mcp`에서 인증. Codex: `codex mcp list`에 `a1`이 있는지, `codex mcp login a1`을 했는지 확인 |
| 레퍼런스 렌더링이 쿠키 창이나 빈 화면 | 그 사이트는 A1 스크린샷으로 대신합니다 |
| 21st 미리보기 캡처가 흐림 | 애니메이션 중간에 찍힌 것. 보드의 작은 칸으로는 괜찮습니다 |
| 보드의 한글이 네모로 나옴 | `BOARD_FONT=/경로/한글글꼴.ttc`로 글꼴을 지정합니다 |
| 스크린샷이나 글꼴 비교가 실패 | Chrome 경로(`CHROME_BIN`)와 인터넷 연결(Google Fonts)을 확인합니다 |
| 검사에서 FAIL이 남음 | 스킬의 `references/inspector.md`에 고칠 것과 남겨도 되는 것(방향의 핵심인 그라데이션, 모바일 하단 고정 버튼 등)이 정리돼 있습니다 |
| 동의 체크박스가 깨짐 | 입력칸 CSS가 체크박스까지 잡은 것. 텍스트 입력칸에만 적용되게 선택자를 좁힙니다 |
| 배포했는데 예전 문장이 보임 | 몇 초 뒤 다시 확인. 계속되면 `vercel curl / --deployment <배포 주소>`로 새 배포 내용을 직접 봅니다 |
| 신청해도 시트에 안 쌓임 | `WAITLIST_ENDPOINT`가 비어 있으면 데모 모드입니다. 비어 있지 않다면 웹 앱 액세스가 "모든 사용자"인지 확인합니다 |
| 스크립트를 고쳤는데 그대로임 | Apps Script는 [배포 관리]에서 새 버전으로 바꿔야 반영됩니다 |
| `codex exec`가 멈춤 | 프롬프트를 표준 입력으로 넘기지 않아서입니다. 명령 끝에 `- < prompt.txt`를 붙이거나 `< /dev/null`을 붙입니다 |

## 부록 A. 스킬 파일 전체

첨부 파일 `landing-redesign.zip`과 같은 내용입니다. 제목의 경로 그대로 저장하면 스킬 폴더가 됩니다.
