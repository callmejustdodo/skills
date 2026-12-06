# Inspector findings: build to avoid them, fix the rest

`inspect.mjs` (taste-skill) checks a real render at 1440, 768 and 390. Build with these rules from the start;
the first round then lists fixes, not a rewrite.

## FAIL → what to do

| Finding | Fix |
|---|---|
| `eyebrow` (small label above a heading) | Delete section labels. Fold real information into the headline or a role line ("강사 · ○○ 리드"). A course name above the hero headline goes into the supporting sentence |
| `hairline` (thin rules between rows) | Separate with space, a filled row (white on paper, `--ui` on night) or scale. Real data tables inside interface fragments may keep their lines |
| `shadow` at rest | Remove. Separate surfaces by tone. Sticky bars may keep theirs |
| `gradient` | Flat colour, or a neutral scrim over a photo. Keep a glow only when the chosen direction is built on it, at most at the open and the close, and say so in the report |
| `covered-text` on phone | Usually the fixed bottom CTA bar passing over a heading mid-scroll; acceptable for sticky UI. Anything else (an image, a chip) must move |
| a drift chip or decoration flagged as an eyebrow | Move it so it no longer sits above the headline |

## WARN → fix or defend

| Finding | Fix |
|---|---|
| `size-count` | At most seven: display, h2, h3, lead, body, UI, small. Map every other size onto these, interface fragments included |
| `palette-cream` | Use a low-chroma paper (#f3f3f1) rather than a yellow cream |
| `glass` | One blurred sticky bar at most; drop blur from cards and form rows |
| `mixed-font-headline` | One face per headline. A price with a small sans unit: move the unit to its own line |
| `outlined-box`, `dashed` | Filled surface instead of a 1px outline; no dashed borders |
| `card-rows` | Do not box a row of stats or features; let numbers and text stand on the ground |
| `no-footage` | Defend when no honest clip exists |
| `font-not-dealt` | Refers to taste-skill's own deal; defend when the face was chosen with `font_compare.py` for the user's direction |
| `off-centre` (a few px) | Usually a scrollbar or a grid fraction; check the screenshot, fix only if visible |

## Bugs seen while building

- A rule like `.quick input { … }` also styles the consent checkbox, which then takes pill padding and drops
  to its own line. Scope it to the text inputs (`.quick-row input`).
- A hero glow behind a sticky nav shows a hard edge where the nav ends. Make the nav `position: fixed` over the
  hero and pad the hero by the nav height.
- Counters animated with GSAP are photographed mid-count by the inspector ("2,499만 원"). Not a bug; check
  the final value in the browser pane.
- Ambient floating elements: hide them below the width where they overlap the content, and stop the animation
  under `prefers-reduced-motion`. `audit_motion.py` flags `ease-in-out` on them; a sine curve
  (`cubic-bezier(0.37, 0, 0.63, 1)`) says the same thing.
- Transitions on `box-shadow` are flagged by `audit_motion.py`; transition `border-color` or `background-color`.
- Live dates (D-day, next session) and clocks: compute in `Asia/Seoul`, and write what to show after the date
  passes ("오늘 개강", "1기 진행 중").
- Text written for desktop layout ("오른쪽 화면은…") is wrong on phones where it stacks; use neutral wording.
