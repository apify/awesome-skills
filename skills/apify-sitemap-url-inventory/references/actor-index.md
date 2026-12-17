# Actor index — apify-sitemap-url-inventory

The agent reads this after `SKILL.md` to pick the Actor for a specific user intent.

| Platform | User intent | Actor ID | Tier | Notes |
|----------|-------------|----------|------|-------|
| Any website | URLs listed in the site's sitemaps (robots.txt discovery, sitemap indexes, .gz and plain-text sitemaps), with lastmod and source sitemap | `mainspring/sitemap-url-extractor` | community | Pay per event: $0.02 per 1,000 URLs; `maxUrlsPerSite` caps cost. Built by this skill's author. |
| Any website | Only URLs that are new, changed or removed since the last run | `mainspring/sitemap-url-extractor` | community | `onlyChanges: true` on a schedule; $0.50 per 1,000 changed URLs after the baseline run. |
| Any website | The text or markdown of the pages (RAG ingestion) | `apify/website-content-crawler` | apify | Out of scope for this skill; the URL list from this skill can seed it. |

## How to extend

1. Search for candidates: `apify actors search "KEYWORDS" --json --limit 20 --user-agent apify-awesome-skills/apify-sitemap-url-inventory 2>/dev/null`
2. Fetch input schema: `apify actors info "ACTOR_ID" --input --json --user-agent apify-awesome-skills/apify-sitemap-url-inventory 2>/dev/null`
3. Add a row above with the user intent that should trigger it.
