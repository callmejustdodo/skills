# Lecture write-up format (transcribe mode)

Read this in SKILL.md Step 4 when the mode is `transcribe` (강연/세미나/교육). The deliverable is a rich
**강연정리 / lecture write-up**, not a paraphrased summary: a paraphrased-bullets summary falls flat compared to
it. Hit ~10 numbered sections with a table of contents, verbatim `quote` blocks and preserved names and numbers.

Reference exemplar: `notion.so/3252cfba780a80b0be54d4babf328593` (a real lecture write-up, 197 blocks across 10
numbered sections). Match that depth.

A good 강연정리 preserves the speaker's voice and the concrete details — names, numbers, dates, specific
anecdotes — not just the abstract takeaways. A reader who didn't attend should be able to quote it confidently.

## Required structure, in this order

- **`heading_1`** — talk title (e.g. "OO 창업 스토리 - 대표 강연 정리")
- **`quote`** — one-sentence subtitle: who spoke, where, and any constraint
  (e.g. "대전제: SNS에 공개하지 않기로 약속함")
- **`callout`** (💡 yellow_background) — the single most quotable insight (≤ 140 chars). Not a topic label but an
  actual takeaway.
- **`divider`**
- **`heading_2` 목차** + `numbered_list_item` × N — table of contents listing the section titles. Target 8–12
  sections for an hour-long talk.
- **`divider`**
- For each section (`heading_2` "N. Title"):
  - `heading_3` sub-topics within the section
  - `bulleted_list_item` for detailed facts — preserve names, numbers, dates, company names, anecdote specifics
    (e.g. "충남 홍성 거주, 평생 해외여행 안 해본 분")
  - `numbered_list_item` for chronological sequences (creation timeline, decision process)
  - **`quote`** blocks for verbatim speaker lines — aim for **at least one quote per section** if the speaker
    said something memorable. These are the backbone of the write-up.
  - `paragraph` for short narrative explanations (1–3 sentences) when a bullet feels too curt
  - `divider` between sections
- **`heading_2` 📑 전사 품질 메모** — short caveat about ASR confidence, proper-noun mangling risk, and which
  `keyterms` were passed.
- **`divider`**
- Pointer paragraph to the raw transcript (the 전사 note, or the Notion sub-page).

## Style

- Verbatim quotes go in `quote` blocks. Paraphrased takeaways stay in bullets.
- Group quotes near the bullets they support so the reader sees claim + evidence.
- Preserve film/book/person references the speaker invoked (요다, 머니볼, 브라이언 체스키 등) — they're part of
  the speaker's voice.
- Numbers, dates, company names, percentages: keep as spoken. Don't round.
- Q&A sections: each question gets its own `heading_3 "Q: ..."` with the answer as `quote` or
  `bulleted_list_item` underneath.

Length: an hour of talking typically produces 150–300 blocks in this format. That's fine; for Notion, the main
page then needs the POST + PATCH batching in [notion.md](notion.md).
