---
name: apify-sitemap-url-inventory
description: "Extract URLs from website sitemaps for SEO audits, migrations, crawl seeding or RAG indexing. Use for requests such as \"extract sitemap URLs from these domains\", \"export sitemap URLs to CSV\", \"which URLs does this sitemap list\" or \"which sitemap URLs changed since last week\". Supports robots.txt discovery, sitemap indexes, .gz and plain-text sitemaps. Returns unique URLs per site with lastmod when available. Check SUMMARY for incomplete results. Routes to mainspring/sitemap-url-extractor, built by this skill's author (see Disclosure)."
author: Samvel25
author_url: https://github.com/Samvel25
metadata:
  category: data-extraction
  keywords: "sitemap, sitemap.xml, sitemap index, url list, seo audit, site migration, crawl seed, lastmod, robots.txt, rag indexing"
---

# Sitemap URL Inventory

Turn one website or a list of websites into the URLs their sitemaps publish: one row per unique URL per site, with `lastmod` when the site gives one and the sitemap file it came from. Use the list to seed an SEO audit, plan a migration, seed a crawl or pick pages for RAG indexing.

**Disclosure:** I built the routed Actor, `mainspring/sitemap-url-extractor`. It is a paid Actor (pay per event, prices below). No affiliate or referral parameters are used on any link in this skill.

## Example prompts

Prompts this skill handles:

- "Extract the sitemap URLs from astro.build and fastapi.tiangolo.com and export them to CSV."
- "For these 20 domains, list the URLs in their sitemaps with lastmod, and tell me which sites have no sitemap."
- "Check our docs site's sitemap every week and show me only the URLs that are new, changed or removed."

Out of scope (the boundary):

- "Crawl every page of this site and extract its text for my RAG pipeline." This skill returns URLs, not page content. Use `apify/website-content-crawler` for page text; this skill's output can seed it.
- "Find every page that exists on this site." A sitemap lists what the site chooses to publish, which can be incomplete or stale. This skill does not follow links across a site and does not promise a complete inventory.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)
- Pass the token as a header or environment variable, never inside a URL.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| URLs listed in a site's sitemaps, with lastmod and source sitemap | `mainspring/sitemap-url-extractor` | community | URL lists for audits, migrations, crawl seeds; scheduled change checks |
| The text or markdown of the pages themselves | `apify/website-content-crawler` | apify | RAG ingestion of page content |

`Tier` = `apify` (Apify-maintained) or `community` (third-party). The community Actor is built by this skill's author; see Disclosure.

## Workflow

1. Collect the sites. Each entry in `startUrls` can be a homepage, any page of the site, or a sitemap URL (`.xml`, `.xml.gz`, `.txt`, or a URL containing `sitemap`). Each site is processed on its own.
2. For a large site, or when the user only wants a sample, set `maxUrlsPerSite`. It is the main cost cap. Fetch the live input schema before using any field not shown here.
3. Estimate the cost (see Cost) and confirm with the user above the thresholds in `references/gotchas.md`.
4. Run the Actor, then read the dataset rows.
5. Read the run's `SUMMARY` record before calling the list complete. Report per site: `outcome`, `foundVia`, `urls`, and whether `truncated` is true (with `truncatedBy`). Tell the user which sites returned nothing and why.
6. Deliver: total URLs, URLs per site, sites with problems, and the dataset link or a CSV/JSON export.

## Run it with the Apify CLI

One site, defaults:

```bash
apify actors call "mainspring/sitemap-url-extractor" -i '{"startUrls":[{"url":"https://astro.build"}]}' \
  --json \
  --user-agent apify-awesome-skills/apify-sitemap-url-inventory \
  2>/dev/null
```

Several sites, capped at 5,000 URLs per site:

```bash
apify actors call "mainspring/sitemap-url-extractor" -i '{"startUrls":[{"url":"https://astro.build"},{"url":"https://fastapi.tiangolo.com"}],"maxUrlsPerSite":5000}' \
  --json \
  --user-agent apify-awesome-skills/apify-sitemap-url-inventory \
  2>/dev/null
```

Fetch the live input schema before building an input that is not shown here:

```bash
apify actors info "mainspring/sitemap-url-extractor" --input --json \
  --user-agent apify-awesome-skills/apify-sitemap-url-inventory \
  2>/dev/null
```

Confirm live prices before a large batch:

```bash
apify actors info "mainspring/sitemap-url-extractor" --json \
  --user-agent apify-awesome-skills/apify-sitemap-url-inventory \
  2>/dev/null
```

Read the rows back from a finished run:

```bash
apify datasets get-items <DATASET_ID> --format json \
  --user-agent apify-awesome-skills/apify-sitemap-url-inventory \
  2>/dev/null
```

Read the per-site report (`SUMMARY` in the run's default key-value store) through the Apify API, with the token in a header:

```bash
curl -s -H "Authorization: Bearer $APIFY_TOKEN" \
  "https://api.apify.com/v2/actor-runs/<RUN_ID>/key-value-store/records/SUMMARY"
```

## Run it from an AI agent (MCP)

Add the hosted server with the Actor preloaded: `https://mcp.apify.com?tools=mainspring/sitemap-url-extractor`. The Actor needs only `startUrls`. MCP setup docs: <https://docs.apify.com/platform/integrations/mcp>

## Inputs

- `startUrls` (array, required): sites or sitemap URLs, as `{"url": "..."}` objects.
- `maxUrlsPerSite` (integer, default 0 = no limit): stops a site after this many unique URLs. The main cost cap.
- `maxSecondsPerSite` (integer, default 600, 0 = no limit): no new sitemap file of a site is started after this time; the site is marked truncated.
- `onlyChanges` (boolean, default false): output only URLs that are new, changed or removed since the last run with the same sites. See the workflow below.
- `resetState` (boolean, default false): forget the saved state of `onlyChanges` and start a new baseline.
- `checkPageStatus` (boolean, default false): request every URL and add its HTTP `status`. One or two requests per page, so much slower.
- `maxConcurrentSites` (1 to 20, default 5), `sitemapsInParallelPerSite` (1 to 5, default 3), `delayBetweenRequestsMs` (default 250), `requestTimeoutSecs` (default 30).

## What you get

Dataset, one row per unique URL per site:

```json
{
  "url": "https://astro.build/agencies/",
  "lastmod": null,
  "sitemap": "https://astro.build/sitemap-0.xml",
  "site": "https://astro.build"
}
```

- `url`, `lastmod` (as the site declares it; often `null`), `sitemap` (the file the URL came from), `site`
- `status` only when `checkPageStatus` is on
- `change` (`new`, `changed`, `removed`) and `previousLastmod` only when `onlyChanges` is on

`SUMMARY` record in the run's default key-value store: `sites`, `finished`, `ok`, and `perSite[]` with one entry per input:

- `input`, `outcome` (`ok`, `no-sitemap`, `error`, `invalid-input`, `not-started`), `foundVia` (for example `robots.txt`)
- `sitemapsRead`, `sitemapsFailed`, `sitemapsLeft`, `urls`
- `truncated`, `truncatedBy` (`maxUrlsPerSite`, `maxSecondsPerSite`, `maxTotalChargeUsd`, `maxSitemapsPerSite`), `ms`, `error`

## Workflow: only new or changed URLs (scheduled)

1. Save the call as an Apify task with `onlyChanges: true` and put it on a schedule.
2. The first run saves every URL as the baseline and outputs them all as `new`.
3. Later runs output only URLs that are `new`, `changed` (a different `lastmod`) or `removed`. A run with no changes writes no rows.
4. `removed` is reported only when every sitemap file of the site was read. Some sites re-stamp `lastmod` on every build, so on those sites `changed` means the date changed, not necessarily the page.
5. To start over, run once with `resetState: true`.

## Cost

Pay per event, same price on every Apify plan at the time of writing:

- $0.02 per 1,000 URLs written to the dataset (`url` event, $0.00002 each).
- With `onlyChanges` on, later runs pay $0.50 per 1,000 new, changed or removed URLs (`url-change` event) and nothing for unchanged URLs. The baseline run is charged as URLs.
- Apify's run start event, $0.00005.

Worked shapes at list price: astro.build returned 367 URLs (about $0.0074). A 100,000-URL pull is about $2. Sites that fail and broken sitemap files add no rows. Duplicate URLs within a site are written once. Confirm live prices with `apify actors info` before a large batch, and cap spend with `maxUrlsPerSite` or a maximum total charge on the run.

## Honest limits

- A sitemap lists what the site publishes. It can be missing, partial or stale; this is not a complete inventory of a site.
- Results can be incomplete: a sitemap file can fail to load, and the limits above can truncate a site. Always check `SUMMARY` (`sitemapsFailed`, `sitemapsLeft`, `truncated`) before calling a list complete.
- `lastmod` is optional and site-reported; it can be missing or wrong.
- Deduplication is per site, not across sites.
- No proxy, browser or login. Sites whose bot protection refuses plain HTTP requests end as `error`.
- Up to 2,000 sitemap files per site.

## Troubleshooting

- A site returned no rows: read its `SUMMARY` entry. `no-sitemap` means no sitemap was found; `error` means every sitemap file failed to load (the run log names each failed file). Try passing the sitemap URL directly if the user knows it.
- `foundVia: homepage-links`: the site had no sitemap, and the rows are the links found on one page, not a site inventory. Say so to the user.
- Fewer URLs than expected with `truncated: true`: raise `maxUrlsPerSite` or `maxSecondsPerSite` (or set 0) and rerun that site alone.
- `outcome: not-started`: the run's spending limit was reached before that site started. Raise the limit or split the list.
- Many `changed` rows on every scheduled run: the site re-stamps `lastmod`. Report it as a site behavior, not as page edits.

See [references/gotchas.md](references/gotchas.md) for cost guardrails and [references/actor-index.md](references/actor-index.md) for the routing table.
