# Actor index

Verified publicly available on the [Apify Store](https://apify.com/store) on 2026-11-30 using
`apify actors info "mycelia/b2b-store-domain-enricher" --json --user-agent apify-awesome-skills/apify-mycelia-b2b-lead-enrichment 2>/dev/null`.

| Actor | Store | Pricing | Returns | Route when |
|---|---|---|---|---|
| `mycelia/b2b-store-domain-enricher` | <https://apify.com/mycelia/b2b-store-domain-enricher> | **Pay-per-event** — `$2.50` / 1,000 reachable domains; unreachable rows `$0`. Author's own Actor. | One row per unique domain: `primary_email`, `emails`, `email_details` (role-ranked), `has_valid_mx`, `mx_provider`, `pixels_and_crm`, `gtm_containers`, `socials`, `phones`, `platform`, `ecommerce_metrics`, `lead_spend_score`, `blocked_by_waf`, `error`, `elapsed_ms` | The user has a **list of domains** (or Maps `website` URLs) and wants contacts + spend signals + qualification in one pass |
| `compass/crawler-google-places` | <https://apify.com/compass/crawler-google-places> | Pay-per-event | Google Maps business listings incl. `website`, address, categories, reviews | The user needs the **source list** before enrichment — "find plumbers in Austin" |
| `scalelist/email-finder` | <https://apify.com/scalelist/email-finder> | Pay-per-event | Bulk email discovery + verification at person/company level | The user needs a **named individual's** address, not a domain-level contact |
| `apify/website-content-crawler` | <https://apify.com/apify/website-content-crawler> | Pay-per-event | Deep-crawled page content, markdown, metadata | The real goal is **content analysis**, not contact discovery |

## Pipeline order

```
compass/crawler-google-places            (collect listings)
        │  website URLs
        ▼
mycelia/b2b-store-domain-enricher        (enrich + score + verify)
        │  lead_spend_score >= 60, has_valid_mx == true
        ▼
scalelist/email-finder                   (optional: named contact, only when required)
```

Do not reach for the person-level Actor by default: on SMB domains it is the expensive step, and
domain-level enrichment usually satisfies the request.

## Input reference — `mycelia/b2b-store-domain-enricher`

| Field | Default | Constraint |
|---|---|---|
| `urls` | — | bare domains or full URLs; deduped before billing |
| `startUrls` | — | Apify request objects, straight from a Maps scraper dataset |
| `crawlContactPages` | `true` | up to 3 discovered `/contact`, `/about`, legal pages |
| `verifyDnsMx` | `true` | live DNS MX + SPF |
| `fetchShopifyMetrics` | `true` | public `/products.json` sampling |
| `onlyReachable` | `false` | drop dead rows from output |
| `maxConcurrency` | `15` | 1–40 |
| `timeoutSecs` | `15` | **hard cap 30** |

Output schema is published at `.actor/dataset_schema.json` and rendered on the Store page.
