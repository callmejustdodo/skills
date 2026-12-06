# Waitlist form → Google Sheets

The page posts each form to `WAITLIST_ENDPOINT` (a constant near the end of `index.html`) as
`application/x-www-form-urlencoded` with `mode: 'no-cors'`. Empty endpoint = demo mode: the done message shows,
nothing is stored. `assets/apps-script.gs` is the receiving end.

## What the user does once (walk them through it in Korean)

1. Create a Google Sheet.
2. Extensions → Apps Script. Replace the editor content with `assets/apps-script.gs`, save.
3. Deploy → New deployment → type "Web app", execute as "Me", access "Anyone". On the first deploy Google asks
   for permission; it is their own script, so Advanced → "Go to (project name)" approves it.
4. Send you the web app URL (`https://script.google.com/macros/s/…/exec`).

## What you do with the URL

1. Put it in `WAITLIST_ENDPOINT = '…'` in `index.html`. Change nothing else in the form wiring.
2. Redeploy (Step 7 in SKILL.md) and run `verify_deploy.py --expect "<the URL's /macros/s/ id>"` so the live
   page carries the new endpoint.
3. Ask the user to submit once on the live page and confirm a `대기명단` tab with a row appeared. The page
   cannot tell (no-cors), so the sheet is the only proof.

## Rules worth repeating to the user

- The script stores a row only when `name`, `phone` and `consent=동의` are present. Values starting with
  `=`, `+`, `-`, `@` get a leading `'` so the sheet never runs them as formulas; each value is cut at 500 chars.
- If the form fields change, `FIELDS` and `HEADERS` in the script must change in the same order.
- After editing the script: Deploy → Manage deployments → edit the existing deployment → new version. A new
  deployment has a new URL, which then has to go into `WAITLIST_ENDPOINT` again.
- Two forms on one page (a short hero form and a full form) both post to the same endpoint, so one person can
  appear on two rows.
