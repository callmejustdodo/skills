# Dodo’s Skills

Reusable AI agent skills for Claude Code and other coding agents. Includes a meeting follow-up email drafter, a voice memo → Notion pipeline, a macOS performance doctor, a product planning interviewer, a Slack-approved card-news publisher for Instagram and Threads, a Korean e-tax-invoice issuer, a client-call debrief that finds a client's hurdles and plans follow-ups, a landing-page redesigner that shows reference-based directions before building and deploys the result, a repo-conventions setup that gives a repository its agent rules, pull request and issue templates, and a docs link check, a design-patterns guide that decides when agent-written code or an agent team needs a pattern and when it does not, a skill-refactoring reviewer that applies the same rules to a skill's own folder, a marketing-book router that bundles seven book methods and runs the right ones on one offer or page, a GTM teardown that reverse-engineers how a brand marketed itself from its channels, ad libraries and where it went viral, a Reels safe-zone checker that finds text hidden behind Instagram's buttons and caption, a bilingual captioner that puts English under Korean captions, and an ntfy push notification for when Claude Code finishes.

[![skills.sh](https://skills.sh/b/callmejustdodo/skills)](https://skills.sh/callmejustdodo/skills)

## Install

```bash
npx skills add callmejustdodo/skills
```

Or install a single skill:

```bash
npx skills add callmejustdodo/skills --skill followup-mail
npx skills add callmejustdodo/skills --skill voice-memo-2-meeting-note
npx skills add callmejustdodo/skills --skill mac-lag-doctor
npx skills add callmejustdodo/skills --skill product-planning
npx skills add callmejustdodo/skills --skill card-news-publish
npx skills add callmejustdodo/skills --skill korean-tax-invoice
npx skills add callmejustdodo/skills --skill ntfy-done-hook
npx skills add callmejustdodo/skills --skill client-call-debrief
npx skills add callmejustdodo/skills --skill landing-redesign
npx skills add callmejustdodo/skills --skill company-sales-brief
npx skills add callmejustdodo/skills --skill repo-conventions
npx skills add callmejustdodo/skills --skill korean-design
npx skills add callmejustdodo/skills --skill design-patterns
npx skills add callmejustdodo/skills --skill skill-refactoring
npx skills add callmejustdodo/skills --skill marketing-books
npx skills add callmejustdodo/skills --skill gtm-reverse-engineering
npx skills add callmejustdodo/skills --skill brand-ads-finder
npx skills add callmejustdodo/skills --skill reels-safe-zone
npx skills add callmejustdodo/skills --skill bilingual-captions
```

## Skills

| Skill | What it does |
|-------|--------------|
| [`followup-mail`](./followup-mail) | Drafts a Korean meeting follow-up email and saves it as a Gmail draft (never sends). |
| [`voice-memo-2-meeting-note`](./voice-memo-2-meeting-note) | Transcribes audio (ElevenLabs Scribe v2), summarizes, and creates a Notion page. |
| [`mac-lag-doctor`](./mac-lag-doctor) | Diagnoses macOS lag with evidence — A/B-tests every suspect before blaming it. |
| [`product-planning`](./product-planning) | Interviews you, writes planning documents, gets mockup approval, and produces an AI implementation plan. |
| [`card-news-publish`](./card-news-publish) | Sends a Figma card-news deck to Slack for approval and publishes it as an Instagram + Threads carousel on [발행]. |
| [`korean-tax-invoice`](./korean-tax-invoice) | Issues Korean e-tax invoices (세금계산서) via Bolta, with guards against duplicate and wrong issuance. Vendored from [sdkfile/korean-tax-invoice](https://github.com/sdkfile/korean-tax-invoice). |
| [`ntfy-done-hook`](./ntfy-done-hook) | Pushes an [ntfy](https://ntfy.sh) notification to your phone when Claude Code finishes or needs your answer, with a summary of the last work, the session, and the device. |
| [`landing-redesign`](./landing-redesign) | Finds real reference sites (A1 Gallery, 21st), renders them into three named design directions with one comparison board each, rebuilds the chosen one as a single HTML page, inspects it at 1440/768/390, and deploys it to Vercel with a live check. |
| [`company-sales-brief`](./company-sales-brief) | Researches the company on the other side of a call from its website and public sources and writes a Korean A4 PDF report whose first page is a one-page sales call brief (bottlenecks, sales points, persuasion strategy, objections, call flow). Can post it to Slack through a named bot. |
| [`client-call-debrief`](./client-call-debrief) | Transcribes a client sales call (ElevenLabs Scribe v2), writes minutes, finds the client's psychological hurdles with quoted evidence, and plans follow-up actions plus a message draft (never sent). Saves to Obsidian. |
| [`repo-conventions`](./repo-conventions) | Sets up a repository's rules for agents and teammates: AGENTS.md (branches, GitHub Flow, Conventional Commits + Lore trailers), a pull request template, issue forms, and a zero-dependency Markdown link checker with a CI job. Merges into existing files and changes GitHub settings only on a yes. |
| [`korean-design`](./korean-design) | Designs Korean-language product UI the way Korean products are made: Hangul typography (Pretendard, `keep-all`, line height and tracking), patterns and token values from Toss, 당근 SEED, 원티드 Montage and 채널톡 Bezier, 해요체 UX writing and Korean data formats, with a checker for the mistakes that make a screen look translated. |
| [`design-patterns`](./design-patterns) | Uses SOLID and the GoF patterns as a decision and review tool for agent-written code and for agent teams: decides whether a change needs a pattern at all, names it so the instruction fixes the structure, reviews a diff or an agent setup for unearned abstractions, and records the decision as a short ADR. |
| [`skill-refactoring`](./skill-refactoring) | Reviews and tidies an agent skill's folder with the design-patterns rules: one job per skill, a description that routes, SKILL.md as a short entry point with one reference per mode, each rule in one file, mechanical steps in tested scripts. Runs an inventory script, reports findings with the smaller structure, and edits only what the user approves. |
| [`marketing-books`](./marketing-books) | Diagnoses one offer, landing page, pitch or email, routes it through one to three of seven bundled marketing-book methods (positioning, offer, StoryBrand, Made to Stick, Contagious, scorecard quiz, Predictable Revenue; MIT, from [wondelai/skills](https://github.com/wondelai/skills)) in dependency order, scores it before and after, and writes the revised asset and a report. Never invents proof. |
| [`gtm-reverse-engineering`](./gtm-reverse-engineering) | Reverse-engineers a brand's go-to-market from public evidence: official channels, Meta/Google/LinkedIn/TikTok ad libraries, the pixels and tools on its site, and Google/Naver searches for press, paid influencers, 체험단 and community threads. Separates seeded from organic virality, builds a timeline, and writes a Korean report where every claim has a source and a 확인/추정/가설 label. |
| [`brand-ads-finder`](./brand-ads-finder) | Finds every ad a brand runs across the Meta, Google/YouTube, TikTok, LinkedIn and Naver ad listings, searching by brand name, by website address and by every other account name it turns up until no new account appears. Reads each ad's details, landing page and first frame, and writes a table of all ads with links, accounts and run length. |
| [`reels-safe-zone`](./reels-safe-zone) | Applies the Instagram Reels safe zone to 9:16 video: finds on-screen text covered by the buttons or caption, checks eye height, burns captions into the safe slot from an SRT, and makes guide PNGs for CapCut and Premiere. |
| [`bilingual-captions`](./bilingual-captions) | Puts English under Korean video captions: translates by sentence, checks timing and reading speed, burns both languages in (or only the English, under Korean already in the picture), and exports SRT files for CapCut and YouTube. |

## Prerequisites

| Dependency | Required by | Install |
|------------|-------------|---------|
| [`gws`](https://github.com/nicholasgasior/gws) | followup-mail | See gws docs |
| [`ntn`](https://ntn.dev) | voice-memo-2-meeting-note | `curl -fsSL https://ntn.dev \| bash` |
| `ELEVENLABS_API_KEY` | voice-memo-2-meeting-note, client-call-debrief | [elevenlabs.io](https://elevenlabs.io) |
| `ffprobe` | voice-memo-2-meeting-note | `brew install ffmpeg` |
| `python3` + `elevenlabs` SDK | voice-memo-2-meeting-note, client-call-debrief | `pip install elevenlabs` |
| [`uv`](https://docs.astral.sh/uv/) | card-news-publish | `brew install uv` |
| Slack app (Socket Mode), Meta Instagram/Threads tokens, Supabase project | card-news-publish | See [`card-news-publish/SKILL.md`](./card-news-publish/SKILL.md); keys go in `card-news-publish/.env` |
| Node.js 18+ + one-time build | korean-tax-invoice | `cd korean-tax-invoice && npm install && npm run build` |
| `OBSIDIAN_VAULT` | voice-memo-2-meeting-note, client-call-debrief | Vault root path in the repo `.env` |
| A1 Gallery plugin, Image Deep Research plugin | landing-redesign | `claude plugin install` from the Anthropic plugin directory |
| [`21st`](https://21st.dev) CLI | landing-redesign | `npm i -g @21st-dev/cli && 21st login` |
| `design-taste-frontend` and `tastemaker` skills | landing-redesign | `npx skills add` (inspector and contrast/motion checks) |
| Vercel CLI, Chrome, `pip install pillow` | landing-redesign | `npm i -g vercel && vercel login` |
| Chrome, [poppler](https://poppler.freedesktop.org), macOS `sips`, [`uv`](https://docs.astral.sh/uv/) (Slack posting only) | company-sales-brief | `brew install poppler uv` |
| Node.js 18+, [`gh`](https://cli.github.com) (optional: repository details and settings) | repo-conventions | `brew install node gh && gh auth login` |
| Node.js 18+ | korean-design | `brew install node` (runs the checker script; no packages to install) |
| `BOLTA_API_KEY` | korean-tax-invoice | [Bolta](https://app.bolta.io) → 개발자센터 → API 키 (`test_` = virtual, `live_` = real); goes in `korean-tax-invoice/.env` or your shell |
| Python 3.9+, one browser (Claude in Chrome, [Aside](https://aside.com) or ego lite; the skill asks which), `yt-dlp` (optional: YouTube and TikTok metadata) | gtm-reverse-engineering | `brew install yt-dlp` |
| Python 3.9+, one browser (Claude in Chrome, Aside or ego lite; the skill asks which), `yt-dlp` and `ffmpeg` (optional: winning ad videos) | brand-ads-finder | `brew install yt-dlp ffmpeg` |
| `uv`, `ffmpeg`; macOS with Swift for automatic text and face detection (elsewhere you judge from the contact sheet) | reels-safe-zone | `brew install uv ffmpeg`, `xcode-select --install` |
| `uv`, `ffmpeg`, a Korean font (Pretendard, or the one that ships with macOS) | bilingual-captions | `brew install uv ffmpeg` |
| `jq`, `curl` + the [ntfy app](https://ntfy.sh) | ntfy-done-hook | Both CLIs ship with macOS 15+; subscribe to your topic in the app |

## Setup

1. **Clone and link:**

```bash
git clone https://github.com/callmejustdodo/skills.git
cd skills
./link.sh
```

2. **Configure `.env`:**

```bash
cp .env.example .env
$EDITOR .env
```

Fill in your personal values — Notion workspace/database IDs, email, etc. See `.env.example` for descriptions of each variable.

3. **Set API keys in your shell** (not in `.env`):

```bash
export ELEVENLABS_API_KEY=sk-...
```

4. **Authenticate external CLIs:**

```bash
ntn login        # Notion
gws auth login   # Google Workspace (Gmail)
```

## Usage

### followup-mail

Trigger by saying things like:
- "팔로업 메일 써줘"
- "미팅 후속 메일 초안"
- "follow-up draft"

The skill gathers meeting details, drafts a Korean business email, and saves it as a Gmail draft. It **never sends** — you review and send from Gmail.

### voice-memo-2-meeting-note

Trigger by saying things like:
- "최근 보이스메모 노션에 올려줘"
- "이 파일 전사해서 노션에 저장"
- "transcribe and save to Notion"

The skill:
1. Picks up audio from Apple Voice Memos or an explicit file path
2. Transcribes via ElevenLabs Scribe v2 (with speaker diarization for meetings)
3. Generates a structured summary (thematic Q&A for meetings, detailed write-up for lectures)
4. Saves the summary and the raw transcript as two linked notes in the Obsidian vault (`OBSIDIAN_VAULT` in `.env`)
5. Only when asked, mirrors them to a Notion page with a raw transcript sub-page

Tests: `python3 -m unittest discover -s voice-memo-2-meeting-note/tests`.

### mac-lag-doctor

Trigger by saying things like:
- "맥이 렉 걸려", "요즘 느려", "메모리 너무 많이 먹는 것 같아"
- "why is my mac slow", "what's eating my CPU"

No config, no API keys — everything it uses ships with macOS.

```bash
mac-lag-doctor/scripts/snapshot.sh          # baseline: CPU lane vs memory lane
mac-lag-doctor/scripts/ab-test.sh "Siri AI" # quit → measure → verdict → restore
```

The core discipline: **never blame a process you have not A/B-tested.** The snapshot
splits CPU-bound from memory-bound causes, flags stuck processes (high CPU for the
full uptime) and duplicated helpers/MCP servers, and reads Claude Code's daemon spare
state so claimed sessions aren't killed by mistake.

### product-planning

Trigger by saying things like:
- "제품 기획 도와줘", "PRD 써줘", "MVP 기획하자"
- "help me plan my product", "write a PRD"

Or invoke it directly from your product project: `/product-planning` in Claude Code, `$product-planning` in Codex. Add your idea, or ask it to resume existing documents.

The skill:
1. Interviews you in focused rounds about real usage, priorities, and reasons, and leaves product decisions to you unless you delegate them
2. Writes seven planning documents (one-pager → PRD → user stories → screens/flows → tech spec → frontend → backend) plus `implementation_plan.md` under `documentations/`, one at a time (or together, if you ask), and waits for your confirmation on each
3. After the screens/flows document, builds an HTML mockup at `documentations/mockups/index.html` and waits for separate approval before any technical design
4. Proposes a starting stack (Next.js + Supabase for web, Swift or React Native for apps) and records your choice or explicit delegation

Questions and replies follow your language. The documents are always written in English, quoting your own words with an English gloss; mockup UI copy uses your end users' language. It resumes from existing documents and re-reviews only what a changed decision affects. No external service or API key is required. Optional companion skills are listed in [skill-options.md](./product-planning/references/skill-options.md).

### card-news-publish

Trigger by saying things like:
- "카드뉴스 발행 컨펌 요청해줘", "슬랙으로 컨펌 받아줘"
- "인스타/스레드에 올려줘", "publish this carousel"

The skill:
1. Turns Figma slide exports into Instagram-ready JPEGs plus a one-image preview grid (`scripts/prepare_deck.py`)
2. Runs a rule-based Slack bot that posts a confirm request — preview, Figma link, captions, [발행]/[발행 취소] — when an allowed user posts the deck's trigger, or right away with `scripts/confirm.py`
3. On [발행] (after a confirm dialog), uploads the slides to a Supabase public bucket and publishes an Instagram and a Threads carousel, then updates the Slack message with links

Keys live in a gitignored `card-news-publish/.env` (template: `card-news-publish/.env.example`). Missing platform keys make [발행] skip that platform and say why.

### client-call-debrief

Trigger by saying things like:
- "클라이언트 통화 녹음 정리해줘", "이 세일즈 콜 디브리프 해줘"
- "고객 허들 찾아서 후속 액션 정해줘"

The skill:
1. Transcribes the call with Scribe v2 (diarized; `--roles` labels a 1:1 call as `agent`/`customer`)
2. Computes call signals: talk share, client response delays, and hurdle cue words in the client's lines (`scripts/analyze_call.py`, no API calls)
3. Writes minutes as thematic Q&A, the client's hurdles (type, strength, quoted evidence, a question to check it), deal temperature, prioritized follow-up actions, a follow-up message draft, and feedback on your own call habits
4. Saves a debrief note and a transcript note to `$OBSIDIAN_VAULT/50 Meetings/`, and compares with earlier debriefs for the same client

It never sends the follow-up message. It can hand a mail version to `followup-mail` for a Gmail draft.

### korean-tax-invoice

Trigger by saying things like:
- "고객사에 9월 이용료 50만원 세금계산서 발행해줘"
- "볼타로 세금계산서 발행하려는데 준비됐는지 봐줘"

Vendored from [sdkfile/korean-tax-invoice](https://github.com/sdkfile/korean-tax-invoice) (MIT, commit `74eaddf`), with local changes:

- The scripts load `korean-tax-invoice/.env` on their own.
- The confirmation screen computes tax with the same function as the payload, so zero-rate and tax-free invoices show 0원 tax.
- `issue.mjs` requires `invoiceId` and `"verified": true`, checks the supplier against Bolta's registered issuers before submitting, and exits 0/1/2/3 (accepted / not submitted / unknown / already accepted under this 관리번호).
- `check-status.mjs --ref` reports the issuanceKey and the final status, not just "submitted".
- `download-pdf.mjs` saves an issued invoice's PDF (Bolta's download links last 5 minutes).

Build once after cloning — the scripts import `dist/`:

```bash
cd korean-tax-invoice && npm install && npm run build
cp .env.example .env    # then set BOLTA_API_KEY=test_...
```

The skill runs a preflight, validates the request, shows you exactly what will be issued, and only issues with `--confirm` after you say yes. The key lives in a gitignored `korean-tax-invoice/.env`; a `BOLTA_API_KEY` exported in your shell takes precedence over it.

### ntfy-done-hook

Trigger by saying things like:
- "작업 끝나면 ntfy.sh/my-topic으로 알림 보내줘", "폰으로 완료 알림 받고 싶어"
- "notify me when Claude is done"

Or run the installer yourself:

```bash
ntfy-done-hook/scripts/install.sh <topic>                 # install or change the topic
ntfy-done-hook/scripts/install.sh <topic> --server https://ntfy.example.com
ntfy-done-hook/scripts/install.sh <topic> --no-summary    # also: --no-session, --no-device
ntfy-done-hook/scripts/install.sh --uninstall
```

A finished turn arrives as **작업 완료** with a one-line summary of the work. A turn that ends with a question for you arrives as **답변 필요** (high priority), with the question. A permission prompt arrives as **확인 필요**. Each notification also shows the project, the session name, and the device and environment:

```
Claude Code 답변 필요
❓ 테스트도 돌려볼까요?
📝 로그인 리다이렉트 버그를 고쳤어요.
📁 webapp · 💬 Fix login redirect bug
🖥️ Dodo mini · Desktop 앱 (SSH)
```

The installer copies the hook script to `~/.claude/hooks/ntfy-done-hook.sh` and adds a `Stop` and a `Notification` hook to `~/.claude/settings.json`. It keeps every existing setting and hook, and backs up the settings file first. Re-running it replaces its own hooks instead of adding more. It finishes by sending a real test notification.

Topics on ntfy.sh are public, and summaries and session names come from your conversations. Choose a topic name that is hard to guess, or turn those parts off.

### repo-conventions

Trigger by saying things like:
- "이 레포에 규칙 세팅해줘", "AGENTS.md 만들어줘", "PR 템플릿이랑 이슈 템플릿 추가해줘"
- "set up repo conventions", "add an AGENTS.md"

The skill:
1. Reads the repository (README, existing AGENTS.md/CLAUDE.md, templates, workflows, scripts, default branch) and asks only what it cannot see: team or solo workflow, and optional sections (reference repositories, a translation mirror, spec-driven changes)
2. Writes `AGENTS.md` with a `CLAUDE.md` symlink, `.github/pull_request_template.md`, issue forms (bug, idea, task, document mismatch) and `scripts/check-documentation.mjs` with a `documentation` CI job, merging into existing files instead of overwriting them
3. Verifies: no leftover placeholders, the link checker passes, the YAML parses
4. Commits on a `docs/` branch, opens a pull request, or changes merge methods and branch protection only after you say yes

The link checker runs on its own too: `node repo-conventions/scripts/check-documentation.mjs [paths] [--exclude dir]`. It follows GitHub's heading anchors (including Korean headings), ignores code and comments, and catches file-name case mismatches that pass on macOS but break on GitHub. Tests: `node --test repo-conventions/tests/check-documentation.test.mjs`.
### landing-redesign

Trigger by saying things like:
- "디자인 새로 하자", "괜찮아 보이는 후보 찾아줘", "레퍼런스 찾아서 방향 몇 개 보여줘"
- "랜딩페이지 리디자인", "배포까지 해줘", "문구 바꿔줘" (then redeploys)

The skill:
1. Reads the existing page, then gathers real reference sites from A1 Gallery and sections from 21st
2. Renders them into measured contact sheets and groups them into three named directions, one comparison board each
3. After you pick, rebuilds the page as a single static HTML file and inspects it at 1440, 768 and 390px, fixing what it finds
4. Deploys to Vercel when asked and verifies the live URL; later copy edits are a quick edit and redeploy

Setup, including the plugins and CLIs it uses, is in [`landing-redesign/SETUP.md`](./landing-redesign/SETUP.md). Tests: `uv run --with pillow python -m unittest discover -s landing-redesign/tests`.

### company-sales-brief

Trigger by saying things like:
- "이 회사 조사해서 콜 브리프 만들어줘", "내일 미팅할 회사 분석해줘"
- "research this company before my call"

The skill:
1. Crawls the company's site from one URL (footer business information, sitemap, image-only pages) and checks the rendered pages
2. Adds external research, verifies what it found, and separates facts from guesses
3. Writes a Korean A4 PDF: in sales mode page 1 is a call brief (bottlenecks, sales points, persuasion strategy, objections, call flow, first offer); with no sales context it is a one-page summary
4. Renders the PDF, checks every page for overflow and empty spill pages, and hands you the file

It posts to Slack only when you ask, through a bot and channel you name, after showing the message. Tests: `python3 -m unittest discover -s company-sales-brief/tests`.

### korean-design

Trigger by saying things like:
- "토스 스타일로 만들어줘", "당근 느낌으로", "채널톡 같은 어드민으로", "한국 서비스처럼 디자인해줘"
- "한글 타이포 잡아줘", "줄바꿈이 이상해", "문구 해요체로 다듬어줘"
- "make this look like a Korean app"

The skill:
1. Picks one base system for the product (Toss for fintech and flows, 당근 SEED for mobile consumer apps, 원티드 Montage for web products, 채널톡 Bezier for dense B2B and admin tools) and takes its type scale, colours, spacing and component sizes from `references/`
2. Sets Hangul typography: a Pretendard stack, `word-break: keep-all`, line height and tracking tuned for Hangul, no italics or justified text
3. Lays out with the patterns the systems share (one task per screen, one bottom CTA, bottom sheets, list rows, one accent colour; a sidebar shell with small, even controls for desktop tools) and writes the copy in 해요체
4. Formats money, dates, phone numbers and addresses the Korean way, then runs the checker and fixes what it finds

SEED and Bezier (Apache-2.0) and Montage (MIT) are open source. TDS is licensed for Apps in Toss only, so the skill uses its published measurements as reference and never installs TDS packages or loads Toss Product Sans.

The checker runs on its own too: `node korean-design/scripts/check-korean-ui.mjs <file-or-dir>`. Tests: `node --test korean-design/tests/check-korean-ui.test.mjs`.

### design-patterns

Trigger by saying things like:
- "이거 무슨 패턴 써야 돼?", "과설계인지 봐줘", "SOLID 위반 찾아줘", "클린코드 관점에서 봐줘"
- "에이전트 팀 구성해줘", "서브에이전트 역할 나눠줘"
- "which pattern fits here", "is this over-engineered"

The skill:
1. Reads the code or the agent definitions and counts the variants that exist today
2. Answers three questions (the expected change, the evidence for it, the smallest design that absorbs it); with no evidence the answer is to keep the simple code
3. Names the pattern and which existing classes or agents play which part, then writes an instruction that also lists what must not be added, or reviews a diff for an interface with one implementation, a factory that always builds the same object, a hidden global and similar red flags, then for readability below the structure (names, mixed levels of abstraction, hidden side effects, swallowed errors, unreadable tests), leaving out Clean Code's line and argument limits that produce shallow functions
4. Applies the same rules to agents: one reason to change per agent, only the tools a role needs, a written input and output contract, and a second agent only for parallel work, isolation, context protection or different permissions
5. Records the decision as a short ADR with a "Not now" section

It has no scripts and nothing to install.

### skill-refactoring

Trigger by saying things like:
- "스킬 구조 정리해줘", "스킬 구성 깔끔하게 해줘", "SKILL.md 너무 길어", "스킬 과설계인지 봐줘"
- "review this skill's structure", "clean up this skill"

The skill:
1. Runs `scripts/skill-inventory.mjs` on the skill folder: frontmatter, line counts, how each file is reached from SKILL.md, broken links, and lines repeated in two files
2. Reads every file and writes down the skill's job, its modes, which file each step reads, sibling skills, and the steps the agent repeats by hand
3. Reviews against the design-patterns rules mapped onto skill parts (description as routing, SKILL.md as a facade, references loaded per mode, scripts for mechanical steps) and reports findings with a remove, merge, move, split, add or keep verdict
4. Shows a change plan and edits only the lines the user approves, keeping every rule and updating every link that moves
5. Runs the inventory, the skill's tests and the repository's checks again and reports before and after

Works on any folder with a `SKILL.md`. Tests: `node --test skill-refactoring/tests/skill-inventory.test.mjs`.

### marketing-books

Trigger by saying things like:
- "이 강의 오퍼 더 잘 팔리게 고쳐줘", "랜딩 문구 다듬어줘", "왜 안 팔리는지 봐줘"
- "어떤 마케팅 스킬부터 써야 돼?", "리드 모으는 퀴즈 만들어줘", "콜드메일 써줘"
- "make this offer sell better", "which marketing skill should I use"

The skill:
1. Reads the real asset (URL, file or pasted text) and asks for the facts it lacks: goal, buyer, offer, price and the evidence that actually exists
2. Finds the earliest broken layer (positioning → offer → message → memorability → spread, lead capture or outbound) and proposes one to three methods in that order
3. Runs each method on the asset, scoring before and after with that method's own 0–10 rubric, and carries each result into the next
4. Writes the revised asset and a report to `marketing-review/` in the working folder, with placeholders where real testimonials or numbers are needed

The seven methods are bundled in `marketing-books/books/` (MIT, from wondelai/skills), so nothing else needs installing. It writes files only; it never posts, sends or invents scarcity, reviews or numbers.

### gtm-reverse-engineering

Trigger by saying things like:
- "이 브랜드 어떻게 마케팅했는지 분석해줘", "어디서 바이럴됐는지 찾아줘", "GTM 역설계해줘"
- "경쟁사 마케팅 전략 뜯어봐줘", "협찬 게시물이랑 커뮤니티 반응까지 다 찾아줘"
- "인스타·틱톡 게시물이랑 광고 전부 리스트업하고 잘된 거 분석해줘"
- "how did this brand grow", "reverse engineer their marketing"

The skill:
1. Pins down the brand (domain, Korean and English names, legal entity, founders) and runs `detect_stack.py` for the pixels, analytics, CRM and official social links on its site, including tools loaded from its script bundles and Google Tag Manager containers
2. Reads its owned channels (Instagram, Facebook, YouTube, TikTok, Threads, Naver, KakaoTalk channel, app stores) without following, liking or messaging anyone, and lists every post with its views, likes, comments and CTA, back to each account's creation date (what it posted first and how long until its first hit)
3. Finds every ad through the brand-ads-finder skill (including ads run from other-named accounts), and `post_inventory.py` merges every post into `all_posts.csv` and a summary of the top posts per channel with links and medians by hook format, topic and month
4. Lists every sponsored post (disclosed and undisclosed) into `sponsored.tsv`, searches Google, Naver and the communities of each market the brand sells in (Korean ones, or Reddit, Hacker News, 5ch, 小红书 and others for foreign brands, plus each main community's own search) for press and community threads, and traces each viral moment back to its first post to decide whether it was seeded or organic
5. Builds a dated timeline with search-trend spikes and Instagram reel view history (`ig_reels.py`), and writes two files named after the brand in `gtm-reverse-engineering-runs/<date>-<brand>/`: `<브랜드>-GTM-리포트.md` and `<브랜드>-콘텐츠-광고-분석.md` (what performed, with links), with a source and a 확인/추정/가설 label on every claim

It asks once which browser to use (Claude in Chrome, Aside or ego lite) and uses it for every browser step. It never states spend or revenue figures no source gives. Tests: `python3 -m unittest discover -s gtm-reverse-engineering/tests`.

### brand-ads-finder

Trigger by saying things like:
- "이 브랜드 광고 전부 찾아줘", "다른 계정으로 돌리는 광고도 찾아줘"
- "메타 광고랑 유튜브 광고 뭐 돌리는지 봐줘", "위닝 광고 영상 받아서 분석해줘", "find all ads for this brand"

The skill:
1. Asks which browser to use (Claude in Chrome, Aside or ego lite)
2. Prints the search URLs with `ad_search.py urls` for the brand name, the website address (exact match) and each account name found so far, and repeats the search with every new account name until none appears
3. Opens each ad's details, landing page and first frame, and traces YouTube ads to the channel that uploaded them
4. Writes `ads.csv`, `ads.md` and `<브랜드>-광고-전수.md` (accounts, the longest-running ads with links, angles and hooks, coverage) with `ad_search.py report`
5. If the user wants it, downloads the winning ads' original videos to a folder they choose and writes `<브랜드>-위닝광고-영상분석.md` (first-3-second hook, timestamped scenes, captions, voice-over, CTA timing, shared patterns) from frames and audio cut by `ad_video.py`

gtm-reverse-engineering uses it for its ad step. Tests: `python3 -m unittest discover -s brand-ads-finder/tests`.

### reels-safe-zone

Trigger by saying things like:
- "이 릴스 자막 가려지는지 봐줘", "안전지대 확인해줘", "릴스 올리기 전에 확인해줘"
- "릴스에 자막 넣어줘", "캡컷에 올릴 안전지대 템플릿 만들어줘"

What it does:
1. Checks a video or image: lists text in the covered zones with its time and position, checks eye height, and writes a contact sheet with the zones drawn on
2. Burns captions from an SRT into the safe caption slot, shrinking or wrapping long lines
3. Makes transparent guide PNGs for the top track of CapCut or Premiere

The coordinates come from a creator's template, not from Instagram. It cannot move captions already burned into a video. Tests: `uv run --with pillow python -m unittest discover -s reels-safe-zone/tests`.

### bilingual-captions

Trigger by saying things like:
- "영어 자막 병기해줘", "한영 자막 넣어줘", "이 영상에 영어 자막 추가해줘"

What it does:
1. Takes the Korean and its timing from an SRT, from captions already in the picture, or from a transcript
2. Translates by sentence and shares the English across the cues, keeping comment keywords in Korean so auto-replies still work
3. Burns both languages in, clear of Instagram's buttons on 9:16, or adds only the English under burned-in Korean
4. Exports one two-line SRT, or separate `ko.srt` and `en.srt`

It does not transcribe by itself, and English added under burned-in Korean stays at one height. Tests: `uv run --with pillow python -m unittest discover -s bilingual-captions/tests`.

## Config (`.env`)

Personal values — emails, Notion workspace/database/data-source IDs — live in a
gitignored `.env` at the repo root, **not** in the SKILL.md files.

Key variables:

| Variable | Purpose |
|----------|---------|
| `FOLLOWUP_FROM_NAME` | Signature name for follow-up emails |
| `FOLLOWUP_TO` | Default recipient email |
| `FOLLOWUP_SUBJECT_TAG` | Subject prefix, e.g. `[MyCompany]` |
| `NOTION_WS_PRIMARY` | Primary Notion workspace UUID |
| `NOTION_WS_LEGACY` | Secondary/legacy workspace UUID |
| `NOTION_PRIMARY_MEETING_DB` | Meeting Notes database ID |
| `NOTION_PRIMARY_MEETING_DS` | Meeting Notes data_source ID |
| `OBSIDIAN_VAULT` | Obsidian vault root for client-call-debrief notes |

See `.env.example` for the full list.

## Manual Linking

If you prefer not to use `npx skills add`, you can symlink directly:

```bash
./link.sh            # symlink all skills into ~/.claude/skills and ~/.agents/skills
./link.sh <name>     # link a single skill
```

## Adding a New Skill

1. Create `<skill-name>/SKILL.md` in this repo (add `references/`, `TEMPLATE.md`, etc. as needed).
2. Put any personal/secret values in `.env` (+ document them in `.env.example`) and reference them as `$VARS` in the skill.
3. Run `./link.sh <skill-name>`.
4. Commit.

## License

MIT

## Website

Browse the collection at [callmejustdodo.com/skills](https://callmejustdodo.com/skills). Changes to `README.md` or a root-level `<skill-name>/SKILL.md` on `main` trigger an automatic website deployment. A new skill does not need a README table entry to appear on the website; its frontmatter description is used when no table summary exists.
