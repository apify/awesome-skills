# Actor index: apify-paid-ads-to-b2b-leads

Actor routing table for cross-channel paid-ad intelligence and advertiser B2B contact enrichment.

> **Disclosure:** `apexfetch/*` Actors are built by the skill author. Official `apify/*` and third-party Store Actors are included for balanced routing. All `apexfetch/*` rates below reflect the scheduled `PAY_PER_EVENT` pricing effective **5 January 2027** (lower rates apply prior to 5 January 2027).

| Platform | User intent | Actor ID | Tier | Pricing (effective 5 Jan 2027) & key input flags |
|----------|-------------|----------|------|--------------------------------------------------|
| Meta Ad Library | Active winning Facebook/Instagram ads + EU DSA reach + decoded landing URLs | `apexfetch/meta-ad-library-winning-ads-scraper` | community | `PAY_PER_EVENT`: `ad-extracted` `$0.015`/ad Free (`$0.010` Bronze, `$0.008` Silver, `$0.006` Gold+); optional `landing-page-enriched` `$0.030`/page Free (`$0.025`/`$0.020`/`$0.016` Bronze/Silver/Gold+) when `enrichLandingPages: true`; `apify-actor-start` `$0.010` Free (`$0.003` Gold+); `$0` on filtered/failed ads. Key flags: `query`, `country`, `activeStatus`, `maxAds`, `minDaysRunning`, `includeEuTransparency`, `enrichLandingPages`, `sortOutputBy` |
| Meta Ad Library | Official Apify Store Meta Ad Library scraper | `apify/facebook-ads-scraper` | apify | `PAY_PER_EVENT` (`$3.40` to `$5.80`/1K ads). Official Apify-maintained alternative |
| Google Ads Transparency | Competitor Search, Display, Shopping & YouTube ads + EU reach/targeting | `apexfetch/google-ads-transparency-scraper` | community | `PAY_PER_EVENT`: `ad-extracted` `$0.018`/ad Free (`$0.012` Bronze, `$0.010` Silver, `$0.008` Gold+); optional `ad-detail-reach` `$0.020`/ad Free (`$0.015`/`$0.012`/`$0.010` Bronze/Silver/Gold+) when `includeEuReachAndTargeting: true`; `$0` on failed ads. Key flags: `query`, `domains`, `region`, `adFormat`, `maxAds`, `minDaysRunning`, `includeEuReachAndTargeting` |
| LinkedIn Ad Library | B2B SaaS sponsored creatives & EU impressions (no login/cookies) | `apexfetch/linkedin-ad-library-scraper` | community | `PAY_PER_EVENT`: `ad-extracted` `$0.020`/ad Free (`$0.015` Bronze, `$0.012` Silver, `$0.010` Gold+); optional `ad-detail-targeting` `$0.025`/ad Free (`$0.020`/`$0.016`/`$0.013` Bronze/Silver/Gold+) when `includeEuReachAndTargeting: true`; `$0` on failed ads. Key flags: `query`, `queryMode`, `accountOwners`, `keywords`, `countries`, `dateOption`, `maxAds`, `includeEuReachAndTargeting` |
| B2B Website Enrichment | Chain advertiser domains -> live DNS MX/SPF/DMARC-verified emails, pixels & storefront | `apexfetch/b2b-website-leads-contact-enricher` | community | `PAY_PER_EVENT`: `domain-enriched` `$0.030`/domain Free (`$0.025` Bronze, `$0.022` Silver, `$0.019` Gold+); `verified-email-found` `$0.020`/domain Free (`$0.015`/`$0.013`/`$0.011` Bronze/Silver/Gold+) charged only when an MX-verified email is found; `apify-actor-start` `$0.010` Free (`$0.003` Gold+); `$0` on unreachable/filtered domains. Key flags: `domain`, `domains`, `inputDatasetId` (`resourceType: dataset`, `READ`), `maxDomains`, `verifyMxRecords`, `detectTechAndPixels`, `onlyWithEmails`, `minLeadScore` |
| Local Business Discovery | Source local business domains before enriching emails | `compass/crawler-google-places` | community | `PAY_PER_EVENT`. Use when user wants local businesses regardless of paid ad spend, then chain output into `apexfetch/b2b-website-leads-contact-enricher` |

## Inspecting live schemas and pricing before execution

Always check the live Actor input schema and active `pricingInfos` before running larger batches:

```bash
apify actors info "apexfetch/b2b-website-leads-contact-enricher" --input --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```
