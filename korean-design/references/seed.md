# Daangn SEED Design

Values read from `daangn/seed-design` (`packages/rootage/*.yaml`) and `@seed-design/css` 3.6.0 (2026-12).
Docs: <https://seed-design.io>. Licence: Apache-2.0. The 당근 name, logo and characters are trademarks; never
present output as 당근's.

Use this as the base for mobile-first consumer apps: local, community, marketplace, chat, anything that
should feel friendly and neighbourly. Its type scale is tight and it assumes a 16px screen gutter.

## Typography

Font stack: `-apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Pretendard Variable", Pretendard,
"Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", sans-serif`. System font on iOS, Android and
macOS; Pretendard covers Windows, where 맑은 고딕 drifts from the intended look.

Weights: 400, 500, 700. Medium renders heavier on Android than on iOS for Hangul. No letter-spacing token:
tracking stays at 0.

| Token | size/line-height | Token | size/line-height |
|---|---|---|---|
| t1 | 11/15 | t8 | 22/30 |
| t2 | 12/16 | t9 | 24/32 |
| t3 | 13/18 | t10 | 26/35 |
| t4 | 14/19 | t11 | 28/38 |
| t5 | 16/22 | t12 | 32/42 |
| t6 | 18/24 | t13 | 40/52 |
| t7 | 20/27 | t14 | 48/60 |

t1–t5 are for body and supporting text, t6–t10 for titles, t11–t14 only from 480px up. Screen title is
t10 bold (26/35). Long-form article body is 16/24, notes 14/22. `word-break: keep-all` is applied to Korean
articles and to sheet, popover and panel titles.

## Color

Two tiers: a palette (`gray`, `carrot`, `blue`, `red`, `green`, `yellow`, `purple`, steps 100–1000) and role
tokens `fg.*`, `bg.*`, `stroke.*` with roles neutral, brand, critical, positive, informative, warning.

| Step | Gray light | Gray dark | Carrot |
|---|---|---|---|
| 100 | #f7f8f9 | #16171b | #fff2ec |
| 200 | #f3f4f5 | #1d2025 | #ffe8db |
| 300 | #eeeff1 | #2b2e35 | #ffd5c0 |
| 400 | #dcdee3 | #393d46 | #ffb999 |
| 500 | #d1d3d8 | #5b606a | #ff9364 |
| 600 | #b0b3ba | #868b94 | #ff6600 |
| 700 | #868b94 | #b0b3ba | #e14d00 |
| 800 | #555d6d | #dcdee3 | #b93901 |
| 900 | #2a3038 | #e9eaec | #862b00 |
| 1000 | #1a1c20 | #f3f4f5 | #471601 |

| Role (light) | Value |
|---|---|
| Text neutral / muted / subtle | `#1a1c20` / `#555d6d` / `#868b94` |
| Placeholder / disabled text | `#b0b3ba` / `#d1d3d8` |
| Brand | `#ff6600`, pressed `#e14d00`, weak fill `#fff2ec` |
| Critical / positive / informative / warning text | `#fa342c` / `#079171` / `#217cf9` / `#9b7821` |
| Layer default / basement / floating | `#ffffff` / `#f3f4f5` / `#ffffff` |
| Neutral weak fill / neutral solid fill | `#f3f4f5` / `#2a3038` |
| Overlay | `#00000074` |
| Outline stroke | `#000f3323` |
| Section divider / list divider | `#00000010` / `#0000000c` |
| Focus ring | `#5e98fe` |

Dark mode remaps the same token names with the gray scale inverted. Layers: basement `#000000`, default
`#16171b`, floating `#1d2025`.

Note what is brand-coloured: less than you would expect. The usual primary CTA is `neutralSolid`
(near-black), so the orange is not on every screen's main button.

## Spacing, radius, shadow, layout

- Spacing is n×4px: 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 36, 40, 48, 52, 56, 64.
- Named spacing: screen gutter 16, between chips 8, between components 12, nav to title 20, between text 6,
  screen bottom 56.
- Radius: 2, 4, 6, 8, 10, 12, 14, 16, 20, 24, full.
- Shadow: s1 `0 1px 4px #00000014`, s2 `0 2px 10px #0000001a`, s3 `0 4px 16px #0000001f`. Used sparingly;
  elevation is shown mainly by surface colour or a line.
- Breakpoints: 480, 768, 1280, 1440. Web grid: gutter 16 / margin 12 below 768, 32 / 24 above; content
  max-width 1040.
- Safe area: content and controls stay inside; backgrounds, dividers and hero images bleed to the edge.
  Measure gutters from the safe-area edge.

## Components

| Component | Spec |
|---|---|
| Action button | xsmall 32 high, pill, 13px. small 36, r8, 14px. medium 40, r8, padding 16×10, 14px. large 52, r12, padding 20×14, 18px. Label bold. |
| Button variants | brandSolid, neutralSolid, neutralWeak, criticalSolid, neutralOutline, brandOutline, ghost. One solid button per screen; neutralWeak for most other actions. |
| Text input | large 52 high, r12, padding-x 16, 16px. medium 40, r8 (desktop only). 1px stroke, 2px when focused or invalid. Help and error text 14px; error in critical. |
| Chip | 32 / 36 / 40 high, pill, 14px medium, 8px apart. |
| Bottom sheet | Top radius 24, max-width 480, max-height 90%. Header padding 24 top / 16 bottom, title 22/30 bold, description 16px muted. Body padding-x 16. Handle 36×4. |
| Snackbar | Dark neutral fill, r8, min-height 44, 14px text, action in bold brand colour, 8px from screen edges. |
| Tabs | 44 high with 16px bold, or 40 with 14px bold. Inactive label subtle; 2px indicator in neutral text colour. |
| List item | Padding 12×16, title 16px regular, detail 13px subtle, prefix icon 22. |
| Top navigation | 56 high, title 18px bold. |
| FAB | 44×44 circle on the floating layer, icon 22. |

Touch targets: 40px minimum, 44px recommended.

## Voice and icons

Voice is 명확한, 이해하기 쉬운, 사려깊은, with a lively and kind tone. The writing rules are folded into
[ux-writing.md](ux-writing.md).

Icons: 24px base, line and fill variants. Fill at 16px and below, inside buttons and chips, in bottom
navigation and next to bold text. Line in top navigation, as list prefix icons and next to regular text.
For toggles, line is off and fill is on.
