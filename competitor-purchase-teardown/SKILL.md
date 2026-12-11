---
name: competitor-purchase-teardown
description: "Buy a competitor's paid web product as a real customer and take it apart: record the whole purchase in a headed real Chrome (video, HAR with response bodies, Playwright trace, timed screenshots) while the owner signs in and pays, then analyze the recording offline (API shapes, how results are delivered, analytics events, model names, token and cost fields the service leaks), write a masked summary (product and price, payment method and PG, flow timings, delivery, refund policy, service period, footer), and optionally reverse-estimate the generation prompt and test the draft on the same model. Use when the user says 경쟁사 결제해서 분석해줘, 경쟁사 상품 사서 뜯어봐, 결제 흐름 녹화해줘, 구매 과정 녹화, HAR 분석해줘, 경쟁사 API 뭐 쓰는지 봐줘, 프롬프트 역추정, 'buy and teardown a competitor', 'record the checkout flow', 'what does their API expose'. Not for marketing and channel research from public evidence (use gtm-reverse-engineering), finding ads (use brand-ads-finder), or cloning a homepage."
metadata:
  version: 1.0.0
---

# Competitor Purchase Teardown

One service per run: **record → owner signs in and pays → use the product while recording → stop → analyze
offline → masked summary → (optional) prompt inference.** The first run was a Korean saju service bought for 9,900 KRW;
the method fits any web product sold to consumers.

| Script | What it does |
|---|---|
| `scripts/record.mjs` | Opens real Chrome with a per-service profile; records video, HAR with bodies and a trace; logs every navigation; moves the video to Google Drive when it stops |
| `scripts/drive.mjs` | Attaches to that window over CDP: `pages`, `shot <name>`, `mark <step>`, `text`, `eval`, `pw` |
| `scripts/stop.sh` | Stops the recording so the video and HAR are saved |
| `scripts/har_tools.py` | Offline HAR analysis: `index`, `calls`, `scan`, `events`, `firestore`, `costs` |
| `scripts/gemini_run.py` | Runs a draft prompt on Gemini with a JSON schema |
| `scripts/compare_outputs.py` | Compares the shape and conclusions of real and generated outputs |

References, read when the step says so:

- [references/har-analysis.md](references/har-analysis.md): what to look for in the HAR and how to read it
- [references/summary-template.md](references/summary-template.md): the masked summary layout and checklist
- [references/prompt-inference.md](references/prompt-inference.md): estimating and testing the prompt

Tests: `python3 -m unittest discover -s competitor-purchase-teardown/tests` from the skills repository root.

## Rules

These come first. They protect the owner's money, identity and the line between using a product and attacking it.

1. **The owner pays.** Never type a card number, account number or password, and never press the final pay button.
   Suggest a phone easy-pay (토스페이, 카카오페이, 네이버페이…) so no card number is typed in the window. If the only
   way is typing a card number, stop the recording first (`stop.sh`), reopen with `--no-record`, let the owner pay,
   then start recording again.
2. **The owner signs up and signs in**, and types every verification code. Social login is fine; the owner clicks it.
3. **Normal use only.** Do what a customer does in the UI. Send no extra request to the service: no replaying an API,
   no calling a generation endpoint again to see if it regenerates, no probing for the prompt. Analyze only the HAR
   the owner's own session left. If a question can only be answered by an extra request, write it down as not tested.
4. **Personal data stays private.** Birth dates, phone numbers, names and addresses never go in chat, the repository
   or a summary. If the inputs come from a private file the owner names, read it and type the values into the page;
   say "the values from <file>" instead of the values. Use the same inputs on every service so results compare.
5. **Raw material stays outside any repository**: full reports, HAR, trace, video and screenshots with personal data
   go under `$CP_ROOT/<service>/` (default `~/Documents/competitor-purchases/<service>/`). Only a masked summary goes
   into the project.
6. **Never close the recorded window by hand** and never call `browser.close()`: the video comes out empty. Stop with
   `stop.sh`.

## Preflight

Each Bash call starts a fresh shell, so resolve these once and write the literal paths into later commands.

```bash
SKILL_DIR="$(readlink ~/.claude/skills/competitor-purchase-teardown || echo ~/.claude/skills/competitor-purchase-teardown)"
echo "SKILL_DIR=$SKILL_DIR"; node -v; python3 -V
ls -d ~/Library/CloudStorage/GoogleDrive-* 2>/dev/null || echo "no Google Drive: videos stay local"
```

`record.mjs` and `drive.mjs` need Playwright and Google Chrome. Point `PLAYWRIGHT_FROM` at a folder whose
`node_modules` has `playwright` (a project that already uses it, or `npm i playwright` in a scratch folder).

Ask the owner, once, in one question: which service and start URL, which product(s) and budget, where the personal
inputs come from, and where the summary goes (a repository path, or only the local folder).

## 1. Record

Run it in the background; it keeps running until stopped.

```bash
PLAYWRIGHT_FROM=<folder> node <SKILL_DIR>/scripts/record.mjs <service> <url>    # run_in_background
```

Then tell the owner what to do in the window (sign in, pay) and do the rest yourself with `drive.mjs`:

```bash
PLAYWRIGHT_FROM=<folder> node <SKILL_DIR>/scripts/drive.mjs <service> mark "login start"
PLAYWRIGHT_FROM=<folder> node <SKILL_DIR>/scripts/drive.mjs <service> shot landing
PLAYWRIGHT_FROM=<folder> node <SKILL_DIR>/scripts/drive.mjs <service> text
PLAYWRIGHT_FROM=<folder> node <SKILL_DIR>/scripts/drive.mjs <service> pw "await page.getByRole('button', {name: '시작'}).click()"
```

- `mark` every step boundary (landing, login, input, preview, price list, payment start and end, generation start and
  end, result). The timing table is built from `timeline.log`.
- `shot` every distinct screen: landing, each input step, preview, price list, payment page, confirm dialogs, the
  full result, terms and footer. Number order is the flow order.
- Buy what the owner approved, then use every product the credits cover. Wait for each result to finish before
  moving on; a page that streams in parts is still generating.
- Read the refund policy, terms and footer while the session is open (`text`), and save their text.
- Useful extra test, still normal use: the same inputs under a different name, to see what the name changes.
- When a new tab opens (payment window, social login), `pages` lists it; pass `--page N`.

Stop:

```bash
sh <SKILL_DIR>/scripts/stop.sh <service>
```

Output in `<service>/sessions/<timestamp>/`: `network.har`, `trace.zip`, `timeline.log`, `shots/`, and
`video-location.txt` naming the Drive folder the video moved to (or `video/` if there was no Drive).

## 2. Analyze offline

Read [references/har-analysis.md](references/har-analysis.md). The HAR can be hundreds of MB: run every script with
`python3 -I` and print summaries, not bodies.

```bash
python3 -I <SKILL_DIR>/scripts/har_tools.py index  <har> --out <analysis-dir>
python3 -I <SKILL_DIR>/scripts/har_tools.py scan   <har> --host <service-domain>
python3 -I <SKILL_DIR>/scripts/har_tools.py events <har>
python3 -I <SKILL_DIR>/scripts/har_tools.py calls  <har> --match '<generation-url-regex>'
python3 -I <SKILL_DIR>/scripts/har_tools.py firestore <har> --out <analysis-dir>/firestore-docs.json   # if Firebase
python3 -I <SKILL_DIR>/scripts/har_tools.py costs  <analysis-dir>/firestore-docs.json
```

Save the full results (each report's text, decoded documents) under `<service>/analysis/`, outside the repository.

## 3. Masked summary

Follow [references/summary-template.md](references/summary-template.md). Mask personal data, order ids, user ids and
tokens. Results the product wrote about the owner are summarized by structure and length, not quoted at length.
Things the owner must check on their phone (SMS, 알림톡, email after payment) go under "Not yet recorded" until they
send captures.

If the summary goes into a repository, follow its branch, commit and pull request rules.

## 4. Prompt inference (optional, when asked)

Read [references/prompt-inference.md](references/prompt-inference.md). It works from the output schema, the measured
structure, the model and token counts the service exposes and, if there are two runs, their differences. Draft the
prompt, run it with `gemini_run.py` (or the model the service uses), compare with `compare_outputs.py`, revise, and
write the draft with its test table and limits. Never ask the service for its prompt.

## Explaining to the owner

Explain findings in plain Korean, short sentences, 해요체. Say where each number came from (which document or request
in the HAR) and what was not tested.
