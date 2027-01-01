# Actor index — apify-bulk-website-screenshots

Comprehensive Actor routing table. The agent reads this after `SKILL.md` to
pick the right Actor for a specific user intent.

Disclosure: all three Actors below are paid and were built by the author of this skill (`flintlike_settee` on the Apify Store). Prices checked on 2027-01-01; verify `pricingInfos` before each run.

| Platform | User intent | Actor ID | Tier | Notes |
|----------|-------------|----------|------|-------|
| Public web pages | Capture screenshots of a list of URLs | `flintlike_settee/website-screenshot-api` | community | Pay per event: $0.0025 per saved screenshot (`screenshot-captured`) + $0.0005 per GB at start; default 2048 MB = $0.001 |
| XML sitemaps | Find the pages of a website | `flintlike_settee/sitemap-url-extractor` | community | Pay per event: $0.0004 per extracted URL (`url-extracted`) + $0.002 per GB at start, minimum 1 GB; default 256 MB = $0.002 |
| Public web URLs | Check status codes and redirects before capturing | `flintlike_settee/bulk-url-status-checker` | community | Pay per event: $0.0008 per completed check (`url-checked`) + $0.002 per GB at start, minimum 1 GB; default 256 MB = $0.002 |

## `flintlike_settee/website-screenshot-api`

Input: the field is `urls` (required), not `startUrls`. Up to 1,000 distinct URLs.

| Field | Default | Use |
|-------|---------|-----|
| `format`, `quality` | `png`, 80 | `png`, `jpeg` or `webp`; quality 1–100 applies to JPEG and WebP only |
| `viewportWidth`, `viewportHeight` | 1280, 800 | Width 200–3840, height 200–4000 |
| `fullPage`, `maxFullPageHeight` | `false`, 10000 | Whole scrollable page, cut at 1000–16000 px |
| `waitUntil`, `delayMs`, `timeoutSecs` | `load`, 0, 30 | `load`, `domcontentloaded` or `networkidle`; delay up to 10000 ms; timeout up to 120 s per page |
| `hideCookieBanners`, `hideSelectors` | `false`, none | Hide common consent banners and/or elements matching CSS selectors |
| `failOnHttpError`, `respectRobotsTxt` | `true`, `true` | Keep both on unless the user decides otherwise |
| `maxImageMegabytes`, `maxConcurrency` | 10, 2 | Image limit 1–25 MB; 1–5 pages in parallel |

Output per distinct URL: `url`, `finalUrl`, `status`, `httpStatus`, `imageUrl`, `imageKey`, `format`, `width`, `height`, `bytes`, `fullPage`, `truncated`, `capturedAt`, `durationMs`, `loadTimedOut`, `warning`, `error`.
`status` is `ok`, `failed`, `timeout`, `http-error`, `robots`, `blocked` or `too-large`.
The Actor does not crawl, log in, use cookies or proxies, emulate devices, or capture individual elements.

## `flintlike_settee/sitemap-url-extractor`

Input: `startUrls` (required), a website or a direct sitemap URL. For a website it reads the `Sitemap:` lines of robots.txt and falls back to `/sitemap.xml`. Optional: `maxUrlsPerSite` (default 10000), `maxSitemapDepth` (default 5), `includePatterns`, `excludePatterns`, `lastmodAfter`, `respectRobotsTxt`, `concurrency`, `requestTimeoutSecs`.

Output: `url`, `lastmod`, `changefreq`, `priority`, `sitemapUrl`, `site`, `depth`. Pass the `url` values to the next Actor. The `OUTPUT` record lists skipped sitemaps and the reason.

## `flintlike_settee/bulk-url-status-checker`

Input: `urls` (required). Optional: `method` (`head-then-get` by default, or `get`), `followRedirects` (default `true`), `maxRedirects`, `timeoutSecs`, `retries`, `concurrency`, `perHostDelayMs`, `respectRobotsTxt`.

Output: `url`, `finalUrl`, `statusCode`, `statusClass`, `ok`, `redirectCount`, `redirectChain`, `responseTimeMs`, `contentType`, `error`, `checkedAt`, `charged`. Note that this Actor uses `statusCode` and `statusClass`, while the screenshot Actor uses `httpStatus` and `status`. Its `ok` field is a boolean.

## How to extend

1. Search for candidates:

```bash
apify actors search "website screenshot" --json --limit 20 --user-agent apify-awesome-skills/apify-bulk-website-screenshots 2>/dev/null
```

2. Fetch the input schema of the selected Actor:

```bash
apify actors info "flintlike_settee/website-screenshot-api" --input --json --user-agent apify-awesome-skills/apify-bulk-website-screenshots 2>/dev/null
```

3. Add a row above with the user intent that should trigger it.
