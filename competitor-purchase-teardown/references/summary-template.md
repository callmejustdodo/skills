# Masked summary layout

One file per service, `<summary-dir>/<service>/README.md`, plus `images/` with two or three screenshots that show no
personal data (landing, payment page). Keep an index table one level up: service, link, amount paid, status.

```markdown
# <Service> (<domain>) — purchase record, <YYYY-MM-DD>

<One paragraph: what was bought, with which inputs (described, never the values), and where the raw files are
(outside the repository).>

## Summary

| Item | Finding |
| --- | --- |
| Model | One-off price, credits, subscription; unit prices |
| Bought | Product or bundle and the amount paid |
| Used | What the purchase was spent on |
| Payment | Widget and PG, the method used, other methods listed |
| Account | Login required? When? Which providers? |
| Preview | What is free before paying |
| Wait | Generation time per product, and what the page says about it |
| Delivery | On screen, PDF, link, message (SMS, 알림톡, email) |
| Refund | The policy, with the terms article |
| Service period | How long credits and results last |

## Products and what each delivered

| Product | Price | Inputs asked | Free before paying | Server time | Result (sections, length) | PDF |

## Flow and timing

| Step | Elapsed | Note |
(from timeline.log marks; 0:00 is the landing)

![Landing](images/01-landing.png)

## How results are served

<Endpoints by role, the delivery pattern, documents and their fields, ids that tie results to a purchase.>

## What the API exposes

<Model names, token and cost records, analytics events, counters, extra stored data. Each with its source and a
note on what it does not prove.>

## Footer and business information

<Company, representative, registration and mail-order numbers, address, contact, as printed.>

## Not yet recorded

<Messages on the owner's phone, mobile viewport pass, anything that needs an extra request.>
```

## Checklist before committing

- No birth date, time, phone number, real name, email, address, order id, user id, token or cookie anywhere,
  including screenshots and image file names.
- Report text is summarized by structure and length; any quote is a short phrase.
- Every number has a source (screen, terms article, HAR request or document).
- Prices in KRW as printed; dates as YYYY-MM-DD.
- Run the repository's documentation checks if it has them.
