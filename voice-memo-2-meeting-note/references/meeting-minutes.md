# Meeting-minutes format (diarize mode)

Read this in SKILL.md Step 4 when the mode is `diarize` (회의/미팅/인터뷰/1on1). The deliverable is a
**professional 회의록 organized as thematic Q&A sections**, not a flat bullet summary. Synthesize the discussion
the way a skilled note-taker would: cluster by topic, rewrite the spoken back-and-forth into clean
question→answer pairs, and preserve every concrete fact. [meeting-minutes-example.md](meeting-minutes-example.md)
shows the gold-standard depth and tone; a real 35-min 2-speaker meeting produced a clean 13-pair Q&A section.

## Block sequence

- **`callout`** (💡 yellow_background) TL;DR — the single most decision-relevant takeaway (≤ 140 chars). An actual
  conclusion, not a topic label.
- **`heading_2`** "📝 요약 (Summary)" then:
  - one `paragraph` carrying meeting metadata inline — **일시 · 참석자(역할/소속) · 목적** — extracted from the
    audio and title (일시 defaults to the recording date).
  - one `paragraph`, a 2–3 sentence overview of what was discussed and concluded.
- **`heading_3`** "Key points" + `bulleted_list_item` × 3–7 — the decisions, open questions, and context a reader
  needs at a glance.
- **`heading_2`** "💬 주제별 논의 (Q&A)" — **the core of the minutes.** Cluster the conversation into **4–8
  thematic sections ordered by logical flow, NOT chronologically.** Each section is a `heading_3 "N. <Topic>"`
  followed by **2–6 synthesized Q&A pairs**:
  - **Question** — a `paragraph` starting with a bold "Q. " stating the *underlying* question being worked
    through, rewritten as a clean direct question (not the literal words spoken). Bold the whole question line.
  - **Answer** — a `bulleted_list_item` (or `paragraph`) starting "A. " that fuses what was actually said. **Bold
    the key terms, numbers, names, and conclusions** inside the answer (Notion: `rich_text` segments with
    `annotations.bold=true`). Use `numbered_list_item`s for sequential processes/steps. One answer may span
    multiple bullets when it has distinct parts (e.g. the founder's answer + the investor's pushback).
  - Close with a `heading_3 "N. 기타"` section for anything that didn't cluster.
- **`heading_2`** "✅ Action Plan" — **REQUIRED for 회의록 routing**, and recommended whenever the meeting
  produced concrete next steps. A list of `to_do` blocks — one per concrete action item pulled from the
  transcript. Each item includes the owner (if stated), the task itself, and a deadline in parentheses when the
  recording mentions one (e.g. "next week", "within 2 weeks"). Convert relative deadlines to absolute dates using
  the recording date. Do NOT invent owners or deadlines that weren't spoken; leave them off instead. Group by owner
  when there are 3+ items for the same person.
- **`heading_3`** "Speakers" + `bulleted_list_item` × N — each `speaker_X` with a one-line description of who
  they appear to be, mapped to the real name from the participant list (SKILL.md Preflight 8), e.g.
  "speaker_0 — 홍길동: 창업자, 제품 피칭", "speaker_1 — 김철수: 투자 심사역".
- **`heading_3`** "전사 품질 메모" + caveat paragraph — ASR confidence, proper-noun mishears (and their likely
  correct form), keyterms passed, and the source of the speaker→name mapping (user-confirmed vs inferred).
- `divider` + pointer to the raw transcript (the 전사 note, or the Notion sub-page).

## Synthesis rules (apply all)

- **Synthesize, don't transcribe.** Questions capture intent; answers fuse the transcript's facts. Strip speech
  artifacts ("어…", "음…", "그러니까", "네/맞아요" agreement markers, stray English fragments).
- **Cluster by theme, order by logic** — 4–8 sections following the argument, not the call's timeline.
- **Preserve hard facts** — numbers, dates, amounts, product/people/company names, decisions, action items, and
  nuanced distinctions ("X works but Y doesn't because…"). Never round or drop a figure.
- **Exclude** side chatter, jokes, repetition, and filler.
- **Bold** key terms / figures / conclusions inside answers so the page stays skimmable.

## Speakers and names

- **Map `speaker_X → 실명` with the participant list, and confirm when ambiguous.** When two speakers both use
  "저희" or role-neutral language (founder + investor in a pitch meeting), the role isn't decidable from text
  alone: ask the user which voice did what (e.g. "who pitched vs who asked the evaluation questions?") before
  rendering. Confirmed once, render real names everywhere (summary, Speakers, raw transcript).
- **Scribe v2 occasionally splits one speaker into two labels** during brief audio-quality changes (mic distance,
  seating shift). Symptom: a label appears only during a short window (e.g. 18:35~24:23, 6% of total) with content
  that flows naturally from another label's adjacent turns. Merge it before rendering; don't create a phantom
  participant. The participant list makes this much easier to catch.
- **Fix obvious product/brand mishears in the minutes, but leave the raw transcript faithful.** Use the correct
  name in the minutes and add a mishear note in 전사 품질 메모; keep the transcript as Scribe produced it (offer a
  find-replace only if the user asks).
