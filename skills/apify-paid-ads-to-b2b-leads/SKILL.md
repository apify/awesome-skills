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

Discover companies actively spending budget on **Meta Ad Library**, **Google Ads Transparency Center**, and **LinkedIn Ad Library**, score their longest-running winning creatives (including EU DSA reach), and chain their brand-owned landing domains into live **DNS MX/SPF/DMARC-verified B2B email and ad-pixel enrichment**.

> **Disclosure:** Routed `apexfetch/*` Actors are built and maintained by the author. Official `apify/*` alternatives are listed alongside them in [`references/actor-index.md`](references/actor-index.md). No affiliate parameters are used in this skill.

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

1. **Clarify target network and scope:** Identify whether the user wants **Meta** (DTC, e-commerce, local services), **Google Ads Transparency** (Search, Shopping, YouTube advertisers), **LinkedIn Ad Library** (B2B SaaS, enterprise), or a cross-channel comparison, plus country/region (`DE`, `US`, `GB`, `FR`) and strict `maxAds` / `maxDomains` caps.
2. **Inspect live input schema and pricing before calling:** Verify current parameter names and active `PAY_PER_EVENT` prices with `apify actors info` rather than guessing fields or rates.
3. **Run Step 1 (Ad Library discovery), filter out social and marketplace domains, and check cost:** Start with a small pilot (`maxAds: 10`, `maxDomains: 5` to `10`) and confirm with the user before scaling past `$5` estimated PPE spend (see [`references/gotchas.md`](references/gotchas.md) for the exact rates effective 5 January 2027). Before Step 2 enrichment, record the unique brand-owned landing domains from Step 1 and drop social platforms (`facebook.com`, `instagram.com`, `wa.me`, `linktr.ee`) and retail marketplaces (`amazon.*` such as `amazon.in` or `amazon.de`, `ebay.*`, `etsy.com`, `walmart.com`, `shopee.*`, `aliexpress.com`, `flipkart.com`, `zalando.*`).
4. **Chain Step 2 (B2B Website Leads enrichment) and verify domain provenance:** Pass the Step 1 `defaultDatasetId` into `apexfetch/b2b-website-leads-contact-enricher` via `inputDatasetId` (which declares `"resourceType": "dataset"` and `"resourcePermissions": ["READ"]`, skips social/marketplace domains automatically, and fails the run cleanly if the dataset cannot be read), or pass the filtered `domains` array directly with `verifyMxRecords: true` and `detectTechAndPixels: true`. After Step 2 finishes, cross-check that every returned `domain` is present in the filtered landing-domain set from Step 1 before presenting leads to the user.
5. **Deliver structured lead and creative intelligence:** Summarize top winning creatives (`pageName`, `daysRunning`, `winningAdScore`, `euTotalReach`, `landingUrl`) paired with verified advertiser contacts (`domain`, `b2bLeadQualityScore`, `primaryEmail`, `emailProvider`, `hasMxRecord`, `hasSpfRecord`, `hasDmarcRecord`, `ecommercePlatform`, `isRunningPaidAds`) and the Apify Console dataset link.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Meta Ad Library winning ads + EU DSA reach | `apexfetch/meta-ad-library-winning-ads-scraper` | community | Active ads, `daysRunning`, `winningAdScore`, `euTotalReach`, decoded `landingUrl` |
| Official Meta Ad Library baseline | `apify/facebook-ads-scraper` | apify | Official Apify Store Meta Ad Library scraper |
| Google Ads Transparency (Search / YouTube / Shopping) | `apexfetch/google-ads-transparency-scraper` | community | Competitor domain/keyword ads + EU reach & targeting (`region`, `adFormat`) |
| LinkedIn Ad Library (B2B SaaS ads, no cookies) | `apexfetch/linkedin-ad-library-scraper` | community | B2B sponsor creatives & EU impressions by company/keyword (`countries`, `dateOption`) |
| Chain advertiser domains -> verified B2B emails & pixels | `apexfetch/b2b-website-leads-contact-enricher` | community | Live DNS MX/SPF/DMARC verification, `primaryEmail`, `b2bLeadQualityScore`, storefront & ad pixels |

See [`references/actor-index.md`](references/actor-index.md) for full parameter guidance, exact 5 January 2027 event pricing, and fallback routing.

## Calling Actors via Apify CLI (recommended)

Always include `--json` (or `--format json` for datasets), `--user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads`, and `2>/dev/null`:

### 1. Inspect live input schema and pricing

```bash
apify actors info "apexfetch/meta-ad-library-winning-ads-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```

### 2. Discover active Meta winning ads with EU DSA reach

```bash
apify actors call "apexfetch/meta-ad-library-winning-ads-scraper" \
  -i '{"query":"skincare","country":"DE","activeStatus":"active","maxAds":10,"minDaysRunning":14,"includeEuTransparency":true,"enrichLandingPages":false,"sortOutputBy":"winning_score_desc"}' \
  --json \
  --user-agent apify-awesome-skills/apify-paid-ads-to-b2b-leads \
  2>/dev/null
```

Set `"enrichLandingPages": true` only if you need redirect decoding and homepage tech flags during Step 1 (adds `$0.03`/page on the Free plan from 5 January 2027).

Inspect Step 1 items and confirm which brand-owned landing domains remain after dropping social platforms (`facebook.com`, `instagram.com`, `wa.me`, `linktr.ee`) and retail marketplaces (`amazon.*`, `ebay.*`, `etsy.com`, `walmart.com`, `shopee.*`, `aliexpress.com`, `flipkart.com`, `zalando.*`):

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

### 4. Chain Step 1 dataset into MX-verified B2B email and pixel enrichment

Replace `STEP1_DATASET_ID` with the `defaultDatasetId` returned by Step 2 or Step 3 (or pass the filtered brand domains via `"domains": [...]` if you pre-filtered marketplaces locally):

```bash
apify actors call "apexfetch/b2b-website-leads-contact-enricher" \
  -i '{"inputDatasetId":"STEP1_DATASET_ID","maxDomains":10,"verifyMxRecords":true,"detectTechAndPixels":true,"onlyWithEmails":true,"minLeadScore":50}' \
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

Before reporting results to the user, verify two invariants on the Step 2 output:
1. The Step 2 run status is `SUCCEEDED` (if `inputDatasetId` was unreadable or contained only social/marketplace links, the Actor fails cleanly rather than returning unrelated defaults).
2. Every `domain` in `ENRICHED_DATASET_ID` appears in the filtered brand-domain list extracted from `STEP1_DATASET_ID` (strip `www.` and lowercase before comparing). Discard and flag any mismatch.

## Key output fields to present

- **Ad Library step:** `adArchiveId`, `pageName`, `isActive`, `daysRunning`, `isWinningAd14d`, `isWinningAd30d`, `winningAdScore`, `creativeVariationsCount`, `euTotalReach`, `headline`, `ctaText`, `landingUrl`, `landingDomain`
- **B2B Enrichment step:** `domain`, `companyName`, `b2bLeadQualityScore`, `primaryEmail`, `emailsCount`, `hasVerifiedEmail`, `emailDeliverability`, `emailProvider`, `hasMxRecord`, `hasSpfRecord`, `hasDmarcRecord`, `isRunningPaidAds`, `ecommercePlatform`, `linkedinUrl`

## References

- [`references/actor-index.md`](references/actor-index.md): full routing table across Meta, Google, LinkedIn, and B2B enrichment Actors with exact 5 January 2027 event pricing
- [`references/gotchas.md`](references/gotchas.md): cost guardrails, EU DSA region rules, marketplace filtering, dataset-chaining verification, and failure recovery
