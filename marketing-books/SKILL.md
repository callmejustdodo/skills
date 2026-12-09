---
name: marketing-books
description: "Pick and run the right marketing-book skills, in the right order, on one real piece of marketing: an offer, a landing page, a pitch, a lead magnet or an outbound email. Routes between seven wondelai skills (obviously-awesome for positioning, hundred-million-offers for the offer, storybrand-messaging for the message, made-to-stick for memorability, contagious for word of mouth, scorecard-marketing for quiz lead capture, predictable-revenue for B2B outbound), checks which are installed and offers the install, asks for the facts it needs instead of inventing them, scores the material before and after with each skill's own rubric, and writes the revised asset plus a short report. Use when the user says 마케팅 책 스킬로 봐줘, 이 오퍼 더 잘 팔리게 고쳐줘, 랜딩 문구 다듬어줘, 강의 판매 페이지 점검해줘, 왜 안 팔리는지 봐줘, 포지셔닝 잡아줘, 입소문 나게 하고 싶어, 리드 모으는 퀴즈 만들어줘, 콜드메일 써줘, 어떤 마케팅 스킬부터 써야 돼, 'which marketing skill should I use', 'make this offer sell better', 'review my landing page copy'. Not for a multi-month growth plan across many frameworks (use wondelai's grow-business or improve-business journeys), and not for UI layout (use korean-design or landing-redesign)."
metadata:
  version: 1.0.0
---

# Marketing Books

Seven wondelai skills each carry one bestselling marketing book as a method. Each is good alone, but a
beginner does not know which one fits the problem, and the order matters: polishing copy for an offer
nobody wants is wasted work. This skill is the router and the editor around them:

- **Diagnose** what is actually wrong with one piece of marketing
- **Route** to the one to three skills that fix that, in dependency order
- **Run** each skill on the real material, scored before and after
- **Deliver** the revised asset and a short report the user can act on

## The seven skills

| Skill | Book | Fixes | Produces |
|---|---|---|---|
| `obviously-awesome` | April Dunford, *Obviously Awesome* | "People don't get what this is / who it's for" | Positioning canvas, positioning statement |
| `hundred-million-offers` | Alex Hormozi, *$100M Offers* | "Too expensive", "people look but don't buy" | Value-equation rework, bonuses, guarantee, offer name |
| `storybrand-messaging` | Donald Miller, *Building a StoryBrand* | "The copy is about us, not the customer" | BrandScript, one-liner, page sections |
| `made-to-stick` | Chip & Dan Heath, *Made to Stick* | "Nobody remembers it", too abstract | Headline, core message, concrete proof |
| `contagious` | Jonah Berger, *Contagious* | "Nobody shares it" | STEPPS ideas, referral or share mechanic |
| `scorecard-marketing` | Daniel Priestley, *Scorecard Marketing* | "No leads", "lead magnet doesn't convert" | Quiz concept, questions, tiered results, follow-up |
| `predictable-revenue` | Aaron Ross, *Predictable Revenue* | B2B pipeline is empty or depends on luck | Lead-type mix, cold email sequence, pipeline math |

What each one asks, how it scores and its fallback method are in [references/routing.md](references/routing.md).
Read it before Step 3.

## Step 1 — Check the skills

Look for each of the seven, in this order: the session's available skills list, `./.claude/skills/<name>/`,
`~/.claude/skills/<name>/`, `~/.agents/skills/<name>/`. Report which are present.

If some are missing and the user wants them, show this command and run it **only on a yes**, from the folder
where they will use the skills (it installs into that project, not globally):

```bash
npx -y skills add wondelai/skills --skill obviously-awesome storybrand-messaging contagious made-to-stick scorecard-marketing predictable-revenue hundred-million-offers --agent claude-code -y
```

Name only the missing skills in `--skill`. A newly installed project skill loads when Claude Code is started
again in that folder; say so. If the user declines or the install fails, carry on in **fallback mode**: run the
phase from the brief in `references/routing.md` and say which mode each step used.

## Step 2 — Get the material and the facts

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

## Step 3 — Diagnose and route

Score the asset quickly against the symptom table in [references/routing.md](references/routing.md) and pick
**one to three** skills. Default dependency order, earliest broken layer first:

```
positioning → offer → message → memorability → spread / lead capture / outbound
obviously-    hundred-  storybrand-  made-to-       contagious / scorecard-marketing /
awesome       million-  messaging    stick          predictable-revenue
              offers
```

A later layer cannot rescue an earlier broken one, so when positioning or the offer fails, fix it first even if
the user asked for "better copy". Show the plan in three to five lines: which skills, why, in what order, what
each will produce. Wait for a yes or a change before running.

## Step 4 — Run each skill

For each skill in the plan:

1. Load the skill (or its fallback brief) and follow its method, not a paraphrase from memory.
2. Score the **current** asset with that skill's own rubric (each wondelai skill has a 0–10 `Scoring` section).
3. Ask the skill's decision questions where the user must choose (category, guarantee type, which desire to
   lead with). Give two or three concrete options and a recommendation.
4. Apply it, and carry the result into the next skill: the positioning statement feeds the offer, the offer
   feeds the BrandScript, the BrandScript feeds the headline.
5. Re-score with the same rubric.

When the output is Korean copy, write natural Korean for the channel (해요체 for consumer pages unless the brand
uses another register). If `humanize-korean` is available, offer to run it on the final copy.

## Step 5 — Deliver

Write two things in the user's working folder, reading first and never overwriting (add `-2`, `-3`):

- `marketing-review/<YYYY-MM-DD>-<slug>.md`: the report, from
  [references/report-template.md](references/report-template.md)
- The revised asset itself, in the same form it came in (Markdown copy, an edited file, or an email draft text)

In chat, give: the before → after score per skill, the three changes that matter most, the placeholders the user
must fill with real evidence, and the one next step (often: test it, or run the next skill in the order).

## Rules

- **Truth over persuasion.** Every claim, number, testimonial, deadline and guarantee must be real and
  deliverable. Fake scarcity and invented reviews are also illegal advertising in Korea (표시광고법).
- **One asset per run.** A request covering a whole business is a journey: point to wondelai's
  `grow-business`, `improve-business` or `create-business` instead.
- **Ask before installing, sending or publishing.** This skill writes files only; it never posts, emails or
  changes settings.
- **Say the mode.** For every step, state whether the real skill or the fallback brief ran.
