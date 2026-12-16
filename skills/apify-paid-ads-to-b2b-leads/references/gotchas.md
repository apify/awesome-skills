# Gotchas — apify-paid-ads-to-b2b-leads

Cost guardrails, region constraints, chaining edge cases, and failure recovery for paid-ad discovery and B2B lead enrichment.

## Cost guardrails

All primary Actors in this workflow use `PAY_PER_EVENT` pricing with strict item hard-caps (`maxAds` / `maxDomains`) and `$0` charges on failed or filtered-out records. Always verify current event prices before scaling:

```bash
apify actors info "apexfetch/meta-ad-library-winning-ads-scraper" --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```

### Confirmation thresholds

- Start every new query with a small pilot (`maxAds: 25`, `maxDomains: 25` — typically `$0.04–$0.10` total).
- Estimated spend **>$5** (~3,000+ ads or 1,500+ enriched domains) -> warn the user with an itemized estimate.
- Estimated spend **>$20** -> require explicit user confirmation before launching.

## Common pitfalls & fixes

| Failure mode / symptom | Root cause | Concrete fix |
|------------------------|------------|--------------|
| `euTotalReach` is `null` on US/non-EU ads | EU Digital Services Act (DSA) only mandates public reach & demographic transparency for ads served in EU member states (`DE`, `FR`, `NL`, `ES`, `IT`, `PL`, etc.). | Set `country: "DE"` (or another EU ISO code) + `includeEuTransparency: true` (Meta) or `region: "DE"` + `includeEuReachAndTargeting: true` (Google/LinkedIn). For US campaigns, rely on `daysRunning`, `isWinningAd30d`, and `creativeVariationsCount` as spend signals. |
| Step 2 returns 0 enriched leads from a Meta dataset | Advertisers only linked to `facebook.com`, `instagram.com`, or `wa.me` Messenger destinations instead of external landing websites, OR `minLeadScore` was set too high (`>= 80`). | Set `enrichLandingPages: true` in Step 1 so redirect wrappers are decoded to real domains, and lower `minLeadScore` to `40`–`50` in Step 2. |
| LinkedIn Ad Library query returns fewer ads than expected | Searching a partial legal entity name under `queryMode: "advertiser"` instead of `queryMode: "keyword"` (or vice versa), or passing an invalid `countries` enum. | Retry with `queryMode: "keyword"` or pass exact company names in `accountOwners` alongside a valid `countries` enum (`"ALL"`, `"US"`, `"DE"`, `"GB"`, `"FR"`, `"NL"`). |
| Step 2 `onlyWithEmails: true` drops valid enterprise domains | Some large SaaS sites use contact forms exclusively with no public email string on crawlable pages. | Set `onlyWithEmails: false` if you still want `ecommercePlatform`, `isRunningPaidAds`, `emailProvider`, `hasSpfRecord`, `hasDmarcRecord`, and `linkedinUrl` for every advertiser domain. |
| Actor run returns empty dataset or HTTP 429 from upstream | Aggressive query or transient upstream throttling. | Keep `maxAds` bounded per run, ensure default managed proxy routing is left enabled (omit custom empty `proxyConfiguration`), and retry once before alerting the user. |

## Security & compliance

- Never place an Apify API token inside a query URL (`?token=...`). Use `apify login` or the `APIFY_TOKEN` environment variable (`Authorization: Bearer`).
- Only query publicly available ad libraries and public company websites. Respect GDPR, CAN-SPAM, and applicable outreach regulations when using extracted B2B contacts.
