# Routing and fallback briefs

Read this in Step 3. The first table picks skills from symptoms. Each section after it gives the inputs the
skill needs, how it scores, what it produces and the fallback brief to use when the skill is not installed.

The scoring summaries follow each skill's own `Scoring` section in
[wondelai/skills](https://github.com/wondelai/skills) (MIT). When the installed skill is present, its rubric wins
over the summary here.

## Symptom → skill

| What the user says or you see | Broken layer | Skill |
|---|---|---|
| "사람들이 이게 뭔지 몰라요", the page explains features but not what it is; "for everyone" | Positioning | `obviously-awesome` |
| Compared to the wrong thing ("유튜브에 다 있는데"), category unclear | Positioning | `obviously-awesome` |
| "비싸다는 말을 들어요", discounts to sell, no guarantee, no reason to act now | Offer | `hundred-million-offers` |
| Visitors read but don't buy, the offer is a list of contents (강의 12개, 자료 PDF) | Offer | `hundred-million-offers` |
| Copy starts with "저희는", the brand is the hero, no single clear CTA | Message | `storybrand-messaging` |
| No one-liner, sales/marketing describe it differently | Message | `storybrand-messaging` |
| "기억을 못 해요", abstract claims (최고의, 혁신적인), no concrete example | Memorability | `made-to-stick` |
| Pitch deck or headline that doesn't land | Memorability | `made-to-stick` |
| Good product, nobody shares or refers it | Spread | `contagious` |
| Needs leads, PDF lead magnet converts poorly, no way to qualify leads | Lead capture | `scorecard-marketing` |
| B2B, pipeline empty or depends on referrals and luck, writing cold emails | Outbound | `predictable-revenue` |

Typical routes:

- **"Make my course / product offer sell better"**: `hundred-million-offers` → `storybrand-messaging` →
  `made-to-stick` (add `obviously-awesome` first if the audience is unclear)
- **"Rewrite my landing page"**: `storybrand-messaging` → `made-to-stick`
- **"New product, don't know how to describe it"**: `obviously-awesome` → `storybrand-messaging`
- **"Need more leads"**: `scorecard-marketing`, after the offer it leads to scores 6 or more
- **"B2B sales are lumpy"**: `predictable-revenue`, with `hundred-million-offers` if replies say "too expensive"
- **"Want it to spread"**: `contagious`, only once the offer itself is worth talking about

## obviously-awesome — positioning

- **Needs**: what customers would use if this didn't exist; what this has that those don't; who cares most.
- **Scores**: 0–10 by how many of the positioning components are defined and agree (alternatives, unique
  attributes, value, best-fit customers, market category); 9–10 when customers get it immediately.
- **Produces**: positioning canvas and the line "For [target], [product] is the [category] that [key value]."
- **Fallback brief**: list the real alternatives (including "do nothing" and "YouTube for free"). List
  attributes only this has. Turn each into the value it gives. Pick the customers who care most about that value.
  Choose the category that makes that value obvious. Write the positioning statement from those five.

## hundred-million-offers — the offer

- **Needs**: the dream outcome, proof it is achievable, how long it takes, what effort it costs, price,
  guarantee, real bonuses.
- **Scores**: about 1.4 points per yes on seven checks (high perceived value vs price, risk reversed, honest
  scarcity or urgency, named bonuses with value, a bundle unlike alternatives, a clear name, a starving crowd).
- **Produces**: value-equation rework, bonus stack, guarantee, urgency that is true, offer name.
- **Fallback brief**: Value = (dream outcome × perceived likelihood) ÷ (time delay × effort). Raise the top with
  outcomes and proof; cut the bottom with templates, done-for-you parts and faster first results. Turn each
  obstacle the buyer will hit into a bonus that solves it. Reverse risk with a guarantee the user can honour.
  Name the offer for the outcome and the audience. Never invent scarcity.

## storybrand-messaging — the message

- **Needs**: the one thing the customer wants, their external / internal / philosophical problem, why the user is
  a credible guide, the steps to buy, the main CTA, what success and failure look like.
- **Scores**: 1 point per satisfied diagnostic row (seven) plus up to 3 for a one-liner a listener can repeat
  after one hearing.
- **Produces**: BrandScript (SB7), one-liner, page section order (header, stakes, value, guide, plan, CTA).
- **Fallback brief**: the customer is the hero, the brand is the guide. Name one desire, the three levels of
  problem, show empathy and authority, give a three-step plan, one direct CTA, and paint both success and the
  cost of doing nothing. Write the one-liner: problem → solution → result.

## made-to-stick — memorability

- **Needs**: the one thing people must remember, and the concrete stories or numbers that exist.
- **Scores**: each SUCCESs trait 1–10, total 6–60 (50+ very sticky, under 20 won't stick).
- **Produces**: core message, headline options, concrete examples replacing abstract claims.
- **Fallback brief**: find the core (if they remember one thing). Make it unexpected by breaking a guess. Make it
  concrete: a person, a number, a before-and-after. Make it credible with a detail the reader can check. Make it
  emotional for one person, not the masses. Tell it as a short story. Fight the curse of knowledge: no jargon.

## contagious — word of mouth

- **Needs**: who already loves it and why, where the product is visible, what everyday moment relates to it.
- **Scores**: six STEPPS drivers, 0–2 each (raw 0–12, mapped to 0–10).
- **Produces**: share mechanics, triggers, a referral idea, a story with the brand built in.
- **Fallback brief**: social currency (sharing makes the sharer look good), triggers (an everyday cue), emotion
  (high-arousal: awe, excitement, not sadness), public (visible use), practical value (useful to pass on),
  stories (the brand inside a tale people retell). Strengthen two or three, not all six.

## scorecard-marketing — quiz lead capture

- **Needs**: the score the audience wants to know about themselves, the categories it breaks into, what each
  result tier should do next.
- **Scores**: six diagnostic rows, `round(passed / 6 × 10)`.
- **Produces**: concept hook and landing copy, 10–15 yes/no questions in three to five categories, a few
  qualifying questions, result text per tier with its own CTA, a follow-up sequence per tier.
- **Fallback brief**: hook on a score they want ("나는 몇 점짜리 강사일까?"), moving-toward hooks beat fear. Ask for
  the email before the result. Score by category. Give each tier different insight and a different next step.
  Follow up by tier.

## predictable-revenue — B2B outbound

- **Needs**: who the ideal customer is, deal size, who prospects and who closes today, current pipeline numbers.
- **Scores**: 2 points each for five checks (prospecting split from closing, defined outbound process, a
  three-month pipeline forecast, known mix of seeds/nets/spears, a standard handoff).
- **Produces**: ideal customer profile, a short referral-style cold email sequence, pipeline math to the target.
- **Fallback brief**: separate finding leads from closing them. Write short, plain cold emails that ask to be
  pointed to the right person rather than for a meeting. Qualify with authority, need, urgency, money. Work back
  from the revenue target to the meetings and emails it needs.
