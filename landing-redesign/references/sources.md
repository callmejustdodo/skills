# Sources: queries and commands that worked

## A1 Gallery

The MCP server is `https://www.a1.gallery/api/mcp` (streamable HTTP, sign-in on first use).

- Claude Code: plugin `a1-gallery@anthropic-plugin-directory`. Its tools are deferred; load them first with `ToolSearch`
  `select:mcp__plugin_a1-gallery_a1__search_websites,mcp__plugin_a1-gallery_a1__browse_websites,mcp__plugin_a1-gallery_a1__search_sections,mcp__plugin_a1-gallery_a1__get_design_filters`.
- Codex: `codex mcp add a1 --url https://www.a1.gallery/api/mcp`, then `codex mcp login a1`. The tools appear as
  `search_websites`, `browse_websites`, `search_sections`, `get_design_filters` on the `a1` server.
- Neither: pick sites from design galleries (Land-book, Godly, Awwwards, One Page Love) by hand and render them
  with `browser.mjs`.

- Short queries match best: one to three words. "AI agents automation", "waitlist", "education", "course".
- Three lenses, one or two queries each: category, product domain, conversion goal. For a style combination
  use `browse_websites` with `styleSlugs` (`get_design_filters` lists them).
- `search_sections` for a specific section ("pricing", "team", "timeline"); "cohort course bootcamp" returned
  nothing, so fall back to the generic section name.
- Results already carry URL, screenshot URL, colours and fonts; no `get_website` per result is needed.
- Download the screenshot URLs with `curl -sL -o .redesign/a1/<slug>.jpg <url>` for the overview board.

What turned up for an AI-course waitlist: Parloa, Hugo, Ramp Accounts Payable, V7 Go, Lovart, Clay,
Factory, Agentcard, Peerscale (agents/automation); Dan Mall, Noah Stokes, Primer (education/person);
Clarion, Aside, Melius, SayBriefly, TypeSafe AI (waitlist).

## 21st CLI

```bash
21st search "waitlist hero dark"            # components; --type template returned nothing
21st search "process timeline steps"
21st usage                                  # free tier: 2 component code retrievals a day, AI generation off
```

The component page is `https://21st.dev/@<author>/components/<slug>`. Crop its preview for the board with
`node "$SKILL_DIR/scripts/browser.mjs" shot <page> --out <file>.png --clip 598,180,576,418 --wait 5000`
(1440×900 viewport; the preview sits in that box). Spend `21st get` only on a component you will actually
port. On a static HTML page, port the pattern by hand.

Useful sections found: Waitlist Hero (@minhxthanh), Gradient Bar hero (@waleedkibhen), Duotone Team Roster
(@kedhareswer), Process Timeline (@shadcnui-blocks/timeline-05), how-it-works-2 (@olewandowski1).

## Image Deep Research

Install: Claude Code `claude plugin install image-deep-research@anthropic-plugin-directory`; Codex
`codex plugin marketplace add ridelink0/image-deep-research` then `codex plugin add image-deep-research@image-deep-research`;
any agent `npx skills add ridelink0/image-deep-research`. MIT licence.

```bash
STUDY="$(find -L ~/.claude/plugins ~/.codex/plugins ~/.claude/skills ~/.codex/skills ~/.agents/skills \
  -path '*image-deep-research*/scripts/study.mjs' 2>/dev/null | head -1)"
node "$STUDY" https://danmall.com/ https://noahstokes.com/ https://primer.com/ --out "$PROJECT/.redesign/idr/a"
```

- Renders each site at the top and at y=900 (`--scroll 0,900`), tiles them into `sheet1.jpg`, writes
  `s01/top.png`, `s01/y900.png` … and measures grounds, ink and heading/body faces (printed and in `report.json`).
- Three sites per run, three runs in parallel take about a minute.
- `--width 390` for a phone read; `--wait 8000` for slow pages; cookie modals are photographed as they are.
- Without it, the same pair per site: `browser.mjs shot <url> --out <slug>.png --scroll 0,900` (writes
  `<slug>-y0.png`, `<slug>-y900.png`) and `browser.mjs measure <url>` (heading/body fonts, grounds by area).

## Codex CLI images (only when the project has no imagery)

```bash
codex exec --skip-git-repo-check -s workspace-write -o "$PROJECT/.redesign/codex.log" - < prompt.txt
```

If Codex answers that the default model is not supported with a ChatGPT account, pass a supported one with
`-m` (`-m gpt-6-astra` worked).

Pass the prompt on stdin (`-`), otherwise it waits for input. Ask for exact file names and sizes, no readable
text, no logos, and a calm area where the headline will sit. Save the prompt next to each image. Convert to
WebP for the page and keep the PNGs out of the deploy.
