# Channel Talk Bezier

Values read from `github.com/channel-io/bezier-react` (`@channel.io/bezier-react` 3.6.6,
`@channel.io/bezier-tokens` 0.6.0, 2026-11). Licence: Apache-2.0. Do not use 채널톡 logos or imply the
output is Channel's.

Use this as the base for dense desktop software: B2B SaaS, admin consoles, inboxes and chat desks,
dashboards, settings-heavy tools. Where the other three systems size for thumbs and marketing pages, Bezier
sizes for a mouse and a lot of information on screen: 14px base text, 36px controls, 28px navigation rows.

The repo ships more than one token generation. The names below are the current ones
(`--color-text-neutral`, `--color-fill-…`); ignore the legacy `bg-*`, `txt-*`, `bdr-*` names.

## Typography

Bezier's own stack is `Inter, "Noto Sans KR", -apple-system, BlinkMacSystemFont, "Helvetica Neue",
"Segoe UI", Roboto, system-ui, sans-serif`: Inter for Latin and digits, Noto Sans KR for Hangul. Either keep
that pairing or use the Pretendard stack from SKILL.md (its Latin is close to Inter, so the look
holds).

Bezier does not set `word-break: keep-all`. Add it yourself, as SKILL.md section 2 says.

Text uses two weights only: 400 and 700.

| Token | Size / line-height | Letter-spacing | Use |
|---|---|---|---|
| text-2xsmall | 11 / 16 | 0 | |
| text-xsmall | 12 / 16 | 0 | Descriptions |
| text-small | 13 / 18 | 0 | Labels, tooltips, small buttons |
| text-medium | 14 / 18 | 0 | Base UI text |
| text-large | 15 / 20 | -0.1px | |
| text-xlarge | 16 / 24 | -0.1px | |
| text-2xlarge | 17 / 24 | -0.1px | |
| heading-medium | 18 / 24 | 0 | |
| heading-large | 22 / 28 | -0.4px | |
| heading-xlarge | 24 / 32 | -0.4px | |
| display-medium | 30 / 36 | -0.4px | |
| display-large | 36 / 44 | -0.4px | |

Line heights are tighter than the consumer systems (14/18 is 1.29) because rows are short and labels are
single lines. For any paragraph of Korean running text inside the product, loosen to about 1.5.

## Color

Neutrals are translucent black (white in dark mode), not solid greys, so they sit correctly on any surface.

| Role | Light | Dark |
|---|---|---|
| Text heaviest / normal / light / lighter | black 100 / 85 / 60 / 40% | white 100 / 80 / 60 / 40% |
| Icon normal / heavy / heavier | black 40 / 60 / 85% | white 40 / 60 / 80% |
| Neutral fill, lightest → heaviest | black 1 / 3 / 5 / 8 / 15 / 40 / 85% | white 3 / 5 / 8 / 12 / 20 / 40 / 100% |
| Border normal / heavy / heavier | black 8 / 15 / 40% | white 12 / 20 / 40% |
| Surface / low surface | `#FFFFFF` / `#FBFBFB` | `#1D1D20` (raised: `#242426`, `#29292D`, `#313135`) / `#1A1A1C` |
| Action (blue) | `#6157EA` | `#8082FF` |
| Success (green) | `#20AB55` | `#51C371` |
| Warning (orange) | `#E67F2B` | `#F79847` |
| Critical (red) | `#E1535D` | `#F36868` |
| Accent fill normal / heavy | accent @ 10% / 20% | accent @ 18% / 30% |
| Scrim | black 40% (heavy 60%) | same |

Solid greys: 25 `#FDFDFF`, 50 `#FBFBFB`, 100 `#F7F7F8`, 200 `#EFEFF0`, 300 `#E2E2E4`, 400 `#CFCFD1`,
500 `#A7A7AA`, 600 `#79797E`, 700 `#3B3B3F`, 900 `#1D1D20`.

Other accents exist for tags, avatars and charts: cobalt, teal, olive, yellow, navy, purple, pink.

Two conventions worth copying:

- **On is green.** Checked checkboxes, radios and switches are green, not the action colour. Blue is the action colour:
  actions, links, the active navigation item and focus.
- **Input errors are orange**, with the same ring treatment as focus. Red is the critical colour.

## Spacing, radius, elevation, motion

- Spacing in use: 2, 4, 6, 8, 12, 16, 24. **6px** is the signature gap (between buttons, between stacked
  banners, row padding).
- Radius: 2, 3, 4, 6, 7, 8, 10, 12, 14, 16, 20, 32. Controls 8, small items 6, large controls, banners and toasts 12,
  modals 20.
- Elevation 1–6: `0 1px 2px`, `0 2px 6px`, `0 4px 12px`, `0 4px 24px`, `0 6px 40px`, `0 12px 60px`, each in
  black 8%, plus a `0 0 2px 1px` black 5% outline.
- z-index: floating 1, overlay 1000, modal 1100, toast 1200, tooltip 1300.
- Motion: 150ms fast, 300ms default, 450ms slow, all `cubic-bezier(0.3, 0, 0, 1)`.
- Disabled is 40% opacity.
- Input: default is an inset 1px black 15% line with a `0 1px 2px` black 5% shadow; focus is an inset 1px
  blue line plus a 3px ring of blue @ 30%.

## Components

| Component | Spec |
|---|---|
| Button | Height / padding-x / radius / text (bold): xs 20 / 2 / 6 / 13 · s 24 / 4 / 8 / 13 · **m 36 / 10 / 8 / 14** · l 44 / 12 / 12 / 15 · xl 54 / 20 / 16 / 18. Icons 16 (xs, s), 20 (m, l), 24 (xl). |
| Button variants | Style: primary (solid accent, white text), secondary (accent @ 10% fill, accent text; monochrome uses black 5%), tertiary (transparent), floating (pill with elevation). Colour: blue, red, green, cobalt, orange, pink, purple, monochrome. |
| Form field | Heights xs 28, m 36, l 44, xl 54. |
| Text field | Padding 0 12px, radius 8 (xl 12), fill `#FBFBFB`, 14px text (l 16, xl 18). Secondary variant: black 5% fill, no border. |
| Text area | Padding 8px 12px, radius 8, 14px. |
| Select | Trigger at field height; dropdown min-width 200, radius 8, elevation 3. |
| Checkbox / radio | 18px (small checkbox 14px), 2px inset black 15% border, checked green; label 14px, 12px from the box. |
| Switch | 36×24 with an 18px thumb (small 30×20, 14px thumb); on is green. |
| Tabs | Item height 24 / 36 / 44 with 13 / 14 / 15px bold labels; 3px blue indicator; inactive label black 40%. |
| Segmented control | Height 24 / 28 / 36 / 44, radius 6 / 8 / 8 / 12, track black 5%, raised white indicator, 13px bold. |
| Modal | Radius 20, padding 24, min-width 360, scrim black 40%. Title 16px bold, description 15px, 12px between header and body, 16px above the footer. |
| Tooltip | Padding 5px 8px, radius 8, max-width 260, 13px, 4px from its target, no delay. |
| Toast | Width 288, padding 16, radius 12, 14px, bottom-left or bottom-right, 3s. |
| Banner | Padding 12, radius 12, 14px text with a 20px icon, fills its parent (min 200), 6px between stacked banners. |
| Tag / badge | Padding 1px 4px, radius 6, text 11 / 13 / 14 / 15px by size, accent @ 20% fill with accent text. |
| Avatar | 20, 24 (default), 30, 36, 42, 48, 72, 90, 120; squircle shape; 8px status dot. |
| List item | Padding 6px (s) or 8px 6px (m), radius 6–8, 14px title with a 12px description, 20px icon with an 8px gap. Rows come out about 30–34px. Hover black 5%; active is blue @ 10% fill with blue text. |
| Navigation item | Height **28**, padding 0 6px, radius 6, 14px text, 20px icon with an 8px gap. Section labels 13px bold. Active as list item. |
| Divider | 1px black 8%, 6px indent. |
| Form control | Label 13px bold, helper 13px; label on top with a 4px gap, or on the left in a `150px 1fr` grid with a 12px column gap. |
| Icon | 16 (xs), 20 (default inline), 24, 36, 44. |

## Usage rules

From the component docs:

- Medium (36px) is the default button. Small saves space in toolbars; extra-small goes inside list items,
  section labels and inputs. Large and extra-large are only for heavily emphasised flows such as signup and
  invite.
- One primary button per screen; the rest are secondary or tertiary.
- Buttons sit 6px apart (or touch, in a group).
- A button that opens a dropdown stays in its active state while the dropdown is open.
- An async action shows the button as loading and disabled until it settles.

Bezier publishes no page-level layout tokens (sidebar width, header height, grid). Build the shell from the
component sizes: 28px navigation rows, 36px controls, 20px icons, 6–8px gaps, 1px black 8% dividers.

## Voice

Bezier has no writing guide. Follow [ux-writing.md](ux-writing.md); in dense tools, labels and table
headers are noun phrases and only messages (toasts, empty states, dialogs, errors) are full 해요체 sentences.
