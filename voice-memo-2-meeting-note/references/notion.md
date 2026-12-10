# Notion upload (opt-in only)

Read this only when the user opted into Notion upload (SKILL.md Preflight 3). It covers the destination, the
Notion preflight checks, building the page payload, creating the main page and its transcript sub-page, Notion
failures and the API's quirks. The Obsidian notes are already written by then (SKILL.md Step 5); the Notion page
mirrors them block for block.

## Destination

**DODO-SPACE is the sole automatic workspace** (user instruction, 2026-10-03). All automatic uploads, including
1on1s, go to DODO-SPACE's personal `Meeting Notes` database (user-confirmed 2026-07-16). Do not ask the user to
choose a workspace or visibility after they opt in: the workspace is personal, so pages in its `Meeting Notes`
DB need no public/private distinction.

All workspace, database and data-source IDs live in the repo `.env`. The automatic destination uses
`$NOTION_WS_LEGACY`, `$NOTION_DEFAULT_DB` and `$NOTION_DEFAULT_DS`. If these are unset, the `.env` is missing or
incomplete: tell the user to `cp .env.example .env` and fill it in.

Routing:

- **All automatic uploads, including 1on1s:** data source `$NOTION_DEFAULT_DS` (db `$NOTION_DEFAULT_DB`). The
  schema is `Meeting name` (title), `Date`, `Attendees` (people), `Category` (multi_select). A 1on1 title still
  selects diarize mode, but must not automatically use the primary-workspace `$NOTION_1ON1_DS`,
  `$NOTION_1ON1_DB` or parent page.
- **Explicit override only:** a user-provided URL, workspace, private parent or `database_id`, or the older
  `$NOTION_MEETING_DS` / `$NOTION_MEETING_DB`, only when the user explicitly asks for that destination. An
  explicit `database_id` option always wins. Infer and pin the workspace compatible with that target; do not
  probe or suggest unrelated workspaces. Ask about destination or visibility only when the user supplies another
  target whose routing details are incomplete. If the user targets another workspace, the integration must be
  installed there too.

Surface the target together with the transcription mode before spending credits.

## Notion preflight

Run these right after the user opts in, before transcribing:

1. `command -v ntn` resolves. If missing, install with `curl -fsSL https://ntn.dev | bash` (ask first).
2. Notion auth works: `ntn doctor` reports `Token valid ✔`. The CLI accepts either `NOTION_API_TOKEN` (only
   needed to override) *or* a stored `ntn login` session, so don't require the env var. If the token is invalid,
   prompt the user to `ntn login` (it opens a browser). The `Workers enabled` / `list workers` warnings are
   irrelevant: this skill only uses the Pages API.
3. Pin the workspace for the whole run and keep it exported for every create and PATCH:

   ```bash
   export NOTION_WORKSPACE_ID="$NOTION_WS_LEGACY"
   ```

   `ntn` persists the last-used `NOTION_WORKSPACE_ID` into `~/.config/notion/config.json` →
   `defaultWorkspaceIds.prod`, so a prior run can drift the default and make every `ntn api` call 404
   (`Could not find data_source`): the data-source id is invisible from the wrong workspace. Verify with
   `ntn api v1/users/me` → `bot.workspace_name` matches DODO-SPACE. If the workspace isn't in
   `~/.config/notion/workspaces.json`, the user must `ntn login` to it first.

## Build the page payload

Convert the already-written Obsidian markdown into Notion blocks: same content, block for block (mapping in
SKILL.md "Obsidian output"). The schema is known, so no discovery is needed:

- `Meeting name` — **title** (required): the page title (audio filename without extension, or user override)
- `Date` — date: the **recording date** in `YYYY-MM-DD`, the same date as the Obsidian note
- `Attendees` — people: leave empty unless the user supplies user IDs
- `Category` — multi_select (optional)
- `Created by` / `Last edited by` / `Last updated time` / `생성 일시` — auto-managed

`parent` is `{ "data_source_id": "$NOTION_DEFAULT_DS" }`, or the explicit override. Notion's 2025+ API requires
`parent.data_source_id`, not `parent.database_id`, when the DB has a `data_sources[]` array; the legacy form
silently fails or routes to the wrong place. If the user renames the title property or moves the database,
refresh both the data-source id and the title property name here, and re-verify with
`ntn api v1/data_sources/<id>`.

**Main page blocks:** follow the summary format for the mode (lectures ~150–300 blocks; meeting minutes ~40–80,
a ~35-min meeting with 8–13 Q&A pairs lands around 60–65). The raw transcript does NOT go on the main page in
either case: it lives in a sub-page so the main page stays scannable.

**Sub-page "원문 전사 / Raw Transcript":**

- Diarize mode: one `paragraph` per speaker turn from `merged.transcript.json` `segments`
  (`[MM:SS] 이름: text…`)
- Transcribe mode: one `paragraph` per paragraph from `chunks[0].paragraphs` (no speaker prefix, no
  per-paragraph timestamp; the file is one continuous pass so timestamps mid-text rarely help the reader)

**API limits — respect these or the request 400s:**

- Each `rich_text.text.content` ≤ 2000 chars. Split long segments across several `rich_text` entries within the
  same paragraph block.
- ≤ 100 child blocks per request, and this applies to `POST /v1/pages` too, not only to
  `PATCH /v1/blocks/<id>/children`.
- ≤ 100 nesting levels (not a concern here; we stay flat).
- `child_page` blocks cannot be created in a `children` array. To create a sub-page, POST to `v1/pages` with
  `parent: {page_id: <parent>}`.

## Create the main page, then the transcript sub-page

`ntn api` reads the request body from stdin. Its `-d` flag only accepts an inline JSON string, not `-d @file`.

**Phase 1 — main page (summary only):**

```bash
cat main_payload.json | ntn api v1/pages -X POST
```

```json
{
  "parent": {"data_source_id": "<DATA_SOURCE_ID>"},
  "properties": {
    "Meeting name": {"title": [{"text": {"content": "<TITLE>"}}]},
    "Date": {"date": {"start": "<RECORDING DATE YYYY-MM-DD>"}}
  },
  "children": [ /* first ≤ 100 blocks */ ]
}
```

Capture `.id` as `MAIN_PAGE_ID` and `.url` for the report. When the main page has more than 100 blocks (always
for the lecture format, sometimes for long minutes), split the block list into ≤ 100-block chunks, POST the first
with the page metadata, then PATCH the rest in order:

```bash
cat main_extra_2.json | ntn api "v1/blocks/$MAIN_PAGE_ID/children" -X PATCH
cat main_extra_3.json | ntn api "v1/blocks/$MAIN_PAGE_ID/children" -X PATCH
# ... one PATCH per additional chunk
```

PATCH preserves insertion order, so the page reads top to bottom as the chunked list does. Verify each
response's `results.length` matches what you sent.

**Phase 2 — "원문 전사" sub-page under the main page:**

```bash
cat subpage_payload.json | ntn api v1/pages -X POST
```

```json
{
  "parent": {"page_id": "<MAIN_PAGE_ID>"},
  "properties": {
    "title": {"title": [{"text": {"content": "원문 전사 / Raw Transcript"}}]}
  },
  "children": [ /* up to 100 transcript blocks */ ]
}
```

Pages under a page parent use the literal key `title` (not the DB's title property name) because they aren't
database rows. Capture `.id` as `SUB_PAGE_ID`, and append the rest of a long transcript in batches of ≤ 100:

```bash
cat batch.json | ntn api "v1/blocks/$SUB_PAGE_ID/children" -X PATCH
```

Notion renders the sub-page as a clickable `child_page` block on the main page; no extra linking is needed.
Then add `notion: <page URL>` to the Obsidian summary note's frontmatter.

## Failures

- 401/403 → the stored session or token is invalid: have the user run `ntn login` again (or refresh
  `NOTION_API_TOKEN` if they set one to override).
- 404 on the database → either the integration isn't shared with that database (tell the user to share it in
  the Notion UI), or the workspace drifted (re-export `NOTION_WORKSPACE_ID` and check `ntn api v1/users/me`).
- 400 with `body.children.length` → the batching broke; reduce the batch size and retry the failed batch only.

The local run folder keeps the transcript JSON, so a failed upload can be retried without re-billing ElevenLabs.

## Editing an existing page

- **Archive with `in_trash: true`, not `archived: true`** in the 2025+ API. Sending `archived` returns
  `400 body failed validation: body.archived should be not present`; the response field is also `in_trash`
  (`archived` reads as `None`). Archiving a parent makes its children inaccessible too, so recreate sub-pages
  after archiving a main page.
- **Inserting blocks mid-page** with the `after` field requires `--notion-version 2022-06-28`; the current default
  rejects `after` on `PATCH v1/blocks/<id>/children`. Use it for positional insertion, e.g. adding the Q&A section
  or an Action Plan to an existing page.
- **Moving a page between workspaces = recreate + trash, not edit.** A page can't be reparented across
  workspaces via the API: rebuild the payloads for the new data source or parent, POST the new page (and sub-page
  batches), then trash the old one with `{"in_trash": true}`.
