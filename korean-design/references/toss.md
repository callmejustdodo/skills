# Toss (TDS and Toss's sites)

Values read from the public TDS docs (<https://tossmini-docs.toss.im/tds-mobile/>), the Apps in Toss design
guides (<https://developers-apps-in-toss.toss.im>) and the CSS shipped on toss.im, toss.tech, the career
site and tossfeed (2026-12).

Use this as the base for fintech, step-by-step flows and forms, and for marketing pages built on very
large type.

## Licence: reference only

Unlike SEED, Montage and Bezier, TDS is not open. Toss permits TDS, its Figma kit, graphics and icons only inside
Apps in Toss apps, and prohibits copying or modifying them elsewhere.

- Do not install `@toss/tds-*` or copy TDS component code into a project that is not an Apps in Toss app.
  Build the components yourself from the measurements below.
- Do not load, hotlink or bundle **Toss Product Sans**; it is not distributed. Use Pretendard.
- **Tossface** emoji is free to use, including commercially, without modification and with its licence
  text; 3D Tossface images are not usable.
- Use the user's own brand colour in place of Toss blue when they have one. Never present the result as
  Toss's.

## Typography

Toss sets `word-break: keep-all; overflow-wrap: break-word; line-height: 1.5` on the body of every site
checked. Weights in use: 400, 500, 600, 700.

**App scale** (size/line-height in px)

| Token | Size | Use |
|---|---|---|
| T1 | 30/40 | Very large title |
| T2 | 26/35 | Large title |
| sub5 | 24/33 | |
| T3 | 22/31 | Normal screen title |
| T4 | 20/29 | Small title, dialog and sheet titles |
| T5 | 17/25.5 | Body, buttons |
| sub10 | 16/24 | |
| T6 | 15/22.5 | Small body |
| sub11 | 14/21 | |
| T7 | 13/19.5 | Supporting text that need not be read |
| sub12 | 12/18 | |
| sub13 | 11/16.5 | Text that is never read |

Body is 17px, a step larger than the other systems. Line height is 1.5 from 17px down and about
1.33–1.45 for titles. The scale follows the OS larger-text setting, so size in rem.

**Marketing scale** (from toss.im's shipped CSS: desktop size, line-height, weight → size at 768px and
below). The stylesheet also serves older pages, so where this table and the rendered measurements under
"Marketing pages" disagree, the measurements win.

| Desktop | Line-height | Weight | Mobile |
|---|---|---|---|
| 80 | 1.2 | 700 | 44 |
| 64 | 1.28 | 700 | 36 |
| 56 | 1.28 | 700 | 28 |
| 48 | 1.4 | 700 | 28 |
| 40 | 1.4 | 700 | 28 |
| 36 | 1.4 | 600–700 | 24 |
| 32 | 1.4 | 600–700 | 22 |
| 24 | 1.48 | 600–700 | 18 |
| 20 | 1.48 | 600–700 | 17 |
| 18 | 1.6 | 400–600 | 16 |
| 16 | 1.6 | 400–600 | 14 |

In this stylesheet letter-spacing is -0.02em at every size (-0.01em at 14px). On toss.tech, article headings are `#191f28`
and sub-headings `#333d4b`.

## Color

| Step | Grey | Blue | Red |
|---|---|---|---|
| 50 | #f9fafb | #e8f3ff | #ffeeee |
| 100 | #f2f4f6 | #c9e2ff | #ffd4d6 |
| 200 | #e5e8eb | #90c2ff | #feafb4 |
| 300 | #d1d6db | #64a8ff | #fb8890 |
| 400 | #b0b8c1 | #4593fc | #f66570 |
| 500 | #8b95a1 | #3182f6 | #f04452 |
| 600 | #6b7684 | #2272eb | #e42939 |
| 700 | #4e5968 | #1b64da | #d22030 |
| 800 | #333d4b | #1957c2 | #bc1b2a |
| 900 | #191f28 | #194aa6 | #a51926 |

Other 500s: orange `#fe9800`, yellow `#ffc342`, green `#03b26c`, teal `#18a5a5`, purple `#a234c7`.

Observed uses: 900 for headings, 800 for screen and dialog titles and selected tabs, 700 for dialog body,
600 for unselected tabs, 200 for hairlines, 100 for grey backgrounds and section bands. For the steps Toss
does not document, a workable assignment is 500 for hints, 400 for placeholders and disabled text, 50 for
subtle fills.

Translucent greys (for fills and borders over any surface), 50 → 900:
`rgba(0,23,51,.02)`, `rgba(2,32,71,.05)`, `rgba(0,27,55,.1)`, `rgba(0,29,58,.18)`, `rgba(0,25,54,.31)`,
`rgba(3,24,50,.46)`, `rgba(0,19,43,.58)`, `rgba(3,18,40,.7)`, `rgba(0,12,30,.8)`, `rgba(2,9,19,.91)`.

| Semantic | Light | Dark |
|---|---|---|
| Background | #ffffff | #17171c |
| Layered background | #ffffff | #202027 |
| Floating background | #ffffff | #2c2c35 |
| Grey background | #f2f4f6 | #101013 |
| Hairline | #e5e8eb | #3c3c47 |
| Dim | rgba(0,0,0,.2) | rgba(0,0,0,.56) |
| Toast background | rgba(25,31,40,.54) | rgba(217,217,255,.11) |

Weak button fills: primary `#e8f3ff`, danger `#ffeeee`, neutral `#f2f4f6`. The dark solid button is `#4e5968`.
Badges use the 700 step as text on a 16% tint of the same hue. Dark blue500 is `#3485fa`.

## Spacing, radius, shadow

- Screen gutter 24px; 20px around the bottom CTA. Design width 375px. There is no published
  spacing scale.
- Radius: 8, 10, 14, 16 on buttons by size; 24 on dialogs; 28 on bottom sheets; pills on marketing pages.
- Shadow (colour is translucent grey 200–300): tiny `0 1px 3px`, weak `0 2px 30px`, medium `0 16px 60px`.
  Very soft and very wide; most surfaces have none.
- Focus ring: `inset 0 0 0 1.5px #3182f6, 0 0 0 2px #e8f3ff`. Hover and focus transitions 0.2s.

## Components

| Component | Spec |
|---|---|
| Button | xlarge (default): min-height 56, radius 16, padding-x 28, 17px. large: 48, r14, 16, 17px. medium: 38, r10, 16, 15px. small: 32, r8, 10, 13px. Weight 600. Variants `fill` and `weak`; colours primary, dark, danger, light. |
| Button states | Press: a dim layer and scale 0.96. Loading: three dots, width unchanged. |
| Bottom CTA | Fixed to the bottom, padding `0 20px max(20px, safe-area)`, a gradient fade above it. Single, or double with a weak neutral button on the left and primary on the right. Stays above the keyboard. |
| Top (page title) | 24px side padding, 24px gap above and below; title 22px or 28px bold in grey 800; optional subtitle 13, 15 or 17px. |
| List row | Left / contents / right slots; vertical padding 8, 16, 24 (default) or 32; horizontal 24; optional arrow on the right. |
| Divider | 1px full-width hairline, a hairline inset 24px from the left, or a 16px-high grey band between sections. |
| Dialog | Width `calc(100vw - 64px)`, max 320, radius 24, padding about 22. Title 20px bold grey 800; body 15px medium grey 700; 48px buttons. Enters from scale 0.8 over a 20% dim. Two buttons stack when the labels are long. |
| Bottom sheet | Radius 28, floating with 10px side margins, max-height 70% of the screen, handle 48×4 in grey 200, title 20px bold. |
| Toast | 3s (5s with a button), top or bottom, offset to sit above the bottom CTA. |
| Tab | Selected label bold grey 800, others semibold grey 600; scrolling tabs from 4 items. |
| Text field | Box, line, big and hero variants; error state with help text under the field. |

## Screen rules

From the Apps in Toss design guides and Toss's article on error messages:

- Navigation sits at the top of every screen.
- A page title block plus list rows builds most screens. Use list rows where another system would use
  cards.
- Components carry their own padding; stack them with no extra gaps.
- Never open a bottom sheet on entry or on back, and always give a way out.
- The CTA label must let the user predict the next screen.
- The dialog's left button is always 닫기, never 취소.
- A toast disappears in 3–5 seconds, so anything that needs explaining goes in a dialog.

Toss's flows also follow the practice the company is known for, one question or task per screen with a
single bottom CTA; SKILL.md section 3 describes it.

## Marketing pages

Measured in a rendered browser at 1440×900 and 390×844 (2026-12) on toss.im (home), toss.im/service/tosspay
and toss.im/tossface. Toss has two generations of page live: the newer home and product pages, and older
pages such as Tossface. Imitate the newer ones.

**Product page (Toss Pay), the pattern to reuse**

| | Desktop | Mobile |
|---|---|---|
| Hero | No full-screen hero and no CTA. Left-aligned eyebrow 24/33.6 bold `#727780`, `h1` 56/71.68 bold `#1C1F25` at -0.01em, sub-copy 18/28.8 `#4E535C` in a right column, then an image card 1224×560 with 52px radius. | `h1` 32/41.6, eyebrow 20/28, 20px side margins. |
| Sections | 6 sections, padding 120px top and bottom (first 200/120). Content 1224px wide with 108px margins. | Padding 80/80, 20px margins. |
| Type | `h2` 40/56, `h3` 32/44.8, `h4` 24/33.6, `h5` 20/28, body 18/28.8 `#4E535C`; tracking -0.01em. | |
| Layout | A left label column, the text, and an image card on the right. Almost all white, one `#F2F4F7` card. Media radii 52px and 24px. | Not measured. |
| Reveal | Headings appear per character: opacity 0→1, translateY 20px→0, blur 2px→0, 500ms `cubic-bezier(0.22, 1, 0.36, 1)`, 20ms per character, fired when the heading is about 85% down the viewport. | Not measured. |

**Home**

- Hero is an autoplaying muted video in a rounded card (40px radius, inset 16px from the sides and 64px
  from the top, about 90% of the viewport height) on a white page. The headline is 80/96 bold white (40/51.2
  on mobile), set at the bottom of the card. There is no sub-copy and no CTA.
- Desktop is scroll-scrubbed storytelling: the hero card grows to full-bleed as you scroll, then eleven
  chapters play in sticky full-height stages with canvas frame sequences. Mobile is a plain stacked flow with
  ordinary triggered reveals. This is a large production; do not attempt it unless the user asks for it.
- Section type: `h2` 48/61.44 bold `#1C1F25` (36/46.08 on mobile), sub-heads 32/44.8, card titles 20/29.6
  bold, body 16/25.6 `#727780`. Tracking -0.02em throughout.
- Backgrounds run white → `#F5F5F5` → black → white → black, one mood per chapter.
- Reveals: headline words rise about 24px with opacity over 1000ms `cubic-bezier(0.37, 0.31, 0, 1)`, 100ms
  apart; paragraphs rise 40px over 700ms; cards rise with opacity over 800ms, 200ms apart.

**Tossface (older generation)**: full-bleed video hero with a dark gradient, centred 72/93.6 extra-bold white
headline, 20/32 sub-copy, and a blue `#3182F6` pill CTA (74px high, 28px bold). Sections alternate
`#F2F4F6` and white with 100–196px padding inside a 1136px container; blocks rise 60px over 1s.

**Navigation and footer**

- Nav is 64px (56px on mobile): logo, five 16px medium links in `#333840`, and one small CTA ("앱 다운로드",
  36px high, 12px radius, a 5% dark tint, not a solid colour). It is transparent at the top, slides away on
  scroll down, and returns on scroll up with `rgba(255,255,255,0.75)` and a 20px backdrop blur over 0.4s. On
  mobile it stays fixed with the same blur.
- Hovering a nav link dims its siblings to 50% over 0.2s.
- Footer: a bold 28/39.2 tagline on the left and four link columns on the right (14px medium heads, 16px
  semibold links), 32px side padding.

**Copy**

- Headlines are noun phrases or open endings, two lines, no full stop: "몇 번만 누르면 / 끝나는 송금",
  "자산을 관리하는 일은 / 한껏 단순하게". 해요체 is for sub-heads and body.
- `word-break: keep-all` on every heading. The two-line break is deliberate, written as a newline with
  `white-space: pre-line` (occasionally `<br>`), which is the one place manual breaks are used.

**What carries across the newer pages**

- Bold headings with -0.01 to -0.02em tracking in cool near-black (`#1C1F25`), body in `#4E535C` or
  `#727780`. These marketing greys differ slightly from the TDS greys above; pick one set per project.
- Very large media radii (40–52px) and pill or 12px buttons.
- Almost no CTA in the hero on the home and product pages (Tossface has one). The page sells with video, photography, phone mockups and 3D renders, not
  with a button.
- Reduced motion: the home page's scrub and autoplay video kept running with `prefers-reduced-motion`
  emulated. Do not copy that; gate motion on the media query.

## Voice

Toss's writing principles (해요체, active, positive, casual honorifics, no noun stacks) are the backbone of
[ux-writing.md](ux-writing.md).
