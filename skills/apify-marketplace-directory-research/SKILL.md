---
name: apify-marketplace-directory-research
description: Research public app-marketplace directories (Shopify App Store, HubSpot App Marketplace, Atlassian Marketplace, Chrome Web Store) as structured records. Use when the user asks which apps exist in a marketplace category, who publishes them, how listings are priced or positioned, or wants a dataset of marketplace listings, developers, ratings, or reviews. Routes to four pay-per-event Apify Actors built by the skill author (see Disclosure section).
author: Union
author_url: https://apify.com/holistic_sandpaper_7kc
metadata:
  keywords: "shopify-app-store, hubspot-marketplace, atlassian-marketplace, chrome-web-store, app-directory, marketplace-research, competitor-apps"
  category: data-extraction
---

# Marketplace directory research

## Disclosure
All four Actors below are built and maintained by this skill's author
(Apify username `holistic_sandpaper_7kc`). No affiliate or referral parameters
are used. Each Actor is pay-per-event; state the cost estimate and set a charge
cap (`maxTotalChargeUsd`) before running.

## Actor routing and pricing (verified 2026-12-31, default 512 MB)

The `apify-actor-start` event is charged once per GB of run memory, minimum one event
(one event at the default 512 MB, four at 4 GB). Per-record prices below are unchanged.

| Marketplace | Actor | `apify-actor-start` | Primary record | `review-record` |
| --- | --- | --- | --- | --- |
| Shopify App Store | `holistic_sandpaper_7kc/shopify-app-store-parser` | $0.0005 | `app-record` $0.0009 | $0.0002 |
| HubSpot App Marketplace | `holistic_sandpaper_7kc/hubspot-app-intel` | $0.0005 | `app-record` $0.0009 | $0.0002 |
| Atlassian Marketplace | `holistic_sandpaper_7kc/atlassian-marketplace-scraper` | $0.00005 | `app-record` $0.001 | $0.0002 |
| Chrome Web Store | `holistic_sandpaper_7kc/chrome-web-store-scraper` | $0.0005 | `apify-default-dataset-item` $0.001 | — (no review event) |

### Verified input fields (updated 2026-12-31; no field is required)

- Shopify / HubSpot: `mode` (`"urls"` | `"category"` | `"search"`, optional — inferred
  from the other fields when omitted: `category` if set, else `search`, else `urls`),
  `urls`, `category`, `search` (Shopify max 30 keywords, HubSpot max 20), `maxApps`
  (1–500, default 20; per keyword in search mode), `includeReviews` (default `false`),
  `maxReviewsPerApp` (0–500, default 20), `proxyConfiguration` (optional, off by default).
- Atlassian: `category` (default `"jira"`; also `"confluence"`, `"bitbucket"`,
  `"jira software"`, `"jira service management"`, `"all"` for every product/category, or
  an exact Marketplace category name such as `"Time tracking"`), `searchQuery`,
  `hosting` (`"cloud"` default | `"dataCenter"` | `"server"` | `""` for any hosting),
  `maxItems` (1–1000, default 50), `includeReviews` (default `false`),
  `maxReviewsPerApp` (0–500, default 20), `proxyConfiguration` (optional).
- Chrome Web Store: provide at least one of `searchQueries` (array of strings),
  `category`, `startUrls` (array of `{"url": "..."}` objects; detail, search and
  category URLs accepted, `requestsFromUrl` entries unsupported). `maxItems` 1–100,
  default 50 — a cap across all inputs, not a target: only the first page per
  search/category is read (about 20–32 extensions per source, no pagination).
  `proxyConfiguration` optional.

### Key output fields
- **Shopify**: `recordType`, `handle`, `url`, `name`, `tagline`, `rating`, `reviewCount`, `ratingBreakdown`, `builtForShopify`, `pricingPlans`, `categoryRank` / `searchRank` (organic only, sponsored excluded). Reviews include store name, country, rating, date, body, developer reply.
- **HubSpot**: `recordType`, `slug`, `url`, `listingId`, `offeringId`, `sourceId`, `productType`, `displayTag`, `name`, `tagline`, `description`, `overviewText`, `developerName`, `developerUrl`, `categories`, `installCount`, `rating`, `reviewCount`, `pricingType`, `pricingPlans`, `searchMatches`.
- **Atlassian**: `recordType`, `addonKey`, `name`, `tagline`, `summary`, `vendorName`, `vendorWebsite`, `vendorSupportEmail`, `vendorContactEmail`, `vendorMarketplaceUrl`, `supportUrl`, `documentationUrl`, `hosting`, `applications`, `priceModel`.
- **Chrome Web Store**: `extensionId`, `name`, `shortDescription`, `developerName`, `developerEmail`, `developerWebsite`, `userCount`, `rating`, `ratingCount`, `category`, `version`, `lastUpdated`, `privacyPolicyUrl`, `storeUrl`.

## Cost examples (default 512 MB, no reviews)
- 100 Shopify or HubSpot app records: `$0.0005 + 100 × $0.0009 = $0.0905`
- 100 Atlassian app records: `$0.00005 + 100 × $0.001 = $0.10005`
- 100 Chrome extension results: `$0.0005 + 100 × $0.001 = $0.1005`
  100 is the per-run cap (`maxItems` maximum); reaching it needs several
  queries/categories/URLs, since each source yields only its first page
  (about 20–32 extensions).
- Review records add `$0.0002` each (100 reviews = `+$0.02`) for Shopify, HubSpot, and Atlassian only.

## Minimal input examples
- **Shopify (`holistic_sandpaper_7kc~shopify-app-store-parser`)**:
  `{"mode":"category","category":"marketing-and-conversion-marketing-email-marketing","maxApps":20,"includeReviews":false}`
- **HubSpot (`holistic_sandpaper_7kc~hubspot-app-intel`)**:
  `{"search":["crm"],"maxApps":10,"includeReviews":false}`
- **Atlassian (`holistic_sandpaper_7kc~atlassian-marketplace-scraper`)**:
  `{"category":"Time tracking","hosting":"cloud","maxItems":20,"includeReviews":false}`
- **Chrome Web Store (`holistic_sandpaper_7kc~chrome-web-store-scraper`)**:
  `{"searchQueries":["ad blocker"],"maxItems":20}`

## Workflow
1. Confirm the marketplace, scope (category / search / specific URLs), and max record count.
2. Estimate cost from the table above (add reviews only if requested for Shopify/HubSpot/Atlassian), tell the user, and start the run via `apify api` so you can enforce `maxTotalChargeUsd` (e.g., estimate × 1.2) using the user's own Apify auth (`APIFY_TOKEN` or `apify login`; never hard-code a token):

```bash
# Start a capped run (replace actor ID and input JSON from the examples above)
apify api POST "acts/holistic_sandpaper_7kc~shopify-app-store-parser/runs" \
  -p '{"maxTotalChargeUsd":0.03,"waitForFinish":60}' \
  -d '{"mode":"category","category":"marketing-and-conversion-marketing-email-marketing","maxApps":20,"includeReviews":false}' \
  --user-agent apify-awesome-skills/apify-marketplace-directory-research 2>/dev/null
```

   Note `data.id` and `data.defaultDatasetId` from the response. If `data.status` is still `RUNNING`, wait for completion with `apify runs wait <runId>`.
3. Fetch the dataset rows using `defaultDatasetId` (or `storage.defaultDatasetId` when using MCP):

```bash
apify datasets get-items <defaultDatasetId> --format json --user-agent apify-awesome-skills/apify-marketplace-directory-research 2>/dev/null
```

4. Present the returned rows as a clean table using the real field names above. Keep missing/unpublished contact or rating fields `null`/blank — never invent values.
5. For recurring tracking, suggest scheduled runs and diffing by stable ID (`handle`, `slug`, `addonKey`, or `extensionId`).

## Example prompts
- "Compare the top 20 organic Shopify email marketing apps with pricing plans and Built for Shopify status."
- "List Jira Cloud time tracking apps with vendor websites and publicly listed support emails."
- "Find Chrome ad blocker extensions with approximate user counts, ratings, and developer websites."
- **Out of scope**: Scraping private/authenticated dashboards, sending cold emails, or collecting non-public personal contact info.

## Empty / blocked / failed results
- **Empty dataset**: Report "no records returned" with the exact input used; verify the category/query exists on the marketplace, then retry once with a broader term. Do not invent rows.
- **Blocked or far fewer rows than visible**: Stop, report the count gap and run ID, and file an issue via the Actor's Issues tab. Do not loop retries (each retry charges `apify-actor-start`).
- **Failed run**: Report the status/error verbatim, verify inputs against the schema notes above, fix once, and re-run only with the same `maxTotalChargeUsd` cap.

## Gotchas
- Public directory data only; unpublished emails/fields return `null`, not fabricated strings.
- Store-reported Chrome `userCount` / `ratingCount` values are rounded approximations.
- Verify published support/contact emails before outreach and follow applicable anti-spam law.
