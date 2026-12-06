# Directions: contract, boards and the question

## The contract

Every direction states:

- **Name**: two to four Korean words the user can say back ("강사 포스터", "일하는 화면", "1기 초대장").
- **Idea**: what the first screen shows and what the visitor should feel or do.
- **References**: the 2–3 rendered sites and the one 21st section it borrows from, with the move taken from each.
- **Differences**: at least two axes from the list below where it differs from the other two.
- **Risk**: the asset it depends on, the reading problem it may cause, the visitor it may lose.
- **Best fit**: the traffic or situation where it wins.

Axes that count (pick two or more per direction):

| Axis | Examples |
|---|---|
| Hero subject | a person, the product's output, a type poster, a photograph of the place |
| Density | one idea per screen vs. many facts per screen |
| Ground | night, paper, photo, saturated field |
| Headline type | heavy sans, light serif, condensed display |
| Where the action sits | form in the hero, form only at the end, a qualifier question that leads to the form |
| Narrative order | person → proof → offer, output → how → person, invitation → who → what |
| Section mechanics | sticky index beside a scrolling column, alternating bands, rows like a printed programme |

What stays fixed for all three: facts, logo, form fields and endpoint, body typeface for long text,
accessibility (contrast, focus, reduced motion), phone layout.

Recommend the one that fits the audience and the assets that really exist. A direction that needs a
high-resolution portrait the project does not have is a risk to name, not a reason to stop.

## Worked example (an AI course's cohort waitlist page)

| | A. 강사 포스터 | B. 일하는 화면 | C. 1기 초대장 (chosen) |
|---|---|---|---|
| Idea | Instructor photo and a giant name; career and results as CV rows; a revenue-range question leads to the form | The first screen runs a tax-invoice table that the agent processes; one agent per screen | Night ground with a blue light, a serif headline, the waitlist taken right in the hero, an invitation card to close |
| References | danmall.com (portrait + giant name, revenue picker), noahstokes.com (CV columns), primer.com (rows with photos), 21st Duotone Team Roster | ramp.com/accounts-payable (headline left, live invoice table right), v7labs.com/go (light serif, wide space), hugo.ai (product card on dark), 21st Process Timeline | peerscale.com (black, blue glow, two-colour serif headline, white second screen with a monochrome photo), agentcard.sh, parloa.com, hugo.ai second screen, 21st Waitlist Hero |
| Risk | Needs an original high-resolution portrait | Can read as a SaaS ad rather than a course | Less information up front; Korean serif is weaker at small sizes |
| Fit | The instructor's name is the reason to buy | Owners who cannot picture what an agent does | Warm traffic from a network or community |

Measured from the renders (Image Deep Research): Peerscale heading Feature Display 84px on #000 with #5c5fff;
V7 Martina Plantijn Light 54px; Ramp Lausanne 64px on white 98.8%.

## Board spec

`.redesign/boards.json`, paths relative to that file:

```json
{
  "boards": [
    {
      "id": "C",
      "title": "C. 1기 초대장",
      "subtitle": "검은 바탕에 명조 제목, 첫 화면에서 바로 대기명단을 받습니다. 섹션 수를 줄이고 흑백 사진으로 분위기를 냅니다.",
      "tiles": [
        {"image": "idr/c/s01/top.png", "caption": "peerscale.com 첫 화면", "note": "검정 바탕, 파란 빛, 두 색으로 나눈 명조 제목"},
        {"image": "idr/c/s01/y900.png", "caption": "peerscale.com 두 번째 화면", "note": "흰 바탕으로 바뀌며 흑백 사진 한 장"},
        {"image": "21st/waitlist-hero.png", "caption": "21st · Waitlist Hero", "note": "가운데 제목 바로 아래 입력칸"}
      ]
    }
  ]
}
```

Six tiles per board (two rows of three) reads well. The note says the move to take, in plain Korean.

## The message and the question

```
**C. 1기 초대장** (Peerscale, Agentcard, Parloa + 21st Waitlist Hero)
- 첫 화면: …
- 이어지는 내용: …
- 위험: …
```

Then one line on what all three keep, the recommendation with its reason, and `AskUserQuestion` with three
options (recommended first, label ending in "(Recommended)", description naming the references).
