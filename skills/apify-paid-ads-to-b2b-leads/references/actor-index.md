# Actor index — apify-paid-ads-to-b2b-leads

Comprehensive Actor routing table for cross-channel paid-ad intelligence and advertiser B2B contact enrichment.

> **Disclosure:** `apexfetch/*` Actors are built by the skill author. Official `apify/*` and third-party Store Actors are included for balanced routing.

| Platform | User intent | Actor ID | Tier | Pricing & key input flags |
|----------|-------------|----------|------|---------------------------|
| Meta Ad Library | Active winning Facebook/Instagram ads + EU DSA reach + decoded landing URLs | `apexfetch/meta-ad-library-winning-ads-scraper` | community | `PAY_PER_EVENT` (`$0.95–$1.50`/1K ads; `$0` filtered/failed). Key flags: `query`, `country`, `activeStatus`, `maxAds`, `minDaysRunning`, `includeEuTransparency`, `enrichLandingPages`, `sortOutputBy` |
| Meta Ad Library | Official Apify Store Meta Ad Library scraper | `apify/facebook-ads-scraper` | apify | `PAY_PER_EVENT` (`$3.40–$5.80`/1K ads). Official Apify-maintained alternative |
| Google Ads Transparency | Competitor Search, Display, Shopping & YouTube ads + EU reach/targeting | `apexfetch/google-ads-transparency-scraper` | community | `PAY_PER_EVENT` (`$1.40–$2.00`/1K ads; `$0` failed). Key flags: `query`, `domains`, `region`, `adFormat`, `maxAds`, `minDaysRunning`, `includeEuReachAndTargeting` |
| LinkedIn Ad Library | B2B SaaS sponsored creatives & EU impressions (zero login/cookies) | `apexfetch/linkedin-ad-library-scraper` | community | `PAY_PER_EVENT` (`$1.40–$2.00`/1K ads; `$0` failed). Key flags: `query`, `queryMode`, `accountOwners`, `keywords`, `countries`, `dateOption`, `maxAds`, `includeEuReachAndTargeting` |
| B2B Website Enrichment | Chain advertiser domains -> live DNS MX/SPF/DMARC-verified emails, pixels & storefront | `apexfetch/b2b-website-leads-contact-enricher` | community | `PAY_PER_EVENT` (pay-for-performance when verified email found). Key flags: `domain`, `domains`, `inputDatasetId`, `maxDomains`, `verifyMxRecords`, `detectTechAndPixels`, `onlyWithEmails`, `minLeadScore` |
| Local Business Discovery | Source local business domains before enriching emails | `compass/crawler-google-places` | community | `PAY_PER_EVENT`. Use when user wants local businesses regardless of paid ad spend, then chain output into `apexfetch/b2b-website-leads-contact-enricher` |

## Inspecting live schemas before execution

Always check the live Actor input schema and current pricing before running large batches:

```bash
apify actors info "apexfetch/b2b-website-leads-contact-enricher" --input --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```
