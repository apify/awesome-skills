# Gotchas — apify-bulk-website-screenshots

Cost guardrails, error recovery, and common pitfalls. The agent reads this
on demand when building inputs or when a run fails.

Disclosure: the Actors described here are paid and were built by the author of this skill (`flintlike_settee` on the Apify Store).

## Cost guardrails

All three Actors use `PAY_PER_EVENT`. Prices checked on 2027-01-01. Before running, check the current price:

```bash
curl -s "https://api.apify.com/v2/acts/flintlike_settee~website-screenshot-api"
```

| Actor | Free results (the start fee of the run still applies) |
|-------|--------------------------------------------------------|
| `flintlike_settee/website-screenshot-api` | Timeouts, network and DNS errors, pages skipped by robots.txt, blocked addresses, HTTP errors while `failOnHttpError` is on, images over the size cap, blank or nearly uniform captures, duplicate URLs |
| `flintlike_settee/sitemap-url-extractor` | Anything not written to the dataset, including empty sitemaps and sitemaps that could not be read |
| `flintlike_settee/bulk-url-status-checker` | Timeouts after retries, HTTP 429, URLs skipped by robots.txt, connection failures, duplicate URLs. HTTP 403, 404, 5xx, DNS and TLS errors **are** charged |

### Estimates at default memory

| Task | Estimated cost |
|------|----------------|
| 10 screenshots | $0.001 + 10 × $0.0025 = $0.026 |
| 100 screenshots | $0.251 |
| 1,000 screenshots | $2.501 |
| 10,000 sitemap URLs (the sitemap Actor's default limit, per site) | $0.002 + 10,000 × $0.0004 = $4.002 |
| 20 pages through sitemap, pre-check and screenshots | up to $0.010 + $0.018 + $0.051 = $0.079 |

### What makes a run unexpectedly expensive

- Running the sitemap Actor without lowering `maxUrlsPerSite`. The limit applies per start site.
- Passing every extracted sitemap URL to the screenshot Actor.
- Adding the status checker when the user only wants images. Failed screenshots are already free.
- Capturing the same pages at several window sizes, in several formats, or on a recurring schedule. Each saved image is a separate charge.
- Splitting a list into many small runs, or retrying the whole list. Every run pays a start fee.
- Raising memory. The start fee grows with the memory allocated.
- Setting `failOnHttpError: false`: saved images of error pages are charged.

Full-page captures, JPEG and WebP cost the same as a plain viewport PNG.

### Confirmation thresholds (suggested)

- Tell the user the estimate before every run.
- More than 100 screenshots, or estimated total **>$1** → require explicit user confirmation before running.
- Always present cost as a **rough estimate** ("around $X"), not a guarantee.
- For a hard cap, use the `maxTotalChargeUsd` query parameter of the Apify API run endpoint, or the maximum cost per run in Apify Console. It is not an input field. The screenshot Actor stops cleanly when the limit is reached and keeps the screenshots already saved; the remaining URLs are not processed.
- For ordinary viewport captures, 1024 MB halves the start fee to $0.0005. Keep the default 2048 MB for full-page runs, because long pages can use close to the lower limit.

## Common errors

| Error | Cause | Fix |
|-------|-------|-----|
| Run `FAILED` with an `input.urls` message | Empty list, an empty or non-HTTP URL, or more than 1,000 distinct URLs | Correct the input or split the list into runs of at most 1,000 URLs |
| `timeout` | Nothing from the page arrived within `timeoutSecs` | Retry those URLs once with a higher `timeoutSecs` (max 120); use `load` instead of `networkidle` |
| `ok` with `loadTimedOut: true` | The page arrived but did not finish loading; the image may be incomplete and is charged | Tell the user. Retry that URL only if the user wants another, separately charged image |
| `failed`, error `blank capture` | The image was blank or nearly one colour; not saved | Retry once with `delayMs` of 2000–3000 |
| `failed`, other error | Network or DNS error, or the page could not be captured | Read `error`; correct the URL or retry once later |
| `http-error` | The page answered with HTTP 400 or higher | Read `httpStatus`. Correct 404 URLs; retry 429 or 5xx later with a lower `maxConcurrency` |
| `robots` | The site's robots.txt disallows the page | Report the URL as skipped and leave it out |
| `blocked` | Localhost, private network, link-local or metadata address, or a redirect to one | Ask for a public URL |
| `too-large` | Image exceeded `maxImageMegabytes` (default 10) | Switch to WebP or JPEG, lower `quality`, lower `maxFullPageHeight`, or raise the limit (max 25) |
| Saved image shows a login page or a bot challenge | No login, cookies or proxy; a challenge returned with HTTP 200 is captured and charged | Report it. Do not try to bypass the login or protection |
| `truncated: true` | The page is taller than `maxFullPageHeight` | Raise `maxFullPageHeight` up to 16000 and recapture only if the user wants it |
| Cookie banner or popup covers the page | Banners are not hidden by default, and only common ones are recognised | Set `hideCookieBanners: true` or add the banner's CSS selector to `hideSelectors` |
| Sitemap run returns no URLs | No sitemap, unreadable sitemap, or filters too narrow | Read that run's `OUTPUT` for the reason. Ask for a direct sitemap URL or a URL list |
| Fewer screenshot rows than input URLs | Duplicates were removed, or the cost limit stopped the run | Read `duplicatesRemoved` and `chargeLimitReached` in `OUTPUT`; continue with only the missing URLs after asking the user |
| Image link does not open | The image is stored in the user's Apify key-value store | Open the run's storage in Apify Console, or fetch the record with an `Authorization` header |

## Actor-specific notes

### `flintlike_settee/website-screenshot-api`

- URLs that differ only by scheme or host case, a default port, or the `#fragment` are captured once. Different paths or query strings are separate pages.
- Different input URLs that redirect to the same final page are still separate screenshots unless you deduplicate them beforehand.
- Full-page mode makes the browser window as tall as the capture, so pages that use viewport-height CSS may look different from a normal viewport capture.
- `maxConcurrency` goes up to 5. Lower it if a site responds poorly.
- It opens only the URLs given to it. Use the sitemap Actor to discover pages.

### `flintlike_settee/bulk-url-status-checker`

- It does not run JavaScript. A URL marked `blocked` here (HTTP 403 or 429) is a different meaning from `blocked` in the screenshot Actor.
- Requests to the same host are serialised, so checking many pages of one site takes time. Do not start a duplicate run while waiting; poll the existing one.
