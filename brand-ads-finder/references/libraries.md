# Ad libraries

What each library shows, how to search it so other-named accounts surface, and how to read and extract ads.
`ad_search.py urls` prints every search URL below for the brand, each of its domains and each alias.

## Contents

- [1. Libraries](#1-libraries)
- [2. Finding ads run from other accounts](#2-finding-ads-run-from-other-accounts)
- [3. Reading the Meta library](#3-reading-the-meta-library)
- [4. Extracting ads](#4-extracting-ads)
- [5. Per-ad checks](#5-per-ad-checks)

## 1. Libraries

| Library | Coverage | What it gives | Limits |
|---|---|---|---|
| [Meta Ad Library](https://www.facebook.com/ads/library/) | All active ads on Facebook, Instagram, Messenger, Audience Network, worldwide | Every running creative, start date ("Started running on"), platforms, number of versions using the same creative, page transparency. Inactive ads only for EU-delivered ads and political ads | No spend or reach outside EU/political |
| [Google Ads Transparency Center](https://adstransparency.google.com/) | Search, YouTube, Display, Shopping, Maps; by advertiser or domain | Creatives with first and last shown dates, format, region; verified advertiser name (often the legal entity) | No spend. Text ads show only the latest version. The advertiser search is a text box (no URL parameter) |
| [LinkedIn Ad Library](https://www.linkedin.com/ad-library/) | Ads run on LinkedIn in the last year | Creative, run dates; for EU, impressions ranges and targeting | Matters for B2B |
| [TikTok Ad Library](https://library.tiktok.com/ads) | Ads shown in the EU/EEA | Creative, run dates, reach ranges, targeting | Korea-only advertisers are usually absent; use [TikTok Creative Center Top Ads](https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en) by industry instead |
| Naver / Kakao search ads | No public library | Search the brand, its domain and 2–3 category keywords on naver.com; note who appears in 파워링크, 브랜드검색, 쇼핑검색 | A snapshot only; record the date and the query. Some browser tools block naver.com: use another of the three browsers |

## 2. Finding ads run from other accounts

The official page is often not the only advertiser.

- **Three searches in Meta, then repeat.** Search the brand name (loose), each website address (exact phrase,
  `"pully.today"`, in the country and worldwide) and each account name found so far (exact phrase). The domain
  search seems to match text shown on the ad (copy or link caption), so an ad that shows no address can be missed
  there; the account-name rounds catch those. A link hub is searched with its path (`"linktr.ee/<id>"`); its
  bare host would match every brand on it. A loose domain search is noisy because the
  domain's words match unrelated ads. Group results by page name: a page with a different name whose ads link to
  the brand's domain or show its product is the brand's (in testing, 풀리사주 ran its top ad from a page called
  Wellnessode). Search that name next and open its page view for ads that do not mention the brand at all.
- **Page view.** The page ID for `view_all_page_id` comes from "See ad details" → the page link; a profile link
  in an ad card is not a page ID.
- **Google / YouTube.** Search the domain as well as each advertiser name; a domain search returns ads from every
  verified advertiser that points to it (legal entity, agency, reseller). For a YouTube ad, open the video and
  check which channel uploaded it: ad videos are often unlisted uploads on a separate channel and never appear on
  the brand's own channel. Search that channel's name as an advertiser too.
- **Who is behind an account:** Google's verified advertiser name, Meta's "Page transparency" (organization,
  creation date, name changes, admin countries), and the site footer's 상호. A separate ad account is a finding in
  itself: a test brand, a new positioning or a planned rebrand.

## 3. Reading the Meta library

- **Longevity is the proxy for performance.** An ad still running after 30, 60, 90 days is almost always
  profitable. Buckets: > 90 days, 30–90, < 30 (tests).
- **Impressions order.** With `sort_data[mode]=total_impressions&sort_data[direction]=desc` (the URLs include it)
  the card order is the impressions rank. Meta shows no numbers outside the EU, so the rank is `추정`.
  "Low impression count" on a card marks an ad that is not getting delivery.
- **Versions** ("N ads use this creative") show what is being scaled.
- **Clusters**: group ads by hook (on-screen text or first line), angle (pain, aspiration, social proof, price,
  founder story, comparison), format (UGC talking head, static, carousel, demo, meme), offer (discount, free
  trial, bundle) and landing URL. The cluster with the most long-running ads is the core message.
- **Creators**: "Paid partnership with @creator" marks whitelisted creator ads. List the creators.

## 4. Extracting ads

On a Meta result page scrolled to the end, each card's text starts after `Library ID: `. In Claude in Chrome,
run this with `javascript_tool` and read it back in pages (a result is cut near 2,500 characters and text that
looks like a query string is refused, so strip `? & = ; %`):

```js
window.__ads = document.body.innerText.split(/Library ID: /).slice(1).map(p => {
  const id = p.slice(0, 16).trim(), sp = p.indexOf('Sponsored');
  const start = (p.match(/Started running on ([A-Za-z]+ \d+, \d{4})/) || [])[1] || '';
  const page = sp > 0 ? p.slice(0, sp).split('\n').filter(Boolean).slice(-1)[0] : '';
  const copy = (sp > 0 ? p.slice(sp + 9) : p).replace(/\s+/g, ' ').slice(0, 160).replace(/[?&=;%]/g, ' ');
  return [id, start, page, /Low impression count/.test(p) ? 'low' : '', copy].join('|');
});
window.__ads.length   // then window.__ads.slice(0, 5).join('\n'), and so on
```

With Aside or ego lite, give the same URL in a read-only brief and ask for one line per ad in the
`ads_raw.txt` format. Some tools mask long digit runs as card numbers; record such an ID as `(마스킹됨)` and find
it again from the ad details panel if it matters.

## 5. Per-ad checks

| Check | How | Record |
|---|---|---|
| Ad details (Meta) | "See ad details" on the card: versions, platforms, EU reach if shown. For a non-official page, open the page and "Page transparency" | Versions, platforms, page creation date, name changes, admin countries |
| First frame | The video thumbnail in the card is the first frame; screenshot it, or open the video and screenshot frame 0 | `shots/ad-<library>-<id>.png`, the on-screen text word for word, what the frame shows |
| Landing | Open the ad's link | Landing URL and the offer on it (price, free trial, discount) |
| YouTube ad | Ads Transparency → open the video ad → the uploading channel | Channel name, unlisted or not, first and last shown dates |
