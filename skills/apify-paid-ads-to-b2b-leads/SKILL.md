---
name: apify-paid-ads-to-b2b-leads
description: >-
  Find companies actively spending on paid ads across Meta Ad Library, Google Ads
  Transparency Center, and LinkedIn Ad Library, then chain their landing domains into
  live DNS MX/SPF/DMARC-verified B2B email, storefront, and ad-pixel enrichment. Use
  when users ask to prospect active advertisers, extract winning EU DSA ad reach,
  benchmark competitor cross-channel paid campaigns, or turn advertiser domains into
  verified outbound leads.
author: Bryan Phan (ApexFetch Studio)
author_url: https://apify.com/apexfetch
metadata:
  category: lead-generation
  keywords: "meta-ad-library, google-ads-transparency, linkedin-ad-library, b2b-leads, email-enrichment, eu-dsa-reach, winning-ads, outbound-prospecting, ad-pixels"
---

# Paid Ads Intelligence to MX-Verified B2B Leads

Discover companies actively spending budget on **Meta Ad Library**, **Google Ads Transparency Center**, and **LinkedIn Ad Library**, identify longest-running creatives (including EU DSA reach), and chain brand-owned landing domains into **B2B contact, DNS MX/SPF/DMARC, and ad-pixel enrichment**.

> **Disclosure:** Routed `apexfetch/*` Actors are built and maintained by the author. Official Apify-maintained Actors (`apify/facebook-ads-scraper` and `vdrmota/contact-info-scraper`) are provided alongside them below and in [`references/actor-index.md`](references/actor-index.md) so users can choose based on budget and required fields. No affiliate parameters are used in this skill.

## Example prompts

Prompts this skill handles:

- "Find skincare brands running active Meta ads in Germany for 14+ days with EU reach, then enrich their landing domains with MX-verified outreach emails and ad pixels."
- "Compare Google Ads Transparency Center and LinkedIn Ad Library campaigns for HubSpot and Salesforce in the EU."
- "Extract active advertisers bidding on 'CRM software' on LinkedIn and return verified B2B contact emails with a lead quality score >= 60."

Out of scope (the boundary):

- "Scrape private Instagram DMs, personal Facebook profiles, or paywalled LinkedIn member messages." This skill only queries public ad transparency libraries and public company websites. For local business directories without paid-ad signals, use a Google Maps leads skill instead.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth for Apify CLI)
  - `APIFY_TOKEN` environment variable (pass via `Authorization: Bearer` header when calling the REST API; never embed tokens in query URLs)
  - Token from [Apify Console -> Settings -> Integrations](https://console.apify.com/settings/integrations)

## Workflow

1. **Clarify target network, required fields, and budget:** Identify whether the user wants **Meta** (DTC, e-commerce, local services), **Google Ads Transparency** (Search, Shopping, YouTube advertisers), **LinkedIn Ad Library** (B2B SaaS, enterprise), or a cross-channel comparison, plus country/region (`DE`, `US`, `GB`, `FR`) and strict `maxAds` / `maxDomains` caps. For Meta, ask or decide whether standard ad extraction is enough (default to Apify's lower-cost `apify/facebook-ads-scraper` at `$0.0034` to `$0.0058`/ad) or whether EU DSA reach (`euTotalReach`), `minDaysRunning` filtering, and `winningAdScore` justify `apexfetch/meta-ad-library-winning-ads-scraper` (`$0.015`/ad Free, `$0.006`/ad Gold+ from 5 January 2027).
2. **Inspect live input schema and pricing before calling:** Verify current parameter names and active `PAY_PER_EVENT` prices with `apify actors info` rather than guessing fields or rates.
3. **Run Step 1 (Ad Library discovery), filter out social and marketplace domains, and check cost:** Start with a small pilot (`maxAds: 10`, `maxDomains: 5` to `10`) and confirm with the user before scaling past `$5` estimated PPE spend (see [`references/gotchas.md`](references/gotchas.md) for the exact rates effective 5 January 2027). For `apify/facebook-ads-scraper`, always pass a full Meta Ad Library search URL copied from the Ad Library page (including `&search_type=keyword_unordered&media_type=all`; shorter URLs return `"error": "no_items"`). Before Step 2 enrichment, collect unique brand-owned landing domains from `snapshot.linkUrl` / `snapshot.cards[].linkUrl` (`apify/facebook-ads-scraper`) or `landingDomain` / `landingUrl` (`apexfetch/*`), and drop social platforms (`facebook.com`, `instagram.com`, `wa.me`, `linktr.ee`) and retail marketplaces (`amazon.*` such as `amazon.in` or `amazon.de`, `ebay.*`, `etsy.com`, `walmart.com`, `shopee.*`, `aliexpress.com`, `flipkart.com`, `zalando.*`).
4. **Chain Step 2 (B2B Website Contact enrichment) and verify domain provenance:** Choose between:
   - **`vdrmota/contact-info-scraper` (Apify-maintained alternative):** Pass the filtered Step 1 landing URLs via `startUrls` when you only need website emails, phone numbers, and social links without DNS MX/SPF/DMARC checks or ad-pixel detection.
   - **`apexfetch/b2b-website-leads-contact-enricher` (community):** Pass the Step 1 `defaultDatasetId` via `inputDatasetId` (which declares `"resourceType": "dataset"` and `"resourcePermissions": ["READ"]`, reads both `apexfetch/*` and `apify/facebook-ads-scraper` `snapshot.linkUrl` / `snapshot.cards[].linkUrl` datasets in `v1.0.15+`, skips social/marketplace domains automatically, and fails cleanly if the dataset cannot be read), or pass the pre-filtered `domains` array directly (`"domains": [...]`) when you want explicit control over the exact list of domains to enrich alongside live DNS MX/SPF/DMARC checks and 36 ad-pixel/storefront signals.
   After Step 2 finishes, cross-check that every returned `domain` is present in the filtered landing-domain set from Step 1 before presenting leads to the user.
5. **Deliver structured lead and creative intelligence:** Summarize top creatives paired with advertiser contacts and the Apify Console dataset link. **Verification rule:** only call an email address "verified" when `hasMxRecord` is `true` (and `hasVerifiedEmail` is `true`). If a contact record has an email string with `hasMxRecord: false`, list it separately as unverified and warn the user before outbound use.

## Actor routing

| User need | Actor ID | Tier | When to choose |
|-----------|----------|------|----------------|
| Meta Ad Library (default bulk ad discovery) | `apify/facebook-ads-scraper` | apify | **Default for Meta:** Apify-maintained and lower cost (`$0.0034` to `$0.0058`/ad) when standard ad creatives and destination URLs (`snapshot.linkUrl`, `pageName`) are enough |
| Meta Ad Library + EU DSA reach & winning-ad scoring | `apexfetch/meta-ad-library-winning-ads-scraper` | community | Higher cost from 5 Jan 2027 (`$0.015`/ad Free, `$0.006` Gold+); choose when you specifically need `euTotalReach`, `minDaysRunning` filtering, `winningAdScore`, or built-in landing-page tech enrichment |
| Google Ads Transparency (Search / YouTube / Shopping) | `apexfetch/google-ads-transparency-scraper` | community | Competitor domain/keyword ads + EU reach & targeting (`region`, `adFormat`) |
| LinkedIn Ad Library (B2B SaaS ads, no cookies) | `apexfetch/linkedin-ad-library-scraper` | community | B2B sponsor creatives & EU impressions by company/keyword (`countries`, `dateOption`) |
| Website emails, phones & social links (Apify-maintained) | `vdrmota/contact-info-scraper` | apify | **Apify-maintained alternative for Step 2:** extracts emails, phones, and social profiles from filtered landing URLs (`startUrls`) |
| Chain advertiser domains -> MX-verified B2B emails & ad pixels | `apexfetch/b2b-website-leads-contact-enricher` | community | Direct `inputDatasetId` chaining (supports both `apify/facebook-ads-scraper` and `apexfetch/*` datasets), live DNS MX/SPF/DMARC verification (`hasMxRecord`), mail provider, `b2bLeadQualityScore`, and 36 ad-pixel/storefront signals |

See [`references/actor-index.md`](references/actor-index.md) for full parameter guidance, exact 5 January 2027 event pricing, and fallback routing.

## Calling Actors via Apify CLI (recommended)

Always include `--json` (or `--format json` for datasets), `--user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads`, and `2>/dev/null`:

### 1. Inspect live input schema and pricing

```bash
apify actors info "apify/facebook-ads-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```

### 2. Discover active Meta ads (default Apify Actor or EU-reach community Actor)

**Default (lower cost, Apify-maintained):** copy the full search URL from the Meta Ad Library page (including `&search_type=keyword_unordered&media_type=all`; omitting those parameters causes `apify/facebook-ads-scraper` to return `"error": "no_items"`):

```bash
apify actors call "apify/facebook-ads-scraper" \
  -i '{"startUrls":[{"url":"https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=DE&q=skincare&search_type=keyword_unordered&media_type=all"}],"resultsLimit":10}' \
  --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```

**When EU DSA reach (`euTotalReach`), `minDaysRunning`, or `winningAdScore` is needed:**

```bash
apify actors call "apexfetch/meta-ad-library-winning-ads-scraper" \
  -i '{"query":"skincare","country":"DE","activeStatus":"active","maxAds":10,"minDaysRunning":14,"includeEuTransparency":true,"enrichLandingPages":false,"sortOutputBy":"winning_score_desc"}' \
  --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```

Set `"enrichLandingPages": true` only if you need redirect decoding and homepage tech flags during Step 1 (adds `$0.03`/page on the Free plan from 5 January 2027).

Inspect Step 1 items and collect the brand-owned landing domains from `snapshot.linkUrl` / `snapshot.cards[].linkUrl` (`apify/facebook-ads-scraper`) or `landingDomain` / `landingUrl` (`apexfetch/*`), dropping social platforms (`facebook.com`, `instagram.com`, `wa.me`, `linktr.ee`) and retail marketplaces (`amazon.*`, `ebay.*`, `etsy.com`, `walmart.com`, `shopee.*`, `aliexpress.com`, `flipkart.com`, `zalando.*`):

```bash
apify datasets get-items "STEP1_DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```

### 3. Discover Google Ads Transparency or LinkedIn Ad Library campaigns

```bash
# Google Ads Transparency Center
apify actors call "apexfetch/google-ads-transparency-scraper" \
  -i '{"query":"nike.com","region":"DE","maxAds":10,"includeEuReachAndTargeting":true}' \
  --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null

# LinkedIn Ad Library (no cookies required; countries enum: ALL, US, DE, GB, FR, NL...)
apify actors call "apexfetch/linkedin-ad-library-scraper" \
  -i '{"query":"HubSpot","countries":"DE","maxAds":10,"includeEuReachAndTargeting":true}' \
  --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```

### 4. Chain Step 1 domains into B2B contact enrichment

**Option A (Apify-maintained alternative for emails, phones, and social links):** pass the filtered Step 1 brand URLs (from `snapshot.linkUrl` or `landingUrl`) to `vdrmota/contact-info-scraper`:

```bash
apify actors call "vdrmota/contact-info-scraper" \
  -i '{"startUrls":[{"url":"https://examplebrand.com"}],"maxRequestsPerStartUrl":4,"sameDomain":true}' \
  --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```

**Option B (direct dataset chaining or explicit `domains` + live DNS MX/SPF/DMARC verification + 36 ad pixels):** `inputDatasetId` reads datasets from both `apify/facebook-ads-scraper` (`snapshot.linkUrl`, `snapshot.cards[].linkUrl`, and `l.facebook.com` unwrapping in `v1.0.15+`) and `apexfetch/*` ad scrapers while automatically dropping social/marketplace domains. You can also pass the filtered Step 1 list directly via `"domains": ["brand1.com", "brand2.com"]`:

```bash
# Direct dataset chaining (works with both apify/facebook-ads-scraper and apexfetch/* datasets)
apify actors call "apexfetch/b2b-website-leads-contact-enricher" \
  -i '{"inputDatasetId":"STEP1_DATASET_ID","maxDomains":10,"verifyMxRecords":true,"detectTechAndPixels":true,"onlyWithEmails":true,"minLeadScore":50}' \
  --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null

# Or pass the filtered brand domains explicitly
apify actors call "apexfetch/b2b-website-leads-contact-enricher" \
  -i '{"domains":["brand1.com","brand2.com"],"maxDomains":10,"verifyMxRecords":true,"detectTechAndPixels":true,"onlyWithEmails":true,"minLeadScore":50}' \
  --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```

### 5. Fetch structured JSON results and verify Step 1 domain match

```bash
apify datasets get-items "ENRICHED_DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```

Before reporting results to the user, verify three invariants on the Step 2 output:
1. The Step 2 run status is `SUCCEEDED` (if `inputDatasetId` was unreadable or contained only social/marketplace links, `apexfetch/b2b-website-leads-contact-enricher` fails cleanly rather than returning unrelated defaults).
2. Every `domain` in `ENRICHED_DATASET_ID` appears in the filtered brand-domain list extracted from `STEP1_DATASET_ID` (strip `www.` and lowercase before comparing). Discard and flag any mismatch.
3. Only mark an email as "verified" when `hasMxRecord` is `true` (if `hasMxRecord` is `false`, label the contact unverified even when `primaryEmail` is populated).

## Key output fields to present

- **Meta default (`apify/facebook-ads-scraper`):** `adArchiveID`, `pageName`, `isActive`, `startDateFormatted`, `snapshot.linkUrl`, `snapshot.cards[].linkUrl`, `snapshot.title`, `snapshot.ctaText`, `snapshot.body.text`, `snapshot.pageName`
- **Community Ad Library (`apexfetch/*`):** `adArchiveId`, `pageName`, `isActive`, `daysRunning`, `isWinningAd14d`, `isWinningAd30d`, `winningAdScore`, `creativeVariationsCount`, `euTotalReach`, `headline`, `ctaText`, `landingUrl`, `landingDomain`
- **Step 2 Apify-maintained (`vdrmota/contact-info-scraper`):** `domain`, `url`, `emails`, `phones`, `linkedIns`, `twitters`, `instagrams`, `facebooks`
- **Step 2 MX & pixel enrichment (`apexfetch/b2b-website-leads-contact-enricher`):** `domain`, `companyName`, `b2bLeadQualityScore`, `primaryEmail`, `emailsCount`, `hasVerifiedEmail`, `emailDeliverability`, `emailProvider`, `hasMxRecord`, `hasSpfRecord`, `hasDmarcRecord`, `isRunningPaidAds`, `ecommercePlatform`, `linkedinUrl`

## References

- [`references/actor-index.md`](references/actor-index.md): full routing table across Meta, Google, LinkedIn, and B2B enrichment Actors (including Apify-maintained defaults/alternatives and exact 5 January 2027 event pricing)
- [`references/gotchas.md`](references/gotchas.md): cost guardrails, EU DSA region rules, marketplace filtering, dataset-chaining verification, and failure recovery
