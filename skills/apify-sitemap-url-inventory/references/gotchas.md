# Gotchas — apify-sitemap-url-inventory

Cost guardrails, error recovery, and common pitfalls. The agent reads this
on demand when building inputs or when a run fails.

## Cost guardrails

`mainspring/sitemap-url-extractor` is `PAY_PER_EVENT`. Check live prices with
`apify actors info "mainspring/sitemap-url-extractor" --json --user-agent apify-awesome-skills/apify-sitemap-url-inventory 2>/dev/null`
(look at `pricingInfos`).

| Event | Price at the time of writing | When |
|-------|------------------------------|------|
| `url` | $0.00002 ($0.02 per 1,000) | Each unique URL written to the dataset; the baseline run of `onlyChanges` |
| `url-change` | $0.0005 ($0.50 per 1,000) | Each new, changed or removed URL in later `onlyChanges` runs |
| `apify-actor-start` | $0.00005 | Once per run |

Large sites can publish hundreds of thousands of URLs. Before a run on an unknown
site, set `maxUrlsPerSite` (for example 5,000) or a maximum total charge on the run,
then rerun without the cap if the user wants everything.

### Confirmation thresholds (suggested)

- Estimated cost **>$5** → warn the user.
- Estimated cost **>$20** → require explicit user confirmation before running.
- Always present cost as a **rough estimate** ("around $X"), not a guarantee.

## Common errors

| Error | Cause | Fix |
|-------|-------|-----|
| `outcome: no-sitemap` | No sitemap in robots.txt or at the usual paths | Ask the user for the sitemap URL and pass it directly in `startUrls` |
| `outcome: error` | Every sitemap file failed to load, often bot protection refusing plain HTTP | Report it; this Actor uses no proxy or browser |
| `truncated: true` | A limit stopped the site (`truncatedBy` says which) | Raise or zero that limit and rerun the site alone |
| `outcome: not-started` | The run's spending limit was reached before the site started | Raise the limit or split the list |

## Actor-specific notes

### `mainspring/sitemap-url-extractor`

- `startUrls` takes objects: `[{"url": "https://astro.build"}]`, not plain strings.
- `lastmod` is often `null`; never infer page dates from missing values.
- Deduplication is per site. The same URL from two inputs of different sites appears twice.
- `onlyChanges` state is tied to the set of input sites; changing the list starts a new baseline.
- `checkPageStatus` sends one or two requests per page; use it only when the user asks for status codes.
