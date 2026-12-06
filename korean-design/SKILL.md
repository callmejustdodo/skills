---
name: korean-design
description: "Design and build Korean-language product UI the way Korean products are actually made: Hangul typography (Pretendard, word-break: keep-all, line-height and tracking for Hangul), layout and component patterns taken from Toss (TDS and Toss's sites), Daangn SEED, Wanted Montage and Channel Talk Bezier with their real token values, 해요체 UX writing, and Korean formats (원, dates, phone numbers, addresses). Includes a checker script for the mistakes that make a Korean screen look translated. Use whenever the UI text is Korean or the audience is Korean and the user asks to design, build, restyle or review a screen, page, component or landing page: 한국어 UI 만들어줘, 한국 서비스처럼 디자인해줘, 토스 스타일로, 토스처럼, 당근 느낌으로, 원티드 같은 톤으로, 채널톡 같은 어드민으로, 한글 타이포 잡아줘, 줄바꿈이 이상해, 문구 다듬어줘, 해요체로 바꿔줘, or 'make this look like a Korean app'. Also use before writing any Korean UI copy (buttons, errors, empty states, toasts). Not for traditional Korean aesthetics (단청, 오방색), print or editorial layout, or long-form prose editing (use humanize-korean)."
metadata:
  version: 1.1.0
---

# Korean Design

Korean product UI has its own conventions, and a screen built with English-language defaults reads as
translated even when every word is correct: lines break in the middle of words, headings are tracked for
Latin, buttons say 확인 and 취소, and errors end in ~습니다. This skill replaces those defaults with what
Toss, 당근, 원티드 and 채널톡 ship.

Runs: pick a base system → set Hangul typography → lay out with the shared patterns → write the copy →
format Korean data → check.

## 1. Pick a base system

Pick one and take its tokens whole. Mixing scales from two systems is how a screen ends up with neither's
rhythm. If the project already has a design system, keep it and apply only sections 2, 4, 5 and 6.

| Base | Pick it for | Character | Reference |
|---|---|---|---|
| Toss | Fintech, forms and flows, one task per screen, marketing pages with large type | Blue `#3182F6` on blue-tinted greys, 17px body, big bold titles, one bottom CTA. Reference only: TDS itself is licensed for Apps in Toss alone, so rebuild from the measurements | [references/toss.md](references/toss.md) |
| 당근 SEED | Mobile-first consumer apps: local, community, marketplace, chat | Near-black CTAs with orange `#FF6600` kept for brand moments, tight type scale, friendly | [references/seed.md](references/seed.md) |
| 원티드 Montage | Web products, recruiting, content and marketing sites, anything desktop-first with room to breathe | Blue `#0066FF`, full display scale with per-size tracking, translucent neutrals | [references/montage.md](references/montage.md) |
| 채널톡 Bezier | Dense desktop software: B2B SaaS, admin consoles, inboxes, dashboards, settings | 14px base text, 36px controls, 28px nav rows, translucent-black neutrals, indigo `#6157EA` | [references/bezier.md](references/bezier.md) |

If the user names one ("토스처럼"), use it. Otherwise choose from the product type and say which you
chose in one line. Read the chosen reference file before writing any CSS.

These systems are references for structure and values. SEED and Bezier (Apache-2.0) and Montage (MIT) may
be installed and used as libraries; TDS may not be used outside Apps in Toss, so take its measurements and write the
components yourself. Use the user's own brand colour in the brand slot when they have one. Never use
another company's logo, mascot, name or brand-only font (Toss Product Sans), and never present the result
as made by or affiliated with Toss, 당근, 원티드 or 채널톡.

## 2. Hangul typography

These hold whichever base you picked.

```css
:root {
  font-family: "Pretendard Variable", Pretendard, -apple-system, BlinkMacSystemFont, system-ui,
    "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", sans-serif;
  word-break: keep-all;        /* break between 어절, never inside one */
  overflow-wrap: anywhere;     /* long URLs and English still wrap */
  -webkit-font-smoothing: antialiased;
}
h1, h2, h3 { text-wrap: balance; }
p { text-wrap: pretty; }
.num { font-variant-numeric: tabular-nums; }
```

Load Pretendard from its CDN or self-host it (OFL, free for commercial use):

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" />
```

- **Line breaks.** `word-break: keep-all` on every Korean text container. Without it the browser breaks
  after any syllable, which is the most visible sign of an untuned Korean page. Do not insert `<br>` to fix
  a wrap at one width; fix the container width or use `text-wrap: balance`. A deliberate `<br>` in a hero
  headline is fine when it is hidden or re-checked at mobile width.
- **Line height.** Hangul fills the whole em box, so it needs more leading than Latin. Titles 1.3–1.4, UI
  text 1.4–1.5, long reading text 1.6–1.7. Only display headlines of 48px and more may go down to 1.2, and single-line labels in dense tools to about
  1.3 (Bezier's 14/18).
- **Tracking.** Large Hangul looks loose and wants slight negative tracking: about -0.02em to -0.03em from
  24px up, around -0.01em at 18–22px, 0 for body. Never tighter than -0.04em. Positive tracking is
  only for small text and stays under +0.03em (Montage does this below 17px); never letter-space Korean the
  way Latin capitals are spaced.
- **Weight.** Hierarchy comes from weight and size, with fewer sizes than a Latin layout would use. Use
  400, 500 (or 600) and 700. Titles are bold; a 700 title over 400 body in the same grey family is the
  standard pairing. Avoid weights under 400 for Korean on screen.
- **No italics, no justify.** Hangul has no italic, so browsers fake a slant. Emphasise with weight or
  colour. Justified text stretches the gaps between 어절; align left.
- **Size.** Body 15–17px on mobile and 16px on desktop; 14px as the base in dense desktop tools. Captions stop at 12px (11px for a timestamp at
  most). Hangul is denser than Latin and becomes unreadable sooner.
- **Line length.** 20–35 Hangul characters per line for reading text (about `max-width: 34em` at most on
  desktop, since one Hangul glyph is one em wide).
- **Colour.** Body text is never pure black. The consumer systems use a near-black with a cool tint
  (`#191F28`, `#1A1C20`, `#171719`) and two or three lighter greys for hierarchy.
- **Mixed text.** Numbers and units sit tight to Hangul: `3,000원`, `12개`, `5분 전`, `1만 2천 원` only in
  prose. English product names keep their own spelling. Put no space before a particle: `Toss를`.

## 3. Layout and component patterns

What the systems share, and what makes a screen read as Korean-made.

**Mobile screens**

- **One thing per screen.** A step asks for one decision or one input. The title says it as a sentence
  ("어떤 계좌로 보낼까요?"), set large (22–26px bold) at the top left, with an optional one-line grey
  description under it.
- **One primary CTA, at the bottom.** A full-width button 48–56px high, fixed above the safe area, with
  16–20px side margins and 12–16px radius. It is disabled until the screen is valid. A secondary action is a
  text button above it or a weak-fill button beside it, never a second solid.
- **Bottom sheets before dialogs.** Choices, confirmations and short forms slide up from the bottom
  (top radius 24–32px, grabber, max-width 480px). Centre dialogs are for interruptions that need a decision.
- **List rows, not cards, for sets of things.** Rows are 16–20px padded with a 16px title and a 13–14px
  grey detail, separated by spacing or a hairline. Group sections with a thick `#F2F4F6`-style band or
  16–24px of space.
- **Screen gutter 16–24px** (SEED 16, Montage 20, Toss 24), 4px spacing grid, touch targets 44px or more.
- **Feedback is a toast** near the bottom, dark, 1 line, gone in 3 seconds.

**Web and landing pages**

- **Large bold headline, short.** 48–56px at weight 700 on desktop (up to 80px for a hero), 32–40px on
  mobile, two lines at most, written as a noun phrase or an open ending with no full stop. 해요체 belongs in
  the sub-copy and body. A deliberate two-line break in a headline is the one place for a manual line break.
- **One message per section**, with a lot of vertical space (120px above and below on desktop, 80px on
  mobile), content width 1040–1224px, 20px side margins on mobile.
- **Product imagery carries the page**: video, photography, phone mockups, real UI, 3D renders, in cards
  with very large radii (24–52px). Avoid stock photos and decorative gradients. Give the hero
  one CTA, a single pill or 12px-radius button; Toss's own home and product heroes carry none, which works
  only for a brand people already know.
- **Quiet nav**: 56–64px, transparent at the top, translucent white with a backdrop blur once scrolled, with
  one small low-contrast CTA.
- **Reveals are short and soft**: text rises 20–40px with opacity over 500–800ms on an ease-out curve such
  as `cubic-bezier(0.22, 1, 0.36, 1)`, staggered 100–200ms between items, fired when the element is about 85%
  down the viewport. Gate all of it on `prefers-reduced-motion`. Scroll-scrubbed video or canvas sequences
  (Toss's home page) are a separate production; build them only when asked.

**Dense desktop tools**

- **Small and even.** 14px base text, 36px controls, 28–34px rows, 20px icons, 6–8px gaps. Density comes
  from short rows and tight gaps, not from text under 12px.
- **Shell** (a suggestion; Bezier publishes no layout tokens): a left sidebar of 28px navigation rows grouped under 13px bold section labels, a content area
  with a slim header, and dividers of 1px black at 8%. The active item is a 10% tint of the action colour
  with text in that colour.
- **One primary button per view**, at medium size; everything else is a tinted secondary or a transparent
  tertiary button. Large buttons are for signup and invite flows only.
- **Dialogs and popovers replace bottom sheets** on desktop; toasts sit in a bottom corner.
- **Labels are noun phrases** (table headers, menu items, field labels); messages are 해요체 sentences.

**Surface and colour**

- Greys carry a slight blue tint in Toss, SEED and Montage; Bezier uses translucent neutral black instead. Backgrounds are white with one light grey (`#F2F4F6`–`#F7F8F9`) for
  grouping and page basements.
- **One accent colour.** It marks the primary action, links and selected states (Bezier turns checked
  controls green instead). Everything else is grey.
  Status colours (red, green) appear only for status.
- Fills over lines: inputs and secondary buttons are often a light grey fill with no border. Translucent
  neutrals (a grey at 5–16%) layer correctly on any background.
- Large radii (12–16px controls, 16–24px cards, 24–32px sheets, up to 52px on marketing media cards),
  almost no shadow. Elevation is a surface colour
  or a hairline; shadow is for things that float.

## 4. Copy

Read [references/ux-writing.md](references/ux-writing.md) before writing any Korean UI text. The short
version:

- **해요체 everywhere**: 했어요, 할 수 없어요, 해 주세요, 할까요? Not 했습니다, 불가능합니다, 하십시오,
  하시겠습니까?
- **Say what the user did or can do**, in the active voice, in everyday words. "송금했어요", not "송금이
  완료되었습니다".
- **Buttons name the action**: 보내기, 저장하기, 다음, 동의하고 시작하기. A dialog's buttons answer its
  question ("삭제할까요?" → 닫기 / 삭제하기), not 취소 / 확인.
- **Errors say what to do next**, without blaming: "비밀번호가 맞지 않아요. 다시 입력해 주세요."
- Titles, buttons and labels take no full stop.

## 5. Korean formats

| Data | Format |
|---|---|
| Money | `12,000원`. Thousands separator, 원 attached, no ₩ in running UI. Large sums may read `1억 2,000만 원`. |
| Date | `2026년 12월 7일`, `12월 7일 (월)`, `2026.12.07` in dense tables. Relative: 방금 전, 5분 전, 어제. |
| Time | `오후 3:30`. 24-hour only in schedules and logs. |
| Phone | `010-1234-5678`; input with `inputmode="numeric"` and auto-hyphenation. |
| Name | One field (`이름`), family name first, no first/last split. |
| Address | Search by 도로명 with a postcode service (5-digit 우편번호), then one free-text field for 상세주소. |
| Business / ID numbers | `123-45-67890` (사업자등록번호). Mask 주민등록번호 after the first back digit: `900101-1******`. |
| Counts | `1,234개`, `12명`, `3건`; abbreviate as `1.2만` and `3천` in feeds, never K or M. |

Forms: labels above fields, required fields unmarked and optional ones marked `(선택)`, agreement lists
with a single "전체 동의" row on top and `(필수)` / `(선택)` on each item.

## 6. Check

Run the checker on what you built, fix every error, and read each warning:

```sh
node "$SKILL_DIR/scripts/check-korean-ui.mjs" <file-or-dir> [...]
```

`$SKILL_DIR` is this skill's directory. Errors: Hangul with no `keep-all`, no Korean font in the stack,
italic or justified text, `break-all`, a brand-only font. It reads CSS, HTML, JS/TS and component files, so
point it at the stylesheet or theme file that sets the font as well as the pages. Warnings: tracking or line height out of range,
and copy in 합니다체 or system-centred phrasing (legal text, terms and cautionary notices may keep ~습니다; other UI text may not).

Then look at the result at 390px and at desktop width, and confirm:

- no line ends with a single orphaned 어절 in a title, and no word is split
- the primary action is the only solid accent-coloured element on screen
- every button label is a verb phrase and no dialog says 확인 / 취소
- text is near-black and grey, not `#000` on white
- numbers, dates and money follow section 5

Tests for the checker: `node --test "$SKILL_DIR/tests/check-korean-ui.test.mjs"`.
