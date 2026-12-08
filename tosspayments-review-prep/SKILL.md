---
name: tosspayments-review-prep
description: "Prepare a business for Toss Payments (토스페이먼츠) PG contract and card-company review: read the contract-guidance email, audit the website against the review requirements (products, prices, refund policy, service period, footer business information, payment window), interview the user for the answers the contract team asks for, build the 결제경로 PPT from screen captures, and save the reply as a Gmail draft (never sends). Use when the user got the 토스페이먼츠 신규 계약 안내 email or asks: 토스페이먼츠 심사 준비해줘, PG 심사 준비, 카드사 심사 준비, 결제경로 파일 만들어줘, 토스페이먼츠 계약 메일 회신 써줘, 전자결제 입점 심사, 'prepare for Toss Payments review'. Not for integrating the payment widget in code or for other PG companies."
metadata:
  version: 1.3.0
  openclaw:
    category: "productivity"
    requires:
      bins:
        - uv
---

# Toss Payments Review Prep

Get a merchant through Toss Payments' contract review and the card-company review that follows, with as few rejections as possible. Each rejection costs another 3 to 5 business days for a reply, and an application with no reply for a month is cancelled.

You produce three things:

1. A **gap report**: every review requirement marked pass, fail or unknown, with evidence from the live site.
2. The **결제경로 PPTX** built from screen captures.
3. A **reply to the contract email**, saved as a Gmail draft with the PPTX attached. The user sends it.

## Rules

- **Never send.** The reply is a draft. Never run `+reply` or `+send` without `--draft`, and never call `drafts.send`.
- **Never invent an answer.** Product description, highest price, service period, integration route and business details come from the user or from what you read on the site. Ask when you do not know.
- **Keep credentials out of the conversation.** The reply and the PPTX cover need a test account. Leave `[직접 입력]` in both and have the user type the ID and password in. Do not ask for them in chat. Never ask for card numbers, resident registration numbers or business documents either.
- **Never complete a payment.** Captures stop at the payment window (see [payment-path.md](references/payment-path.md)).
- **The user's email wins.** [requirements.md](references/requirements.md) records the requirements on the dates it names. When the user's email or its attached guide differs, follow those and say what differed.
- **Report, do not fix, unless asked.** Site problems go in the gap report with the exact change needed. Edit the user's site code only when they ask.

Talk with the user in their language. The reply email is Korean.

## Workflow

### 1. Read the contract email

With `gws` (authenticate with `gws auth login`), find the email and read it:

```bash
gws gmail users messages list --params '{"userId":"me","q":"from:contract@tosspayments.com","maxResults":10}'
gws gmail +read --id <message-id> --headers
```

Without `gws`, ask the user to paste the email. If the user has no contract email but a "토스페이먼츠 PG 구축" notice from a Toss Payments Slack channel, they are on the Slack onboarding route: read section H of [requirements.md](references/requirements.md), take the notice in place of the email, and skip the deadline check unless the notice gives one. Record:

- 상호명, 상점아이디(MID), and the payment methods applied for.
- The questions asked, in Toss Payments' own numbering. Compare them with section A of [requirements.md](references/requirements.md).
- The attachments. The 결제경로 guide comes as a PDF; ask before downloading it, then read it (it is mostly images, so render the pages and look at them).
- **The deadline.** Check whether the thread already has a reply from the user (`gws gmail users threads get`). The application is cancelled after one month without a reply, counted from the latest Toss Payments message the user has not answered. Tell the user that date at the start. If it has passed, say the application may already be cancelled and that the reply should ask whether it can continue.

### 2. Audit the site

Ask for the service URL if the email or the conversation does not give it. Open it in a browser and walk the path a reviewer walks, as a guest: main page → product → order → payment window. Read the footer, the product pages, the terms and the refund policy.

Go only as far as you can without submitting anything. If reaching the payment window needs a sign-up, an order form with personal details, or anything that creates an order, stop there and ask the user to walk that part and tell you what they see, or to say what test data you may enter. Never enter a real person's details or a card number.

Mark every item in sections B and C of [requirements.md](references/requirements.md) as pass, fail or unknown, each with evidence: the URL and the text you saw. Two checks need the user:

- **C11, footer against the 사업자등록증.** Ask the user to read the five values from their 사업자등록증 against what you found on the site, value by value. Spacing, `(주)` against `주식회사`, and an old address are the usual mismatches.
- **C3, final prices.** Ask whether the prices on the site are the real selling prices.

If the site is a local project not yet deployed, audit the code and the local build, and say that the reviewer needs a public URL.

### 3. Interview for the answers

Ask only for what steps 1 and 2 did not answer, a few questions at a time:

- What is sold, to whom, and how it is delivered (A3).
- The highest single payment amount (A4).
- The longest delivery time or service period (A6). Check it against limits B1 to B3 and tell the user at once if it crosses one, because that decides whether the contract is possible at all.
- Whether guests can buy; if not, that a test account that is not a social login is needed (A5).
- App or not, and the store or APK link (A7).
- Direct integration, or a hosting company and which one (A8). If the user integrates through a hosting company, tell them this email is for direct integration and the hosting company has its own application route, and answer "N" with the company's name in the reply so the contract team can redirect them.
- Sole proprietor or corporation, to list the documents in section D.
- On the Slack onboarding route, also: 업종, expected sales and the settlement limit, average 객단가, and the payment methods and services wanted (H2, H7 to H10). Say that the settlement limit defaults to 1천만 원 when no figure is given, so the user decides it instead of getting the default by silence. Before they choose, explain what the limit, the collateral and the insurance are and give a rough collateral and premium figure from H12 to H16, marked as an estimate.
- Whether a 통신판매업 신고 has been filed. It is not needed to apply; when the user asks or has no number, explain section G: the PG contract usually comes first, and who is exempt.

### 4. Give the gap report

Before building anything, show the report in the conversation:

- The deadline and the days left.
- **Blockers**: limits in section B that are crossed.
- **Fix before replying**: failed items, each with its ID, what you saw, and the exact change (for example, the footer line to add).
- **Unknown**: what you could not verify and what the user must check.
- **Ready**: passed items in one line.
- The documents to prepare (section D) and the rules during review (E4, E5).

If anything is failed, ask whether the user will fix it first. Reply only when the site is ready: the reviewer opens the site right after the reply. Recheck fixed items on the live site instead of taking the user's word.

### 5. Build the 결제경로 PPTX

Follow [payment-path.md](references/payment-path.md): write a shot list from the site's real pages, have the user take whole-screen captures in order, check every capture yourself, write the manifest and run:

```bash
uv run <skill-dir>/scripts/build_payment_path.py manifest.json 결제경로.pptx
```

Save the captures, manifest and PPTX in a folder the user names, or `tosspayments-review/` in the current project. If that project is a Git repository, tell the user the folder holds business information and should stay out of Git.

### 6. Draft the reply

Fill [reply-template.md](references/reply-template.md) and show the full text. After the user approves it, save it as a draft in the same thread:

```bash
gws gmail +reply --message-id <message-id> --body "<reply>" --attach 결제경로.pptx --draft
```

Without `gws`, give the text for the user to paste. On the Slack onboarding route there is no thread to reply to: fill the second template in reply-template.md and give it as text for the user to post, and never post to Slack yourself. Then tell the user what is left for them, in order: type the test account into the draft and the PPTX cover, check the attachment, send, and upload the business documents through the link in the contract team's edit-permission email.

### 7. After sending

Tell the user what happens next and what not to touch: the contract team answers in about 3 to 5 business days, card-company review takes about 10 to 14 days, and during it the footer, categories, guest payment methods and sale status must stay as submitted (E4, E5). Progress is in 상점관리자 → 이용정보 → 결제·부가서비스.

When a rejection or a follow-up question arrives, read that email first and rerun only the affected steps.

## Tests

```bash
uv run --with python-pptx --with pytest python -m pytest -q tosspayments-review-prep/tests
```

## See also

- [requirements.md](references/requirements.md): the review checklist with IDs, limits, documents and timeline.
- [payment-path.md](references/payment-path.md): capture rules, slide order and the manifest format.
- [reply-template.md](references/reply-template.md): the reply to the contract team.
