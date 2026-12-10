---
name: voice-memo-2-meeting-note
description: Transcribe an audio file via ElevenLabs Scribe v2 (diarized for meetings, plain for lectures), summarize it, and ALWAYS save summary + raw transcript as markdown notes in the Obsidian vault (50 Meetings). Optionally also publish the same content to Notion when the user opts in. Can pull recordings straight from the macOS Apple Voice Memos app (auto-reads the latest/by-date memo from its local library — no manual export needed), or take an explicit audio/video file. Use when the user provides a file or references a voice memo and asks to "transcribe my latest voice memo", "log this meeting", "옵시디언에 저장해줘", "send it to Notion", or similar audio→notes pipeline requests. Not for a B2B client or sales call debrief with hurdles and follow-ups (use client-call-debrief).
---

# Voice Memo → Obsidian (+ optional Notion)

End-to-end pipeline that turns an audio recording into an **Obsidian note (summary + raw transcript — always
saved)** and, only when the user opts in, a Notion page mirroring the same content. Transcription is **always
ElevenLabs Scribe v2** (`scribe_v2`) — single request up to 3 GB / 10 hr, native diarization, `keyterms` (up to
100) for biasing.

Scribe v2 is the only path. An earlier OpenAI `gpt-4o-transcribe(-diarize)` path was removed after a head-to-head
on a 15-min Korean lecture: same price point (~$0.09 vs $0.10), but OpenAI dropped content, fragmented utterances
heavily, emitted `###` segment markers and bled the biasing prompt straight into the output. Scribe v2 produced
clean flowing text, caught audio events (`[사람들 웅성거리는 소리]`), and rendered numerals the way the speaker
said them.

Two transcription modes, auto-routed by content type:

- **diarize** (회의/미팅) — `diarize=true`. Speaker labels (`speaker_0`, `speaker_1`, …) are stable across the
  whole file (one pass, no chunk reset).
- **transcribe** (강연/세미나/교육) — `diarize=false`. No speaker labels, just running text with word-level
  timestamps.

Composes two existing skills: `speech-to-text` (ElevenLabs Scribe v2 reference) and `notion-cli` (Notion API via
the `ntn` command, opt-in only).

| File | Read or run when |
|---|---|
| [scripts/transcribe.py](scripts/transcribe.py) | Step 2, every run |
| [scripts/merge_transcript.py](scripts/merge_transcript.py) | Step 3, every run |
| [references/meeting-minutes.md](references/meeting-minutes.md) | Step 4, diarize mode |
| [references/meeting-minutes-example.md](references/meeting-minutes-example.md) | Step 4, diarize mode: the gold-standard example |
| [references/lecture-writeup.md](references/lecture-writeup.md) | Step 4, transcribe mode |
| [references/notion.md](references/notion.md) | Only after the user opts into Notion |

## Inputs

Two source modes — pick whichever fits the user's request.

### Mode A: explicit file

- `audio_file` (required): absolute or relative path to a local audio/video file (wav/mp3/m4a/mp4/etc.).
- `title` (optional): override for the note title. Default: audio filename without extension.

### Mode B: Apple Voice Memos picker

Triggered when the user says "voice memo", "latest recording", "yesterday's memo", etc.

Source of truth: the SQLite metadata DB at
`~/Library/Group Containers/group.com.apple.VoiceMemos.shared/Recordings/CloudRecordings.db`.

Reading this directory requires Full Disk Access for the terminal/binary running Claude Code (System Settings →
Privacy & Security → Full Disk Access). If access is blocked, fall back to telling the user to drag the memo into
`~/Downloads`.

Schema (verified):

- Table `ZCLOUDRECORDING`
- `ZENCRYPTEDTITLE` — **the user-renamed title shown in the app**. Plaintext on read despite the column name;
  Apple kept the legacy name. This is what to use.
- `ZCUSTOMLABEL` — legacy/derived label, usually an ISO timestamp like `2026-04-23T10:12:19Z`. Fallback only.
- `ZPATH` — filename relative to the `Recordings/` directory
- `ZDATE` — Core Data timestamp (seconds since 2001-01-01 UTC). Unix epoch is `ZDATE + 978307200`.
- `ZDURATION` — seconds

Title precedence: `ZENCRYPTEDTITLE` → `ZCUSTOMLABEL` (only if it doesn't match `^\d{4}-\d{2}-\d{2}T`, i.e. not the
auto timestamp) → filename without extension.

Pick the latest recording:

```bash
VM_DIR="$HOME/Library/Group Containers/group.com.apple.VoiceMemos.shared/Recordings"
sqlite3 -separator $'\t' "$VM_DIR/CloudRecordings.db" \
  "SELECT ZENCRYPTEDTITLE, ZCUSTOMLABEL, ZPATH, ZDURATION
   FROM ZCLOUDRECORDING ORDER BY ZDATE DESC LIMIT 1;"
# → title<TAB>label<TAB>filename.m4a<TAB>duration
```

If the DB seems stale (the user just renamed and it's not showing), force a WAL checkpoint first — Voice Memos
may not have flushed yet:

```bash
sqlite3 "$VM_DIR/CloudRecordings.db" "PRAGMA wal_checkpoint(FULL);"
```

For "from <date>" requests, filter on `ZDATE`:

```bash
# everything recorded yesterday (UTC), newest first
sqlite3 "$VM_DIR/CloudRecordings.db" \
  "SELECT ZENCRYPTEDTITLE, ZPATH FROM ZCLOUDRECORDING
   WHERE datetime(ZDATE + 978307200, 'unixepoch') >= date('now','-1 day')
     AND datetime(ZDATE + 978307200, 'unixepoch') <  date('now')
   ORDER BY ZDATE DESC;"
```

The full audio path is then `$VM_DIR/$ZPATH`.

**Check for a companion recording when a memo looks truncated.** A "세미나/회의" memo that is only 1–2 min long
and cuts mid-sentence is usually an accidental stop. Query for the next recording starting within ~2 min (often
auto-named by location, e.g. "Bongcheon-dong 11") and offer to transcribe it as the main body, merging both into
one note.

### Common options

- `database_id` (optional): explicit Notion destination; see [notion.md](references/notion.md).
- `language` (optional): language hint passed to Scribe v2 as `language_code`. Always confirmed in Preflight 6.
  Scribe v2 accepts ISO 639-1 (`ko`, `en`) or 639-3 (`kor`, `eng`); the script normalizes to 639-3.
- `mode` (optional): `diarize` or `transcribe`. Auto-detected from the title (below); an explicit value always
  wins.
- `keyterms` (optional): up to 100 names/terms to bias the recognizer toward (company, product and speaker names,
  jargon, acronyms). Strongly recommended when the audio mentions proper nouns ASR is likely to mangle.
  `keyterms` actually biases the recognizer, far more than a Whisper-style prompt. Always pass
  at least the topic/company name when you can infer it from the title (e.g. `["CompanyName"]` for a
  `CompanyName 강연` recording).

### Transcription mode routing

Pick the mode from the title or label (case-insensitive):

- **diarize** — contains any of: `회의록`, `회의`, `미팅`, `meeting`, `interview`, `인터뷰`, `1on1`, `1:1`, `원온원`.
- **transcribe** — contains any of: `강연`, `세미나`, `교육`, `특강`, `강의`, `lecture`, `seminar`, `talk`, `발표`.
- **neither** — if the user didn't pass `mode`, ask: *"화자 분리(diarize)가 필요한 회의 녹음인가요, 아니면 화자
  분리 없이 전사만 하면 되는 강연/세미나류인가요?"* Don't silently guess.

## Config (.env)

Personal values live in the repo `.env`, not in this file. Load it once at the top of the run:

```bash
SKILLS_REPO="$(dirname "$(readlink ~/.claude/skills/voice-memo-2-meeting-note)")"
set -a; source "$SKILLS_REPO/.env"; set +a
```

`OBSIDIAN_VAULT` (the vault root) is required for every run; the Notion IDs only for an opt-in upload. If a
needed variable is unset, the `.env` is missing or incomplete — tell the user to `cp .env.example .env` and fill
it in.

## Obsidian output (PRIMARY — always)

The Obsidian vault is the primary destination (user instruction, 2026-07-05). **Every run writes here, whether or
not a Notion upload happens.**

- Vault: `$OBSIDIAN_VAULT` (folder structure and conventions: the vault's own `CLAUDE.md`)
- Folder: `50 Meetings/` (meetings AND lectures both go here)
- Two files per run, wiki-linked:
  - `50 Meetings/YYYY-MM-DD <제목>.md` — summary note
  - `50 Meetings/YYYY-MM-DD <제목> (전사).md` — raw transcript
  - Date = the **recording date** (Voice Memos `ZDATE`, or file mtime), not today.
  - Filenames must be unique vault-wide — wiki links resolve by filename.

Summary note frontmatter:

```yaml
---
date: YYYY-MM-DD          # recording date
type: meeting | lecture
mode: diarize | transcribe
participants: [도현, ...]  # diarize mode only
source: <audio filename>
duration_min: NN.N
cost_usd: 0.NNN
notion: <page URL>         # add only after an opt-in Notion upload succeeds
---
```

The summary formats in Step 4 name Notion block types; in the Obsidian note write each as its markdown
counterpart below. Write the markdown FIRST; Notion blocks are converted from it only
when the user opted in, and the content must match 1:1:

- `callout` TL;DR → `> [!tip] TL;DR` Obsidian callout
- `quote` blocks → `>` blockquotes
- `to_do` (Action Plan) → `- [ ]` checkboxes
- `heading_1/2/3`, bullets, numbered lists, **bold** → plain markdown 1:1
- End the summary note with: `→ 원문 전사: [[YYYY-MM-DD <제목> (전사)]]`

The transcript note starts with a backlink to the summary note, then one paragraph per speaker turn
(`[MM:SS] 이름: …`) in diarize mode, or plain paragraphs in transcribe mode.

## Preflight

Run these once at the top of the workflow and bail out with a clear message if anything is missing:

1. `[ -f "$AUDIO_FILE" ]` — file exists and is readable.
2. `ELEVENLABS_API_KEY` is set. If not, instruct the user to `export ELEVENLABS_API_KEY=...` in their shell (or
   run `/setup-api-key`). Never ask them to paste it in chat.
3. **Ask whether to ALSO upload to Notion.** The Obsidian save always happens and needs no confirmation. Ask once:
   *"옵시디언(50 Meetings)에는 자동 저장돼요. 노션에도 올릴까요?"* If the user already said so in the request
   ("노션에도 올려줘" → yes; "옵시디언에만" → no), don't re-ask. **If yes**, read
   [notion.md](references/notion.md) now and run its Notion preflight; it uses the DODO-SPACE default without
   asking workspace or visibility questions. **If no**, skip Step 6 entirely.
4. `command -v python3` resolves and `python3 -c 'import elevenlabs'` succeeds. If not, run
   `python3 -m pip install --user elevenlabs` (or `uv pip install elevenlabs`). On macOS the system `python3` is
   Apple's Xcode build, so `--user` is the safe fallback; its script dir isn't on PATH, which doesn't matter
   because the scripts run through `python3`.
5. `command -v ffprobe` resolves (duration → cost estimate; the audio goes to Scribe v2 without re-encoding). On
   macOS: `brew install ffmpeg`.
6. **Confirm the language.** Always ask: *"녹음 언어가 한국어 맞나요? (다른 언어면 알려주세요)"* — even when the
   title looks Korean. A wrong language hint silently produces broken transcripts. Default suggestion: `kor`. Set
   `LANG_HINT`.
7. **Confirm the mode** if the title doesn't clearly indicate it (see "Transcription mode routing"). Surface the
   picked mode — and the Notion target, if the user opted in — before spending credits.
8. **Diarize mode: ask for the participant list before transcribing.** Pass the names as `keyterms` (the most
   effective bias against name mishears) and use them for the `speaker_X → 실명` mapping. Always pre-include
   **the user's own name**; ask only for the others: *"이 회의에 본인 외에 누가 참여하셨나요? (이름을 콤마로
   구분해 알려주세요)"*. Skipping this, or relying on title-derived keyterms alone, has repeatedly produced wrong
   mappings — Scribe drifts Korean names into similar-sounding alternatives even with partial keyterms — and cost
   whole archive-and-rebuild cycles. Add any company/brand names in the title to keyterms too. Skip this step in
   transcribe mode.
9. **Cost preview** — compute and stash the estimate for the post-run report. Do NOT ask the user to confirm the
   cost; proceed automatically.

## Cost estimation

Get the duration once and reuse it:

```bash
DUR_SEC=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$AUDIO_FILE" | cut -d. -f1)
DUR_MIN=$(awk "BEGIN { printf \"%.2f\", $DUR_SEC / 60 }")
```

Rate (point-in-time; verify in the [ElevenLabs dashboard](https://elevenlabs.io/app/usage) if a precise quote is
needed — pricing varies by plan tier and can change):

| Provider   | Model       | $ / min  | $ / hour |
|------------|-------------|----------|----------|
| elevenlabs | `scribe_v2` | ~$0.0067 (≈ $0.40/hr business tier; free/creator tiers differ) | ~$0.40 |

`EST_COST_USD = DUR_MIN × 0.0067`, rendered with two decimals. Stash it for the report:

```bash
mkdir -p "$OUT_DIR"
echo "$EST_COST_USD" > "$OUT_DIR/cost_estimate.txt"
echo "$DUR_SEC" > "$OUT_DIR/duration_sec.txt"
```

## Steps

Run the scripts as files, as below. Don't paste their code into inline heredocs: a backgrounded `bash` call with
an inline `<<'PY'` heredoc once stalled silently after its first line.

### 1. Set up the output dir

```bash
JOB_ID="$(basename "$AUDIO_FILE" | sed 's/\.[^.]*$//')-$(date +%Y%m%d-%H%M%S)"
OUT_DIR="$HOME/voice-memo-2-meeting-note-runs/$JOB_ID"
mkdir -p "$OUT_DIR"
SKILL_DIR="$SKILLS_REPO/voice-memo-2-meeting-note"
```

### 2. Transcribe with Scribe v2 (single request)

One call handles the whole file (≤ 3 GB / 10 hr):

```bash
python3 "$SKILL_DIR/scripts/transcribe.py" "$AUDIO_FILE" "$OUT_DIR" \
  --mode "$MODE" --lang "$LANG_HINT" --keyterms "${KEYTERMS_JSON:-[]}"
# KEYTERMS_JSON: optional JSON array of up to 100 strings, e.g. '["CompanyName","ProjectX","Q4 OKR"]'
```

It writes `$OUT_DIR/elevenlabs.raw.json` (text, language, words with timestamps, type and speaker). It calls
plain `.convert()`: `with_raw_response` from openai-py raises `AttributeError` here, so trace request-level
usage by timestamp in the dashboard. The script
sets a 1200-s client timeout: Scribe v2 takes ~4–5 min server-side for a 60-min recording, and the SDK's default
~60-s read timeout raises `httpx.ReadTimeout` long before that.

Audio events (laughter, applause, crowd noise) come through as words with `type=audio_event`, like
`[사람들 웅성거리는 소리]`. They are useful context for the summary, not noise.

### 3. Merge into the renderable transcript

```bash
python3 "$SKILL_DIR/scripts/merge_transcript.py" "$OUT_DIR" --mode "$MODE"
```

It writes `merged.transcript.json` — speaker turns (`segments`) in diarize mode, ~1500-character paragraphs in
transcribe mode — and the same flattened as `merged.transcript.txt` for reading. Speaker IDs are stable across
the whole file, so there is no per-chunk reset caveat to disclose.

### 4. Summarize

You (Claude) write the summary directly from `merged.transcript.txt`. For long transcripts (> 25k tokens) don't
read it in one shot: use `Read` with `offset`/`limit`, or split it into ~10k-character `part_NN.txt` files and
read those in parallel.

The format depends on the mode. Read the reference for it first:

- diarize (meetings) → [meeting-minutes.md](references/meeting-minutes.md): thematic Q&A 회의록 with Action Plan,
  and [meeting-minutes-example.md](references/meeting-minutes-example.md) for the depth and tone to match
- transcribe (lectures, seminars) → [lecture-writeup.md](references/lecture-writeup.md): 강연정리 write-up

Match the summary language to the audio language. Korean audio → Korean notes.

### 5. Write the Obsidian notes (ALWAYS — primary output)

Write both files described in "Obsidian output" **before** any Notion work, so the deliverable is safe even if
Notion fails or was declined:

```bash
MEET_DIR="$OBSIDIAN_VAULT/50 Meetings"
REC_DATE=<recording date YYYY-MM-DD>   # Voice Memos ZDATE / file mtime
BASE="$REC_DATE $TITLE"
# → "$MEET_DIR/$BASE.md"        (summary, with frontmatter)
# → "$MEET_DIR/$BASE (전사).md" (raw transcript)
```

- If a file with the same name already exists, append ` (2)` rather than overwriting — never clobber a note.
- Keep a copy of the rendered markdown in `$OUT_DIR` too (`summary.md`, `transcript.md`) as the run artifact.
- The vault is a git repo. Do NOT auto-commit — leave the new notes for the user's normal vault workflow unless
  they ask.

### 6. Upload to Notion *(opt-in only)*

Follow [notion.md](references/notion.md): build the payload from the notes just written, create the main page
and the "원문 전사" sub-page, then add `notion: <page URL>` to the summary note's frontmatter.

### 7. Report back

The ElevenLabs API returns no billed amount in-band, so the actual cost is a deterministic recompute from the
duration saved in preflight; the dashboard remains the source of truth for invoices.

```bash
DUR_SEC=$(cat "$OUT_DIR/duration_sec.txt")
DUR_MIN=$(awk "BEGIN { printf \"%.2f\", $DUR_SEC / 60 }")
RATE_PER_MIN=0.0067
ACTUAL_COST=$(awk "BEGIN { printf \"%.3f\", $DUR_MIN * $RATE_PER_MIN }")
EST=$(cat "$OUT_DIR/cost_estimate.txt")
echo "💸 Actual transcription cost: \$$ACTUAL_COST USD ($DUR_MIN min × \$$RATE_PER_MIN/min) — estimated \$$EST"
echo "    Verify in dashboard: https://elevenlabs.io/app/usage"
```

Then print:

- The Obsidian note paths (summary + 전사) — always.
- The Notion page URL (clickable) — only if the user opted in and it was created.
- The path to the saved local transcript JSON (the user's backup).
- The mode used and any keyterms passed.
- The actual cost line above.

If the actual cost differs from the estimate by > 20 %, call it out — the rate constant here is probably stale.

## Failure handling

- ElevenLabs 401 → API key invalid; instruct the user to refresh `ELEVENLABS_API_KEY`.
- ElevenLabs 422 → invalid parameters (most often a bad `language_code` or an unsupported audio container).
  Surface the exact error.
- ElevenLabs 429 → rate limited; back off and retry once with jitter.
- Notion errors → see [notion.md](references/notion.md).

## Notes

- Keep the run folder `~/voice-memo-2-meeting-note-runs/<job-id>/`. Don't delete it after upload: a failed Notion
  create can then be retried without re-billing ElevenLabs.
- Don't echo `ELEVENLABS_API_KEY` or `NOTION_API_TOKEN` in any logs.
- Script tests: `python3 -m unittest discover -s voice-memo-2-meeting-note/tests` from the repo root.
