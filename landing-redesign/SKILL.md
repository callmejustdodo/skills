---
name: landing-redesign
description: "Redesign (or design from scratch) a landing page by showing the user real references first: find candidate sites on A1 Gallery and sections on 21st, render them into measured contact sheets, group them into three named directions with one comparison board each, let the user pick, rebuild the page as a single static HTML file in the chosen direction, inspect it at 1440/768/390 and fix, then deploy it to Vercel and verify the live URL, and handle quick copy edits with a redeploy. Works in Claude Code and Codex. Use whenever the user says the current design is boring or wants a new look and asks for candidates or options: 디자인 새로 하자, 괜찮아 보이는 후보 찾아줘, 레퍼런스 찾아서 방향 몇 개 보여줘, 랜딩페이지 리디자인, 이 페이지 다른 느낌으로, 배포까지 해줘, or 'show me a few design directions for this landing page'. Also use for the follow-ups of such a page: 문구 바꿔줘 then redeploy, 다시 배포해줘. Not for a one-off component tweak with no new direction (use impeccable or tastemaker), app dashboards, slides or card news."
metadata:
  version: 1.2.0
---

# Landing Redesign

Runs: read what exists → gather references → render and group them into three directions → user picks →
build → inspect and fix → record → deploy (when asked) → copy edits and redeploy.

Why this order: a page drafted from a text description of a mood comes out generic. What gets a "yes" is
putting real, rendered sites side by side, grouped into directions the user can tell apart at a glance, and
building only after they choose. So most of the effort goes in before the build.

## Host differences (Claude Code and Codex)

The workflow is the same in both. Only these touch points differ:

| Need | Claude Code | Codex | If neither works |
|---|---|---|---|
| Ask the user to choose | `AskUserQuestion` (recommended option first) | Ask in chat with A/B/C | Ask in chat |
| Show boards and screenshots | `SendUserFile` with `display: render` | Give the file paths; on macOS `open <file>` | File paths |
| A1 Gallery | Plugin MCP `mcp__plugin_a1-gallery_a1__*` (deferred: load with `ToolSearch`) | MCP server `a1` (`codex mcp add a1 --url https://www.a1.gallery/api/mcp`, then `codex mcp login a1`) | Pick sites yourself (see `references/sources.md`) |
| Browser checks | `scripts/browser.mjs` (the browser pane also works) | `scripts/browser.mjs` | — |

## Tools it leans on

| Tool | Used for | If missing |
|---|---|---|
| A1 Gallery MCP | Real sites by category, style and goal, with screenshots and measured colours and fonts | Choose 6–10 fitting sites yourself and render them with `browser.mjs` |
| 21st CLI (`21st search`) | Section patterns (waitlist hero, timeline, team, pricing) | Skip the 21st tile on each board |
| Image Deep Research (`study.mjs`) | Rendering sites into contact sheets with measured grounds, ink and typefaces | `browser.mjs shot` + `browser.mjs measure` per site |
| taste-skill `inspect.mjs` | Real-browser inspection at three widths with FAIL/WARN findings | `browser.mjs shot` at three widths and check by eye |
| tastemaker scripts | `check_contrast.py`, `anti_slop_scan.py`, `audit_motion.py` | Check contrast by hand for every text/ground pair you use |
| Vercel CLI | Production deploy | Ask the user where to deploy; never pick a host on your own |

## Scripts

| Script | What it does |
|---|---|
| `scripts/browser.mjs` | Drives the installed Chrome over DevTools: `shot` (screenshots at scroll positions or a clip), `measure` (heading/body fonts and ground colours by area), `eval` (run JS on the page, report console errors and exceptions). Node 22+, no packages |
| `scripts/make_boards.py` | One board image per direction from a JSON spec: title, one-line idea, tiles with caption and note. Korean glyphs, 16:10 top-anchored crops, grey tile plus a warning for a missing image |
| `scripts/font_compare.py` | Renders the real headline in 3–4 candidate Google Fonts on the page's ground, side by side, so the face is chosen by looking |
| `scripts/inspect_local.sh` | Serves the project on localhost, runs the taste-skill inspector, then shuts the server down |
| `scripts/verify_deploy.py` | Checks the live URL past the CDN cache: page 200, expected sentences present, assets 200, excluded files 404. Retries while the production alias catches up |

Assets: `assets/vercelignore.txt` (deploy exclusions), `assets/apps-script.gs` (Google Sheets web app for the
waitlist form). Tests: `python3 -m unittest discover -s "$SKILL_DIR/tests"` (offline; Chrome tests run when
Chrome is installed).

## Preflight

Each shell call may start fresh, so resolve these once and write the literal paths into later commands.

```bash
for d in ~/.claude/skills ~/.codex/skills ~/.agents/skills; do
  [ -f "$d/landing-redesign/SKILL.md" ] && { SKILL_DIR="$(cd "$d/landing-redesign" && pwd -P)"; break; }
done
STUDY="$(find -L ~/.claude/plugins ~/.codex/plugins ~/.claude/skills ~/.codex/skills ~/.agents/skills \
  -path '*image-deep-research*/scripts/study.mjs' 2>/dev/null | head -1)"
TM="$(dirname "$(find -L ~/.claude/skills ~/.codex/skills ~/.agents/skills \
  -path '*tastemaker/scripts/check_contrast.py' 2>/dev/null | head -1)")"
echo "SKILL_DIR=$SKILL_DIR STUDY=$STUDY TM=$TM"
which 21st vercel node python3; node --version; python3 -c "import PIL" && echo PIL ok
```

`PROJECT` is the page's folder. Working files go in `$PROJECT/.redesign/` (references, boards) and
`$PROJECT/.taste-skill/` (inspector rounds); both stay out of the deploy.

## Step 0 — Read what exists and lock the facts

Read the current `index.html`, `PRODUCT.md` (or whatever holds the facts), `.tastemaker/style-lock.md` and the
README. The new design changes composition and style, never the facts: dates, prices, seat counts, names,
results and their sources, form fields and the form endpoint carry over word for word. If a fact the page needs
is missing, ask for it; do not invent customers, quotes, numbers or logos.

## Step 1 — Gather references

Read `references/sources.md` for the exact queries and commands. In short:

1. A1 `search_websites` with short queries (1–3 words) through three lenses: the page's category (education,
   course, event), the product's domain (e.g. AI agents, automation), and the conversion goal (waitlist).
   Keep 12–16 candidates with their URLs and screenshot links.
2. `21st search "<section> <context>"` for the sections the page needs. Note slugs; do not spend the
   free-tier `21st get` quota on browsing.
3. Download the A1 screenshots into `.redesign/a1/` and put them on one overview board with
   `make_boards.py` (`--columns 4`). Look at it before grouping.

## Step 2 — Three directions, rendered

Read `references/directions.md` for the direction contract and a worked example. Each direction differs from
the others on at least two axes that change what the visitor sees first (hero subject, density, ground,
type, where the form sits). A colour swap is not a direction.

1. Give each direction 2–3 sites and render them at the top and one screen down.
   - With Image Deep Research, three runs in parallel:
     `node "$STUDY" <url> <url> <url> --out "$PROJECT/.redesign/idr/a"`; read every `sheet1.jpg` and keep the
     measured fonts and colours it prints.
   - Without it: `node "$SKILL_DIR/scripts/browser.mjs" shot <url> --out "$PROJECT/.redesign/shots/<slug>.png" --scroll 0,900`
     and `node "$SKILL_DIR/scripts/browser.mjs" measure <url>` for each site.
2. A site that renders as a cookie wall or preloader: use its A1 screenshot instead.
3. Add one 21st section per direction: crop its preview from the component page with
   `node "$SKILL_DIR/scripts/browser.mjs" shot https://21st.dev/@<author>/components/<slug> --out "$PROJECT/.redesign/21st/<slug>.png" --clip 598,180,576,418 --wait 5000`.
   A blurry crop caught an animation; it is fine as a tile.
4. Write `.redesign/boards.json` and run `make_boards.py`. Look at each board: no duplicate tiles, captions say
   what to take from the tile ("왼쪽 제목, 오른쪽 송장 표가 승인 단계로 넘어감"), not what the site is.
5. Show the three boards to the user (see Host differences).

## Step 3 — Present and let the user choose

In Korean, per direction: the idea, the references, what differs, the risk, when it fits. One line on what all
three keep. Recommend one with a concrete reason tied to this page's audience and the assets that really exist,
then ask the user to choose (see Host differences). Do not build until they pick.

## Step 4 — Build the chosen direction

1. Copy the current page to `index-build<N>.html` before overwriting it.
2. Palette: write the roles, then `python3 "$TM/check_contrast.py" --matrix text=… bg=… …` for every ground
   (night and paper both). Use only text-safe pairs for text.
3. Headline face: `python3 "$SKILL_DIR/scripts/font_compare.py" --text "<line 1>|<line 2>" --fonts "<3–4 candidates>" --bg … --fg … --accent … --accent-line 2 --out "$PROJECT/.redesign/fonts.png"`, look at it, pick by looking.
4. Build with the rules in `references/inspector.md` from the start (at most seven font sizes, no section
   eyebrows, no hairline lists, no resting shadows, gradients only where the direction depends on them), so the
   inspector round is fixes, not a rewrite.
5. Keep the form wiring (`WAITLIST_ENDPOINT`, field names, validation, demo-mode message when the endpoint is empty).
   A project with no sheet backend yet can take `assets/apps-script.gs` (Google Sheets web app; field names
   `name, phone, email, company, industry, task, consent, page, submittedAt`). When the user wants real
   submissions ("시트 연결해줘"), follow `references/sheets.md`.

## Step 5 — Inspect and fix

```bash
bash "$SKILL_DIR/scripts/inspect_local.sh" "$PROJECT" "$PROJECT/.taste-skill/r1"
```

Look at the fold and page screenshots at all three widths before saying anything about quality. Fix every FAIL
or name why it stays (`references/inspector.md` lists the defensible ones), rerun into `r2`, `r3`.
Then test behaviour with `browser.mjs eval` on `file://$PROJECT/index.html` (desktop, and `--width 390 --height 844`):
submit each form empty and filled, check the done state, any carry-over between forms and live bits (dates,
clocks). `problems` must be empty. Finish with `python3 "$TM/anti_slop_scan.py" index.html` and
`python3 "$TM/audit_motion.py" index.html`.

## Step 6 — Record the decision

Rewrite `.tastemaker/style-lock.md` for the new direction, append the choice to `.tastemaker/decisions.log`
(status `kept`, the user's words as the reason), add it to `.21st/design.json` `decisions` when that file
exists, and update the README: the direction in one paragraph, image sources, where the previous build is
kept, how to deploy.

## Step 7 — Deploy (only when the user asks)

Deploying publishes the page, so do it on the user's request, and say which account it went to.

```bash
vercel whoami
cp "$SKILL_DIR/assets/vercelignore.txt" "$PROJECT/.vercelignore"   # then add project-specific files
vercel deploy --prod --yes --cwd "$PROJECT" 2>&1 | grep -o '"message": "[^"]*"'
python3 "$SKILL_DIR/scripts/verify_deploy.py" "<production URL>" --expect "<hero sentence>" \
  --ok <two or three asset paths> --absent index-build<N>.html PRODUCT.md
```

Right after a deploy the production alias can serve the previous build for a few seconds; `verify_deploy.py`
retries. If it still fails, compare with `vercel curl / --deployment <deployment URL>` to tell a stale alias
from a bad upload. Then `browser.mjs shot` the live URL and `browser.mjs eval <url> --js "return 1"` to confirm
no console errors.

## Step 8 — Copy edits after launch

When the user gives replacement text, use their words exactly (spacing and punctuation included). When they
only say it is too long, cut to one sentence and say which facts it dropped and where those still appear.
Check the wrap at desktop and phone width (`text-wrap: balance` on short leads avoids a lone last word),
redeploy, and run `verify_deploy.py --expect "<new sentence>"`.

## Report

Short, in Korean: what changed in the design, the live URL and account, what was verified (widths, forms,
console, live check), and what is left: form still in demo mode, inspector findings kept on purpose, where
the previous build is, sample data to replace before real use.
