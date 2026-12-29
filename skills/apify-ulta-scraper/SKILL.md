---
name: apify-ulta-scraper
description: "Track Ulta Beauty products, prices, discounts, ratings, reviews and stock with the Apify Actor redomic/ulta-scraper. Search by product type, brand, category URL or UPC, fetch product detail and shade variants, pull product reviews, watch a fixed competitor list, feed a category price/stock monitor, or get a dated delisted-SKU absence feed. Returns flat rows with brand, title, priceAmount, listPriceAmount, salePriceAmount, onSale, discountPercent, rating, reviewCount, inStock, availability, variant info, review rows and URLs. Use when the user asks for Ulta product prices, beauty competitor pricing, Ulta stock or price-drop alerts, new review monitoring, or Ulta category exports. Pay per delivered product/review row ($1.40 per 1,000), monitor only bills changes, no start fee."
metadata:
  category: data-extraction
  keywords: "ulta, ulta beauty, beauty products, cosmetics pricing, makeup prices, skincare products, product prices, stock monitor, price drops, reviews, competitor pricing, retail data"
author: Redomic
author_url: https://apify.com/redomic
---

# Ulta Beauty products, prices and reviews

Turn a beauty retail question into structured Ulta rows: one row per product for discovery/detail, one row per review for reviews mode, or change rows for a fixed watchlist. Use filters before paying for products.

Disclosure: the routed Actor, `redomic/ulta-scraper`, is built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "What are the top-rated vitamin C serums under $30 at Ulta right now?"
- "Watch these Estée Lauder and MAC foundation listings and tell me when price or stock changes."
- "Pull recent 1-star reviews mentioning 'dry' for this foundation."
- "Which products disappeared from this Ulta category since last week?"

Out of scope (the boundary):

- "Buy the product or add it to my Ulta cart." These Actors only read public pages; no login, cart or checkout.
- "Scrape customer emails or reviewer personal details." Reviews mode returns review text, rating and dates without reviewer names; no personal contact data.
- "Other retailers (Sephora, Amazon, brand DTC)." This skill covers Ulta only; use another suitable Actor for other retailers.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Ulta products, prices, reviews, competitor watch, category monitor | `redomic/ulta-scraper` | community | Search/category/brand discovery, detail with shades/ingredients, reviews, watchCompetitors, monitor |
| Other beauty/retail stores | see another suitable Actor/skill | community | Not this skill |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Choose mode and input (search/category/brand vs detail/reviews/watch)
- [ ] Step 2: Set filters, caps and review/product limits
- [ ] Step 3: Estimate cost and confirm for large runs
- [ ] Step 4: Run, read STATUS and dataset rows
- [ ] Step 5: Validate, report coverage, deliver table/export
```

### Step 1: Choose mode

- **Discovery** (`mode: "discovery"`, default) — search by product type/brand/phrase/keyword, category path or brand page. `query` can be `mascara`, `cerave`, `vitamin c serum`, `/shop/makeup/face/foundation`, `/brand/tarte` or a full Ulta URL. Use `categoryUrls` for several categories in one run, or `searchQueries` for several keywords; `maxItems` is shared and product IDs are deduplicated. Do not set both `query` and `searchQueries`/`categoryUrls` (the single query takes precedence or they are not combined).
- **Detail** (`mode: "detail"`) — full product rows from `productUrls` (or single `query` URL/ID in detail mode): adds descriptions, ingredients, attributes, variants/shades, category path, images, reviews stats when enabled, directions/warnings.
- **Reviews** (`mode: "reviews"`) — one row per published review for a product, from the review service; use `maxReviews` (default 50, up to 500), `reviewSort`, `minRating`, `verifiedOnly`, `reviewKeyword`, `nativeOnly`, `newReviewsOnly`. For a capped set inside discovery/detail use `includeReviews: true` with `maxReviewsPerProduct` (default 2) and filter on `recordType`.
- **Item** (`mode: "item"`, `itemUrl`) — look up one pasted Ulta product URL with its recorded price history.
- **Monitor** (`mode: "monitor"`) — scheduled browse/watch: discovery-style inputs (`query`, `categoryUrls`, `searchQueries`) with only new/changed/removed products (unchanged/removed free).
- **Fixed watchlist** (`mode: "watchCompetitors"`, `competitorIds`) — check only the listing IDs supplied; first run saves a private baseline, later runs return only changed listings (`changeType` `priceChange`, `outOfStock`, `newListing`), with `previousPriceAmount` on price changes and a free key-value receipt. It never discovers new SKUs.
- **Delisted feed** (`delistedFeed: true` in discovery/monitor) — adds dated absence rows for SKUs missing from two separate browses (`lastSeen`, `absentObservations`, `delistedOn`, `delistBasis: "no-longer-listed"`); first run has no rows, only receipt. Check the `SUMMARY` `precisionGate`/`chargeable`: while the labeled sample gate is not met these rows are uncharged.

### Step 2: Inputs and filters

Common discovery/monitor inputs: `query`, `searchQueries`, `categoryUrls`, `maxItems` (default 50), `minPrice`, `maxPrice`, `minProductRating`, `onSaleOnly`, `gwpOnly`, `gnFilters` (Ulta facet tokens copied from a filtered URL `gn=`), `sort`, `onlyChanges` (discovery/detail: only products whose price differs from first recorded), `delistedFeed`. Review inputs: `maxReviews`, `reviewSort` (`newest`, `highest`, `lowest`, `most-helpful`), `minRating`, `verifiedOnly`, `reviewKeyword`, `newReviewsOnly`, `nativeOnly`. Detail extras: `includeQA`, `includeReviewStats`.

### Step 3: Cost and caps

The Actor charges **$1.40 per 1,000 rows** ($0.0014/result): each delivered product row in discovery/detail, each review row in reviews mode, and each linked review row when `includeReviews` is on. No start fee. 500 products = $0.70; the default 50-product run = $0.07. `monitor` charges only new/changed products; unchanged and removed products are free. `watchCompetitors` charges only changed listings; unchanged runs and the receipt are free. `newReviewsOnly` charges only new reviews; a run with none costs nothing. Delisted absence rows are free while the precision gate is unmet. Start with a small `maxItems` (e.g. 10–20) and show a sample; raise caps only as needed. For a run above about $5, state the estimate and cap; above $20 get confirmation. Use `maxTotalChargeUsd` through API/MCP where available.

### Step 4: Run and read results

Fetch the live schema before unusual inputs:

```bash
apify actors info "redomic/ulta-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-ulta-scraper 2>/dev/null
```

Examples:

```bash
apify actors call "redomic/ulta-scraper" \
  -i '{"mode":"discovery","query":"vitamin c serum","maxPrice":30,"minProductRating":4,"onSaleOnly":true,"maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-ulta-scraper \
  2>/dev/null

apify actors call "redomic/ulta-scraper" \
  -i '{"mode":"detail","productUrls":["https://www.ulta.com/p/double-wear-stay-in-place-longwear-matte-foundation-pimprod2057355?sku=2651970"],"includeReviewStats":true}' \
  --json \
  --user-agent apify-awesome-skills/apify-ulta-scraper \
  2>/dev/null

apify actors call "redomic/ulta-scraper" \
  -i '{"mode":"reviews","query":"https://www.ulta.com/p/double-wear-stay-in-place-longwear-matte-foundation-pimprod2057355?sku=2651970","reviewKeyword":"dry","maxReviews":20,"minRating":1,"reviewSort":"newest"}' \
  --json \
  --user-agent apify-awesome-skills/apify-ulta-scraper \
  2>/dev/null
```

Read the dataset from `defaultDatasetId`:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-ulta-scraper 2>/dev/null
```

Read the run's key-value `STATUS` / `SUMMARY` records before delivering: check `rows`, `pagesFetched`, `totalCollected`, `badPages`, `filtersApplied`, `onlyChanges` reason, `precisionGate`, and per-brand history summary rows. Status/summary rows are never in the dataset and are not charged.

### Step 5: Deliver

- Report the count delivered vs `totalCollected`/`rows` in STATUS, the filters used, and whether a run was `partial` (`badPages`).
- Give price in the row's `priceCurrency` (USD); distinguish `priceAmount` (current), `listPriceAmount`, `salePriceAmount`, `onSale` and `discountPercent`. Don't average sale and list prices as the same metric.
- For reviews, separate product rows from review rows using `recordType` when `includeReviews` is on. Report the review cap and any `badPages`. Do not identify reviewers: names are not emitted.
- For monitor/watch runs, label the first run as a baseline, report `changeType` and `previousPriceAmount`/`changedFields` where present; a quiet run with no rows is healthy and free. Delisted rows are display evidence only while `chargeable` is false or gate not met — say so if relevant.
- Price history fields (`firstObservedAt`, `daysTracked`, `observedPriceCount`, `priceChangeSinceFirst`, `priceHistory`) only exist where the Actor has earlier observations; a first-seen product has no history fields instead of invented zeros.

## Output fields (verified names)

Product rows (discovery/detail): `id`, `sku`, `brand`, `title`, `priceAmount`, `priceCurrency`, `listPriceAmount`, `salePriceAmount`, `onSale`, `discountPercent`, `discount`, `rating`, `reviewCount`, `inStock`, `availability`, `badge`, `promoText`, `imageUrl`, `variantLabel`, `sourceType`, `url`, `onSale`, `scrapedAt`; history fields when available: `firstObservedAt`, `daysTracked`, `observedPriceCount`, `priceChangeSinceFirst`, `priceHistory`. Detail adds `description`, `gtin12`, `color`, `breadcrumbs`, `categoryPath`, `imageUrls`, `ingredients`, `attributes`, `attributeCount`, `sampleReviews`, `variants` (`sku`, `name`, `shadeDescription`, `priceAmount`, `availability`, `swatchUrl`, `imageUrl`, `url`, `selected`, `listPriceAmount` when present), `howToUse`, `warnings`, `reviewStats` with `includeReviewStats`, `questions` with `includeQA`. Watch rows add `changeType` (`priceChange`, `outOfStock`, `newListing`) and `previousPriceAmount` on price changes. Delisted rows add `lastSeen`, `absentObservations`, `delistedOn`, `delistBasis`. Review rows: `recordType` (when mixed with `includeReviews`), `reviewId`, `legacyId`, `rating`, `date`, `updatedDate`, `title`, `body`, `author`, `location`, `productId`, `productTitle`, `productUrl`, `sku` (for linked review rows), `verified`, `verifiedReviewer`, `staffReviewer`, `helpfulCount`, `notHelpfulVotes`, `helpfulScore`, `bottomLine`, `media`, `scrapedAt`.

## Troubleshooting and honest limits

- **Missing query/unsupported mode or sort:** a run with no `query`/category/product URL (or invalid mode/sort) finishes with a `STATUS` row naming accepted values and returns 0 rows, uncharged. Real fetch failures fail the run. Fetch the live schema if a field is rejected.
- **Blocked/partial pages:** Ulta may return 403/429/challenge pages; the Actor retries briefly. If a later page stays blocked, rows collected before it are returned and `STATUS` is `partial` with `badPages` listed — report the partial coverage rather than treating it as complete. Use a residential proxy if your environment is blocked.
- **Empty fields:** missing rating/review/price/availability fields stay empty because Ulta did not publish them; never invent values. Product rows have `inStock` false for sold-out/pre-order/discontinued and true for in-stock/limited stock.
- **Reviews:** a failing review page is skipped/reported in `STATUS` (`badPages`) and capped/blocked review rows are not charged; product rows stay intact. `maxReviews` is per product; `includeReviews` uses `maxReviewsPerProduct` and mixes both record types in one dataset.
- **OnlyChanges returns the full set when nothing moved or no prior price exists:** check `STATUS` for the explanation; don't interpret it as "all products changed." Price-history depth is only as far as shared observations exist (no backfill before first sighting).
- **Delisted feed:** requires two separate missing browses, never claims a sale or restock; first run has no delisted rows. Check `SUMMARY` `precisionGate`/`chargeable`; rows are free while the gate is unmet.
- **Scope:** public Ulta pages only; no cart/checkout, no reviewer personal data, no prices after the run time.
