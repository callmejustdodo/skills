# Routing

Read this in Step 2. It picks methods from symptoms. Each method's inputs, rubric and outputs are in its
`METHOD.md` under [../books/](../books/).

## Symptom → method

| What the user says or you see | Broken layer | Method |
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
