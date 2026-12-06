# Wanted Montage

Values read from `@montage-ui/*` v4.4.0 and `github.com/wanteddev/montage-web` (2026-12). Docs: <https://montage.wanted.co.kr>.
Licence: MIT. Do not use Wanted logos or imply the output is Wanted's.

Use this as the base for web products, career/recruiting, content and marketing sites, and anything that
needs a full desktop type scale. For dense tools (admin consoles, inboxes, dashboards) use
[bezier.md](bezier.md) instead.

## Typography

Font stack: `'Pretendard Variable', Pretendard, -apple-system, BlinkMacSystemFont, system-ui, Roboto,
'Helvetica Neue', 'Segoe UI', 'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', sans-serif`, with
`-webkit-font-smoothing: antialiased`. Montage's own stack also lists the Pretendard JP variants, because
Wanted serves Japan; add them for a Japanese locale. (Wanted Sans is used only for hero titles on the docs
site.)

Weights: regular 400, medium 500. Bold is 700 for Display and Title, 600 for Heading and below.

| Token | px | line-height | letter-spacing (em) |
|---|---|---|---|
| display1 | 56 | 72 | -0.0319 |
| display2 | 40 | 52 | -0.0282 |
| display3 | 36 | 48 | -0.027 |
| title1 | 32 | 44 | -0.0253 |
| title2 | 28 | 38 | -0.0236 |
| title3 | 24 | 32 | -0.023 |
| heading1 | 22 | 30 | -0.0194 |
| heading2 | 20 | 28 | -0.012 |
| headline1 | 18 | 26 | -0.002 |
| headline2 | 17 | 24 | 0 |
| body1 (reading) | 16 | 24 (26) | +0.0057 |
| body2 (reading) | 15 | 22 (24) | +0.0096 |
| label1 (reading) | 14 | 20 (22) | +0.0145 |
| label2 | 13 | 18 | +0.0194 |
| caption1 | 12 | 16 | +0.0252 |
| caption2 | 11 | 14 | +0.0311 |

Tracking is negative only from 18px up and turns positive for small text. Components set
`word-break: keep-all` with `overflow-wrap: anywhere` or `break-word`; the docs tell designers not to insert
manual line breaks.

## Color (light)

Atomic palettes feed semantic tokens. Translucent tokens are a base hex plus an alpha step from
0, 5, 8, 12, 16, 22, 28, 35, 43, 52, 61, 74, 88, 97, 100 (%).

| Role | Value |
|---|---|
| Brand | `#0066FF` (strong `#005EEB`, heavy `#0054D1`, subtle = brand @ 5%) |
| Text primary / strong | `#171719` / `#000000` |
| Text secondary / tertiary / quaternary | `#2E2F33` @ 88% / `#37383C` @ 61% / `#37383C` @ 28% |
| Text disabled / inactive | `#37383C` @ 16% / `#989BA2` |
| Background primary / secondary | `#FFFFFF` / `#F7F7F8` |
| Neutral fill secondary / tertiary / strong | `#70737C` @ 8% / 5% / 16% |
| Disabled fill | `#F4F4F5` |
| Line primary / secondary / tertiary | `#70737C` @ 22% / 16% / 8% (opaque `#E1E2E4` / `#EAEBEC` / `#F4F4F5`) |
| Positive / cautionary / negative | `#00BF40` / `#FF9200` / `#FF4242`; status fill = colour @ 8%, status line @ 43% |
| Dimmer | `#171719` @ 52% |

Cool neutral scale: 10 `#171719`, 20 `#292A2D`, 30 `#46474C`, 40 `#5A5C63`, 50 `#70737C`, 60 `#878A93`,
70 `#989BA2`, 80 `#AEB0B6`, 90 `#C2C4C8`, 95 `#DBDCDF`, 96 `#E1E2E4`, 97 `#EAEBEC`, 98 `#F4F4F5`, 99 `#F7F7F8`.

Dark: background `#1B1C1E` / `#0F0F10`, brand shifts to `#3385FF`.

Interaction: hover is a 5% overlay, pressed 12%.

## Spacing, radius, shadow, grid

- Spacing (px): 2, 4, 6, 8, 10, 12, 14, 16, 20, 24, 32, 40, 48, 56, 64, 72, 80. Multiples of 4; 2px steps for
  optical correction only.
- Radius (px): 4, 8, 10, 12, 14, 16, 20, 24, 28, 32, full.
- Shadow colour `#171717`: xsmall `0 1px 2px -1px` @ 10%; small `0 2px 4px -2px` @ 6% + `0 4px 6px -1px` @ 6%;
  medium `0 4px 6px -2px` @ 7% + `0 10px 15px -3px` @ 7%; large `0 6px 10px -4px` @ 8% + `0 16px 24px -6px` @ 8%.
- Breakpoints: 768 (tablet), 992, 1200 (desktop, max content 1100 including padding), 1600 (max 1440).
  Grid gutter 20.
- Artboards: web 1440×960, mobile web 375.

## Components

| Component | Spec |
|---|---|
| Button | Variants `solid` / `outlined`; colours `primary` / `assistive` / `negative` (solid only). large: min-height 48, radius 14, padding 13×20, 15px bold. medium: 40, r12, 10×16, 14px bold. small: 32, r10, 8×12, 12px bold. Outlined = 1px inset secondary line. Disabled = `#F4F4F5` fill, text @ 16%. |
| Text field | large: 48 high, radius 14, 15px. medium: 40, r12, 14px. 1px inset secondary line; error line is negative; caret is brand; placeholder is tertiary text. |
| Chip | 24 / 32 / 36 / 40 high, radius 8 / 10 / 10 / 12. Active: brand text on brand @ 5%. |
| Popup modal | Width 360 / 480 / 560, radius 24, header padding 24, 20px outer margin. |
| Bottom sheet | Radius 32 32 0 0, max-width 480, grabber, safe-area bottom padding. |
| Alert | Radius 12, width 320–400, padding 20. |
| Tab | 2px active indicator on a 1px divider, 20px side padding, bold labels (15 or 17px). |
| List cell | Vertical padding 8 / 12 / 16, horizontal 20; inset variant radius 16. |
| Toast | Radius 12, padding 11×16, blurred dark surface @ 52%, 15px text, 3s or 5s. Full width on mobile, 356–420 from 768. |
| Navigation | Top min-height 56, padding 16. Bottom height 56. |

## Voice

The only written rule is for error and empty states: 해요체, respectful without being stiff, description at
most two lines. For everything else follow [ux-writing.md](ux-writing.md).
