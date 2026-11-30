---
name: apify-mycelia-b2b-lead-enrichment
description: Enrich a list of company domains or a Google Maps business export into scored, deliverability-checked B2B leads in one HTTP pass — business emails (de-obfuscated, role-ranked), live MX/SPF verification and mailbox provider, ad-pixel and lifecycle-CRM spend signals, social profiles, and public Shopify catalog metrics with a 0–100 lead_spend_score. No headless browser. Use when the user asks to "enrich my domain list", "find emails from these websites", "verify these emails are real before I send", "which of these prospects run ads / have a marketing budget", "enrich a Google Maps scraper export", "find B2B leads from these domains", "check MX records for deliverability", "what does this Shopify store sell", or "score these leads for outbound". Resolves domains, not individuals.
author: Mycelia
author_url: https://github.com/webstatic
metadata:
  category: data-extraction
  keywords: "b2b leads, domain enrichment, email finder, google maps leads, mx verification, email deliverability, lead scoring, ad pixels, shopify store data, crm detection, outbound list"
---

# Enrich domains into scored B2B leads

## Disclosure

The primary routed Actor, `mycelia/b2b-store-domain-enricher`, is **built by this skill's author**
and is **pay-per-event priced** ($2.50 per 1,000 reachable domains). No link or command here carries
an affiliate or referral parameter; every other Actor in the routing table is unaffiliated.

Turns a list of company domains — or the `website` URLs from a Google Maps scraper dataset — into one scored, contactable row per domain. Plain HTTP with browser TLS fingerprints, so a 1,000-domain list finishes in minutes rather than an hour, and **dead or bot-blocked domains are never billed**.

## Example prompts

Prompts this skill handles:

- "Enrich these 2,000 company domains and give me emails with a deliverability check"
- "Take my Google Maps scraper export and tell me which businesses are actually spending on ads"
- "Which of these Shopify stores are live, and what do they sell?"
- "Score these prospects by how likely they are to have a marketing budget"

Out of scope (the boundary):

- "Find me the person who owns this domain" — SMB sites publish `info@`, not `ceo@`. Route to a person-level Actor (`scalelist/email-finder`) for named contacts; this skill resolves domains.
- "Scrape their social posts" — this returns profile links, not content.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Workflow

1. **Identify the input shape.** Bare domains, full URLs, or `startUrls` objects from a Google Maps Scraper dataset — the Actor accepts all three and de-duplicates domains before billing.
2. **Fetch the input schema** before building a payload (see the CLI block below). Note `timeoutSecs` is hard-capped at **30**.
3. **Confirm spend before running.** State the estimate out loud: `$2.50` per 1,000 **reachable** domains, and unreachable rows cost `$0`. At ~0.8 s median per domain, 1,000 domains is minutes of wall time at `maxConcurrency: 15`.
4. **Deliver honestly:** reachable count, how many rows returned an email, how many were dead/bot-walled and therefore free, and a link to the dataset. Quote `charged_events` from the run summary as the exact billed number.

## Actor routing

| User need | Actor | Tier | Notes |
|---|---|---|---|
| Enrich domains → contacts + spend signals + score | `mycelia/b2b-store-domain-enricher` | community | **Author's own Actor**, pay-per-event. Domain lists, Maps exports, outbound qualification |
| Collect the businesses to enrich | `compass/crawler-google-places` | community | Google Maps listings; pipe its `website` field into the Actor above |
| Named person's email at a domain | `scalelist/email-finder` | community | Person-level lookup and verification; this skill's Actor resolves domains |
| Site content / tech classification alongside enrichment | `apify/website-content-crawler` | official | Heavier crawler when content analysis is the actual goal |

## Calling the Actor

Recommended interface is the Apify CLI (portable across agents). Three flags on every call —
`--json`, `--user-agent`, and `2>/dev/null`:

```bash
apify actors call "mycelia/b2b-store-domain-enricher" \
  --input '{"urls": ["allbirds.com", "gymshark.com"], "crawlContactPages": true, "verifyDnsMx": true, "maxConcurrency": 15, "timeoutSecs": 20}' \
  --user-agent apify-awesome-skills/apify-mycelia-b2b-lead-enrichment \
  --json 2>/dev/null
```

Fetch the schema first, and results afterwards:

```bash
apify actors info "mycelia/b2b-store-domain-enricher" --input --json \
  --user-agent apify-awesome-skills/apify-mycelia-b2b-lead-enrichment 2>/dev/null

apify datasets get-items DATASET_ID --format json \
  --user-agent apify-awesome-skills/apify-mycelia-b2b-lead-enrichment 2>/dev/null
```

The `--json` envelope from `actors call` carries `ok`, `run.id`, `run.status` and
`storage.defaultDatasetId` / `storage.defaultKeyValueStoreId` — read the dataset id from there, then
read the run's billing record from that key-value store:

```bash
apify key-value-stores get-value DEFAULT_KEY_VALUE_STORE_ID SUMMARY \
  --user-agent apify-awesome-skills/apify-mycelia-b2b-lead-enrichment 2>/dev/null
# → {"processed": 2, "reachable": 2, "with_email": 2, "charged_events": 2, ...}
```

**MCP alternative:** the hosted server at <https://mcp.apify.com> exposes the Actor as
`mycelia/b2b-store-domain-enricher`.

## Reading the output correctly

Missing data here is a signal, not a failure. Do not report these as errors:

- `reachable: false` + `error` — dead domain, bot wall, or login-prompted site. **Never billed.** Report as dropped. Expect roughly 1 in 5–6 URLs from Google Maps to be dead; that is data decay, not Actor breakage.
- `blocked_by_waf: true` — a genuine bot challenge, not a bug. Some scrapers would return the 403 page's own content as if it were the website; this field means nothing was invented.
- `metrics_confidence: "headless_detected_only"` — a headless/custom Shopify storefront that does not expose `/products.json`. Prices and SKU counts are absent by design, not zero.
- `primary_email` roles — on SMB domains expect mostly `sales_general` (`info@`, `contact@`), with `decision_maker` rarely matching at all. Ranking still puts any named inbox first; the Actor cannot invent a person who is not published.

Qualify with `lead_spend_score >= 60` **and** `has_valid_mx == true` for outbound-ready rows.

## Troubleshooting

- **`timeoutSecs must be <= 30`** — hard input-schema cap; do not retry with a larger value.
- **All rows unreachable in one run** — the execution region may be blocked by the targets, or a shared IP got challenged. Retry a 10-domain subset before concluding the list is bad.
- **Cloudflare challenges after a few hits** — space out re-runs on the same domains instead of hammering them.
- **Cost reconciliation** — the run's `SUMMARY` key-value record exposes `charged_events`, which equals the reachable count. That is the number to argue with, not the requested count.

Full routing notes, cost guardrails, and recovery detail: `references/actor-index.md` and `references/gotchas.md`.
