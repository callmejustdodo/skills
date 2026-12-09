---
name: marketing-books
description: "Pick and run the right marketing-book methods, in the right order, on one real piece of marketing: an offer, a landing page, a pitch, a lead magnet or an outbound email. Bundles seven book methods (Obviously Awesome for positioning, $100M Offers for the offer, StoryBrand for the message, Made to Stick for memorability, Contagious for word of mouth, Scorecard Marketing for quiz lead capture, Predictable Revenue for B2B outbound), so nothing else needs installing. Asks for the facts it needs instead of inventing them, scores the material before and after with each method's own rubric, and writes the revised asset plus a short report. Use when the user says 마케팅 책 스킬로 봐줘, 이 오퍼 더 잘 팔리게 고쳐줘, 랜딩 문구 다듬어줘, 강의 판매 페이지 점검해줘, 왜 안 팔리는지 봐줘, 포지셔닝 잡아줘, 입소문 나게 하고 싶어, 리드 모으는 퀴즈 만들어줘, 콜드메일 써줘, 어떤 마케팅 방법부터 써야 돼, 'which marketing framework should I use', 'make this offer sell better', 'review my landing page copy'. Not for a multi-month growth plan across many frameworks, and not for UI layout (use korean-design or landing-redesign)."
metadata:
  version: 2.0.0
---

# Marketing Books

Seven bestselling marketing books, each turned into a method with a 0–10 rubric. Each is good alone, but a
beginner does not know which one fits the problem, and the order matters: polishing copy for an offer nobody
wants is wasted work. This skill carries all seven and is the router and the editor around them:

- **Diagnose** what is actually wrong with one piece of marketing
- **Route** to the one to three methods that fix that, in dependency order
- **Run** each method on the real material, scored before and after
- **Deliver** the revised asset and a short report the user can act on

## The seven methods

The methods live in [`books/`](books/), taken from [wondelai/skills](https://github.com/wondelai/skills) under
the MIT license ([books/LICENSE](books/LICENSE); provenance in [books/README.md](books/README.md)). Each has a
`METHOD.md` and a `references/` folder for depth. Nothing needs installing.

| Method | Book | Fixes | Produces |
|---|---|---|---|
| [obviously-awesome](books/obviously-awesome/METHOD.md) | April Dunford, *Obviously Awesome* | "People don't get what this is / who it's for" | Positioning canvas, positioning statement |
| [hundred-million-offers](books/hundred-million-offers/METHOD.md) | Alex Hormozi, *$100M Offers* | "Too expensive", "people look but don't buy" | Value-equation rework, bonuses, guarantee, offer name |
| [storybrand-messaging](books/storybrand-messaging/METHOD.md) | Donald Miller, *Building a StoryBrand* | "The copy is about us, not the customer" | BrandScript, one-liner, page sections |
| [made-to-stick](books/made-to-stick/METHOD.md) | Chip & Dan Heath, *Made to Stick* | "Nobody remembers it", too abstract | Headline, core message, concrete proof |
| [contagious](books/contagious/METHOD.md) | Jonah Berger, *Contagious* | "Nobody shares it" | STEPPS ideas, referral or share mechanic |
| [scorecard-marketing](books/scorecard-marketing/METHOD.md) | Daniel Priestley, *Scorecard Marketing* | "No leads", "lead magnet doesn't convert" | Quiz concept, questions, tiered results, follow-up |
| [predictable-revenue](books/predictable-revenue/METHOD.md) | Aaron Ross, *Predictable Revenue* | B2B pipeline is empty or depends on luck | Lead-type mix, cold email sequence, pipeline math |

The `METHOD.md` files were written as standalone skills, so they mention sibling wondelai skills that are not
bundled here (jobs-to-be-done, influence-psychology and others). Treat those as further reading, not steps.

## Step 1 — Get the material and the facts

The skill works on a real asset, never on a description of one. Ask for what is missing, one short message:

1. **The asset**: a URL, a file, or pasted text (sales page, offer, pitch, email, ad copy). If there is none
   yet, the job is to write one, and the facts below matter more.
2. **The goal** in one sentence, and the number that would show it worked (sales, sign-ups, replies).
3. **Who buys**: the customer, and what they use today instead of this.
4. **The offer**: what they get, the price, any guarantee, the deadline if there is one.
5. **Evidence that exists**: results, numbers, testimonials, credentials. Only these may appear as proof.
6. **Channel**: where it runs (Instagram, a landing page, Kakao, email, a sales call).

Read a URL or file yourself before asking about it. Never fill a gap with an invented number, testimonial,
customer quote, scarcity or credential. If a fix needs evidence the user does not have, say what evidence would
unlock it and leave a marked placeholder such as `[후기 필요: 수강생 결과 1개]`.

## Step 2 — Diagnose and route

Read [references/routing.md](references/routing.md), check the asset against its symptom table and pick
**one to three** methods. Default dependency order, earliest broken layer first:

```
positioning → offer → message → memorability → spread / lead capture / outbound
obviously-    hundred-  storybrand-  made-to-       contagious / scorecard-marketing /
awesome       million-  messaging    stick          predictable-revenue
              offers
```

A later layer cannot rescue an earlier broken one, so when positioning or the offer fails, fix it first even if
the user asked for "better copy". Show the plan in three to five lines: which methods, why, in what order, what
each will produce. Wait for a yes or a change before running.

## Step 3 — Run each method

For each method in the plan:

1. Read its `METHOD.md` in full and follow it, not a paraphrase from memory. Open a file from its
   `references/` only when the method points there for the part you are on.
2. Score the **current** asset with the method's own rubric (its `Scoring` section, 0–10).
3. Ask the method's decision questions where the user must choose (category, guarantee type, which desire to
   lead with). Give two or three concrete options and a recommendation.
4. Apply it, and carry the result into the next method: the positioning statement feeds the offer, the offer
   feeds the BrandScript, the BrandScript feeds the headline.
5. Re-score with the same rubric.

When the output is Korean copy, write natural Korean for the channel (해요체 for consumer pages unless the brand
uses another register). If `humanize-korean` is available, offer to run it on the final copy.

## Step 4 — Deliver

Write two things in the user's working folder, reading first and never overwriting (add `-2`, `-3`):

- `marketing-review/<YYYY-MM-DD>-<slug>.md`: the report, from
  [references/report-template.md](references/report-template.md)
- The revised asset itself, in the same form it came in (Markdown copy, an edited file, or an email draft text)

In chat, give: the before → after score per method, the three changes that matter most, the placeholders the
user must fill with real evidence, and the one next step (often: test it, or run the next method in the order).

## Rules

- **Truth over persuasion.** Every claim, number, testimonial, deadline and guarantee must be real and
  deliverable. Fake scarcity and invented reviews are also illegal advertising in Korea (표시광고법).
- **One asset per run.** A request covering a whole business is a longer plan; say so and work one asset at a
  time.
- **Files only.** This skill writes files in the working folder; it never posts, emails, installs anything or
  changes settings.
