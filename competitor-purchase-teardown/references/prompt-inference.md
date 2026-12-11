# Estimating the prompt from the outputs

The prompt itself is never in the HAR and is never asked for. The estimate comes from what the outputs and the
service's own records show, then from testing a draft on the same model.

## Evidence

1. **Output schema.** Field names, order, nesting and enums in the result documents are usually the structured-output
   schema verbatim (Korean keys like `한마디로_표현하면` included). Card objects with `id`, `label`, `group`, `hook`
   fields show the prompt asks for those.
2. **Inputs.** What the request or the chart document carries (computed chart, answers to the question flow, today's
   date, the name). Whatever appears in every output but not in the inputs was written into the prompt.
3. **Model and tokens.** Model name, input and output tokens and thinking tokens from the cost records. Input tokens
   minus the measured size of the inputs is roughly the instruction and example text: a large gap (tens of thousands
   of tokens) means long style guides or examples.
4. **Two runs.** The same inputs twice (or under another name) show what is fixed by the prompt and what is sampling.

## Measure the outputs

With `compare_outputs.py --real a.json [--real b.json] --gen ...` (generated side can be empty at first, by passing a
real file again):

- paragraphs per section, bold spans per section, section length range, title length range;
- recurring devices: hook types, address form (`~님`), signature phrases, emoji, ending style;
- specific conclusions both runs reach (put them in a claims file): these come from the inputs plus fixed rules.

## Draft

Write the draft as the service likely did: role, audience and tone; input placeholders; the output schema; then
format rules with numbers taken from the measurements ("각 항목 3문단, 굵게 3곳, 공백 포함 450~530자"). Keep it in
the output language.

## Test

```bash
python3 <SKILL_DIR>/scripts/gemini_run.py --prompt draft.md --vars vars.json --schema schema.json --out gen-v1.json
python3 <SKILL_DIR>/scripts/compare_outputs.py --real real-1.json --real real-2.json --gen gen-v1.json --claims claims.json
```

`vars.json` holds the inputs taken from the analysis folder; keep it outside any repository. Iterate on what differs
(too short, too few bold spans, missing hooks) and keep a table of versions with their measurements.

Lessons from the first run:

- `finishReason: MAX_TOKENS` on long reports: raise `--max-tokens`.
- Integer fields in the schema can degenerate into thousands of digits; use STRING with a format rule instead.
- Lengths drift short unless the prompt states a character range per field and per paragraph.
- Similarity between two real runs is low (about 0.1 on the first 6,000 characters for long Korean prose). A draft
  that reaches the same level and the same conclusions is as close as the evidence allows; do not chase more.

## Write-up

`inferred-prompts.md` next to the summary: evidence used, measured structure, the draft prompt(s), the test table
(version, structure match, conclusions matched, similarity), limits (only the outputs, one model, one input set),
and what it means for the user's own product. Label the prompt as an estimate.
