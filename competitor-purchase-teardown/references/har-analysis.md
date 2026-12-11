# Reading the HAR

The recording is the owner's own session. Everything here reads the file; nothing is sent to the service again.

## Order of work

1. **`index`**: hosts by count, then one line per API shape (ids replaced by `:id`) with count, MIME type, largest
   size and slowest time. This is the map. Mark which shapes are the service's own API, which are auth, payment,
   analytics and the result channel.
2. **Result delivery.** Find how the finished text reaches the page. Common patterns:
   - one POST that returns the whole result after the model finishes (look at its time: that is the generation time);
   - a POST that starts work, then polling (`status`, `purchase-status`);
   - a stream (SSE `text/event-stream`, WebSocket frames, Firestore `Listen/channel` long-poll).
   For Firestore, run `firestore`: it decodes the `<len>\n<json>` WebChannel chunks into plain documents, and
   `versions` shows how many times each document was rewritten while it filled in.
3. **`calls --match`** on the generation endpoints: start time, seconds, status and the start of the body. A duplicate
   call during generation that returns `202` or "in progress" shows the server ties work to a purchase.
4. **`scan`**: prompt-like strings, model names, token counts and prices in request and response bodies. A prompt
   rarely reaches the browser, but model names and usage records often do, inside the result documents.
5. **`costs`**: every object in the decoded documents that has token or price fields: model, input and output tokens,
   thinking tokens, duration, USD and KRW. These are the service's own records (usually the model API's usage
   metadata saved next to the result). Say so, and say they cannot be verified from outside.
6. **`events`**: analytics event names (GA4 `en=`, PostHog-style `"event"`, Meta pixel `ev=`). They show the funnel
   steps the service measures and any A/B variant names.

## What to record for the summary

- Stack: hosting, framework, auth provider, database, payment widget and PG, analytics, error tracking.
- Purchase linkage: ids on each result (`purchaseId`, `chargeId`, order id), retry counters, status per part.
- Automatic refunds or credit returns for failed generations.
- Public counters (user counts on the home page), feature flags, paid add-ons visible in the API.
- Data the service stores beyond what the screen shows (extra charts, other divination systems, raw inputs).
- Generation time per product, from the request timings, next to the time the screen suggests.

## Limits to state

- Server-side prompts and logic are not in the HAR. Inferences about them are labeled as estimates.
- Cost fields are the service's own numbers.
- Whether a finished result regenerates on another call, and anything else that needs an extra request, is not tested.

## Practical notes

- Large HAR: never `cat` it. Use `index --out` once and work from `entries.json` for ad-hoc questions.
- Bodies may be base64; `har_tools.py` decodes them.
- Printed bodies have dates and times masked, but still avoid printing whole result bodies into the chat.
- A Playwright trace (`trace.zip`) also opens in `npx playwright show-trace` for a visual timeline.
