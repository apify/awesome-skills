# Gotchas: apify-paid-ads-to-b2b-leads

Cost guardrails, region constraints, marketplace filtering, dataset-chaining verification, and failure recovery for paid-ad discovery and B2B lead enrichment.

## Cost guardrails (effective 5 January 2027)

All primary `apexfetch/*` Actors in this workflow use tiered `PAY_PER_EVENT` pricing with strict item hard-caps (`maxAds` / `maxDomains`) and `$0` charges on failed or filtered-out records. Always verify live `pricingInfos` before scaling:

```bash
apify actors info "apexfetch/meta-ad-library-winning-ads-scraper" --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```

### Per-event rates on the Free plan (from 5 January 2027)

- **Meta Ad Library (`apexfetch/meta-ad-library-winning-ads-scraper`):** `$0.01` run start + `$0.015`/ad (`$0.006` Gold+). Enabling `enrichLandingPages: true` adds `$0.03`/page (`$0.016` Gold+). Leave `enrichLandingPages: false` when Step 1 already returns clean `landingUrl` values and you plan to enrich domains in Step 2 anyway.
- **Google Ads Transparency (`apexfetch/google-ads-transparency-scraper`):** `$0.018`/ad (`$0.008` Gold+) + `$0.02`/ad (`$0.01` Gold+) when `includeEuReachAndTargeting: true`.
- **LinkedIn Ad Library (`apexfetch/linkedin-ad-library-scraper`):** `$0.02`/ad (`$0.01` Gold+) + `$0.025`/ad (`$0.013` Gold+) when `includeEuReachAndTargeting: true`.
- **B2B Website Enricher (`apexfetch/b2b-website-leads-contact-enricher`):** `$0.01` run start + `$0.03`/domain (`$0.019` Gold+) + `$0.02`/domain (`$0.011` Gold+) only when an MX-verified email is found.

### Confirmation thresholds

- Start every new query with a small smoke pilot (`maxAds: 10`, `enrichLandingPages: false`, `maxDomains: 5` to `10`): typically **`$0.31` to `$0.67`** on the Free plan (`$0.17` to `$0.37` on Gold+).
- A larger `25`-ad + `25`-domain pilot costs **`$1.15` to `$2.40`** on the Free plan (`$0.65` to `$1.35` on Gold+), depending on `enrichLandingPages` and how many domains return MX-verified emails.
- Estimated spend **>$5** (~100 verified-email domains or ~110 landing-page-enriched Meta ads on Free) -> warn the user with an itemized estimate before launching.
- Estimated spend **>$20** -> require explicit user confirmation before launching.

## Common pitfalls and fixes

| Failure mode / symptom | Root cause | Concrete fix |
|------------------------|------------|--------------|
| Ad landing links point to retail marketplaces (`amazon.in`, `amazon.de`, `ebay.*`, `etsy.com`, `walmart.com`, `shopee.*`) | Brands running Meta/Google ads straight to marketplace product listings instead of a standalone storefront. | Filter out marketplace domains before Step 2 if passing an explicit `domains` list. `apexfetch/b2b-website-leads-contact-enricher` (`v1.0.14+`) also skips social networks and major marketplaces automatically when chaining via `inputDatasetId`. |
| Step 2 fails with a dataset read error on `inputDatasetId` | Dataset ID does not exist, belongs to another account without access, or the caller did not grant `READ` access. | Confirm `STEP1_DATASET_ID` matches Step 1's `defaultDatasetId`. `b2b-website-leads-contact-enricher` declares `"resourceType": "dataset"` and `"resourcePermissions": ["READ"]` on `inputDatasetId` and fails cleanly instead of enriching fallback domains. Always cross-check that returned Step 2 domains are a subset of Step 1 domains. |
| `euTotalReach` is `null` on US/non-EU ads | EU Digital Services Act (DSA) only mandates public reach and demographic transparency for ads served in EU member states (`DE`, `FR`, `NL`, `ES`, `IT`, `PL`, etc.). | Set `country: "DE"` (or another EU ISO code) + `includeEuTransparency: true` (Meta) or `region: "DE"` + `includeEuReachAndTargeting: true` (Google/LinkedIn). For US campaigns, rely on `daysRunning`, `isWinningAd30d`, and `creativeVariationsCount` as spend signals. |
| Step 2 returns 0 enriched leads from a Meta dataset | Advertisers only linked to `facebook.com`, `instagram.com`, `wa.me`, or marketplaces, or `minLeadScore` was set too high (`>= 80`). | Set `enrichLandingPages: true` in Step 1 if links are wrapped in redirects, check Step 1 landing domains first, and lower `minLeadScore` to `40` to `50` in Step 2. |
| LinkedIn Ad Library query returns fewer ads than expected | Searching a partial legal entity name under `queryMode: "advertiser"` instead of `queryMode: "keyword"` (or vice versa), or passing an invalid `countries` enum. | Retry with `queryMode: "keyword"` or pass exact company names in `accountOwners` alongside a valid `countries` enum (`"ALL"`, `"US"`, `"DE"`, `"GB"`, `"FR"`, `"NL"`). |
| Step 2 `onlyWithEmails: true` drops valid enterprise domains | Some large SaaS sites use contact forms exclusively with no public email string on crawlable pages. | Set `onlyWithEmails: false` if you still want `ecommercePlatform`, `isRunningPaidAds`, `emailProvider`, `hasSpfRecord`, `hasDmarcRecord`, and `linkedinUrl` for every advertiser domain. |
| Actor run returns empty dataset or HTTP 429 from upstream | Aggressive query or transient upstream throttling. | Keep `maxAds` bounded per run, ensure default managed proxy routing is left enabled (omit custom empty `proxyConfiguration`), and retry once before alerting the user. |

## Security and compliance

- Never place an Apify API token inside a query URL (`?token=...`). Use `apify login` or the `APIFY_TOKEN` environment variable (`Authorization: Bearer`).
- Only query publicly available ad libraries and public company websites. Respect GDPR, CAN-SPAM, and applicable outreach regulations when using extracted B2B contacts.
