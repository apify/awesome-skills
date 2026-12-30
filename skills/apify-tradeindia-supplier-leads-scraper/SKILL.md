---
name: apify-tradeindia-supplier-leads-scraper
description: "Find Indian B2B suppliers, products, published prices and MOQs on TradeIndia with the Apify Actor redomic/tradeindia-supplier-leads-scraper. Search product keywords to get one row per listing (company, product, city/state, price and currency, unit, MOQ, badges, URL), switch to suppliers mode for one row per company with price/MOQ ranges and profile URL, use detail mode for GSTIN, business address, website, year established and turnover band, or monitor a keyword for price, currency, MOQ, stock and badge changes. Search mode also supports onlyNewSinceLastRun. Returns flat rows with productScore, trustStamp, tiVerified, isManufacturer/isExporter, paymentTerms, supplyAbility, deliveryTime and changeType. Use when the user asks for TradeIndia suppliers/leads, Indian manufacturer prices, MOQ research, sourcing lists or supplier price alerts. Pay $3 per 1,000 rows ($0.003/result), monitor charges only new/changed rows, unchanged/removed/status rows free."
metadata:
  category: data-extraction
  keywords: "tradeindia, indian suppliers, supplier leads, b2b sourcing, manufacturers india, exporters, product prices, moq, wholesale prices, procurement, supplier list, price monitor, gstin, india sourcing"
author: Redomic
author_url: https://apify.com/redomic
---

# TradeIndia supplier leads, prices and MOQ

Turn an Indian sourcing question into supplier/product rows with published price and MOQ, a deduplicated company list, or a scheduled price/MOQ watchlist.

Disclosure: the routed Actor, `redomic/tradeindia-supplier-leads-scraper`, is built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "Find manufacturers of basmati rice in Karnal with prices under ₹100/kg and MOQ."
- "Build a unique company list for organic fertilizer suppliers in India."
- "Watch basmati rice prices and MOQs weekly and tell me what changed."
- "Check GSTIN, website and turnover band for these product pages."

Out of scope (the boundary):

- "Contact the suppliers, send RFQs or buy." The Actor only reads public TradeIndia listing pages; no login, messaging or purchasing. It does not add emails, phone numbers or contact people.
- "Verify a company's legal status or live GSTIN validity." Detail rows show the public facts a seller publishes; they are not a compliance/KYC check.
- "Other marketplaces (IndiaMART, Alibaba, global B2B)." This skill covers TradeIndia only; use another Actor for other sources.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| TradeIndia product/supplier search, company leads, detail, monitor | `redomic/tradeindia-supplier-leads-scraper` | community | One row per listing (search), one row per company (suppliers), GSTIN/turnover detail, price/MOQ monitor |
| Other B2B marketplaces/company registries | see another suitable Actor/skill | community | Not this skill |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Choose mode (search/suppliers/detail/monitor) and keywords/URLs
- [ ] Step 2: Add pre-billing filters (city/category/price/supplierType/score)
- [ ] Step 3: Estimate cost and set maxItems/maxPages
- [ ] Step 4: Run, read STATUS/SUMMARY, fetch dataset
- [ ] Step 5: Deliver with published-vs-requested price caveats and coverage
```

### Step 1: Choose mode and inputs

- **Search** (`mode: "search"`, default): one row per product listing for `query` or `queries` (multiple keywords share `maxItems`, dedupe by product ID, each keyword gets its own STATUS row; `searchKeywords` alias accepted). Filters: `category` (TradeIndia category text), `city`, `supplierType` (`manufacturers`, `exporters`, `trustStamp`; any-of), `minProductScore` (e.g. 90), `minPrice`/`maxPrice`, `onlyNewSinceLastRun` (skip listings already delivered for this keyword; quiet run returns no rows/no charge; status carries `skipped`). `maxItems` default 100 (max 5000); `maxPages` default 100 (28 suppliers/page). A manufacturer page URL also works as `query`.
- **Suppliers** (`mode: "suppliers"`): one row per company after grouping matching listings, with `sellerProfileUrl`, `listingCount`, `priceMinAmount`/`priceMaxAmount`, `priceText` range, `moqMin`/`moqMax`, `topProductUrls`, badges; a company with several listings is returned and charged once.
- **Detail** (`mode: "detail"`, `productUrls: [{"url":"https://www.tradeindia.com/products/..."}]`): adds public seller facts `gstin`, `businessAddress`, `website`, `turnoverBand`, `memberSince`, `brand`, `latitude`, `longitude`, `mapUrl`, `supplyAbility`, `deliveryTime`, `certifications`, `extraImages`, `specifications`, `tradeInformation`. Missing facts are omitted, not invented; no emails/phones/contact names.
- **Monitor** (`mode: "monitor"`): same keyword/filters as search; state per keyword; returns `changeType` `new`/`changed`/`removed`; changed rows carry `previousPriceText`, `previousMoq`, `previousProduct`, `previousCompany`, and `firstSeen`. Fingerprint covers price, currency, MOQ, unit, stock, badges. A new watch records a baseline; its STATUS says it's a baseline rather than billing a full snapshot as an alert. Unchanged and removed rows are free; a day with no changes returns no rows and no charge.

### Step 2: Inputs, filters and matching

Exact title matching: search/monitor keep only listings whose product title contains **every word** of the keyword, so `basmati rice` doesn't bill for rice mills or Sona Masoori. If no title matches all words, the Actor returns the closest titles and says so in STATUS instead of returning an empty dataset. TradeIndia's category is not used as a title proxy. Filters apply while pages are collected (so `maxItems` counts only matching rows). `onlyNewSinceLastRun` is for a fresh-list feed; use `mode: "monitor"` when you need changes to prices/MOQs of suppliers you already have.

### Step 3: Cost and caps

Price: **$3.00 per 1,000 result rows** ($0.003/result) in search, suppliers and detail modes; monitor charges **$3.00 per 1,000 new or changed rows**. No start fee (pay-per-event result/change only). 28 rows = $0.084; 1,000 rows = $3.00. Unchanged rows, removed rows, status rows and summary rows are free; a watch with no changes costs $0; monitor baseline status explains new watch billing. Start with a small `maxItems` (10–20) to inspect fields; then scale. For a run over about $5 (≈1,700 rows), state the cap/estimate; above ~$20 get explicit confirmation. Use `maxItems`/`maxPages` and `maxTotalChargeUsd` via API/MCP where available.

### Step 4: Run and read status

```bash
apify actors info "redomic/tradeindia-supplier-leads-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-tradeindia-supplier-leads-scraper 2>/dev/null
```

Examples:

```bash
apify actors call "redomic/tradeindia-supplier-leads-scraper" \
  -i '{"mode":"search","query":"basmati rice","city":"Karnal","minPrice":70,"maxPrice":120,"maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-tradeindia-supplier-leads-scraper \
  2>/dev/null

apify actors call "redomic/tradeindia-supplier-leads-scraper" \
  -i '{"mode":"suppliers","queries":["basmati rice","organic fertilizer"],"maxItems":50}' \
  --json \
  --user-agent apify-awesome-skills/apify-tradeindia-supplier-leads-scraper \
  2>/dev/null

apify actors call "redomic/tradeindia-supplier-leads-scraper" \
  -i '{"mode":"detail","productUrls":[{"url":"https://www.tradeindia.com/products/1121-white-sella-basmati-rice-9329845.html"}]}' \
  --json \
  --user-agent apify-awesome-skills/apify-tradeindia-supplier-leads-scraper \
  2>/dev/null
```

Read dataset rows from `defaultDatasetId`:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-tradeindia-supplier-leads-scraper 2>/dev/null
```

Read `STATUS` and `SUMMARY` in the run's key-value store for per-keyword `_status` (`ok`/`partial`/`empty`/`failed`) and reasons, `totalMatches` (TradeIndia's reported match count), `skipped` and coverage. Status rows are never in the dataset and never charged.

### Step 5: Deliver

- Report count delivered vs `totalMatches`/STATUS, filters and keywords, and whether a run stopped at `maxPages`/`maxItems` (`partial`) or matched nothing. A run with zero rows charges zero events.
- State price as published: `priceAmount` with `priceCurrency` and `priceUnit` (INR and USD both appear on TradeIndia). `priceText` is the seller's own wording; `priceMinAmount`/`priceMaxAmount` are numeric bounds where published. `priceOnRequest: true` means price is hidden/null — never treat as zero or estimate.
- MOQ: keep the raw `moq` text and numeric `moqValue`/`moqUnit`; unit varies (kg, ton, piece, etc.). Don't compare MOQs without checking units.
- Suppliers mode: one row per company; price/MOQ ranges are across its matching listings (`listingCount` tells how many). Don't sum or dedupe across keywords twice. `query` on every search/monitor row names the keyword that produced it.
- Detail mode: show only public facts returned (GSTIN, address, website, turnover band, specs). Missing fields stay absent; no emails/phones/contact people are collected. This is seller-published data, not independent verification.
- Monitor: report baseline vs `changeType` and `previousPriceText`/`previousMoq`; quiet run = 0 rows and $0. First run of a watch is baseline; keep inputs stable.

## Output fields (verified names)

Product/search rows: `id`, `url`, `query`, `company`, `product`, `productLong`, `description`, `category`, `priceText`, `priceAmount`, `priceCurrency`, `priceApprox`, `priceMinAmount`, `priceMaxAmount`, `priceOnRequest`, `moq`, `moqValue`, `moqUnit`, `priceUnit`, `measureUnit`, `city`, `state`, `country`, `businessType`, `paymentTerms`, `supplyAbility`, `deliveryTime`, `certifications`, `brand`, `keywords`, `establishedYear`, `memberSince`, `productScore`, `imageUrl`, `source`, `trustStamp`, `tiVerified`, `premiumSeller`, `superSeller`, `bestSeller`, `madeInIndia`, `inStock`, `isManufacturer`, `isExporter`, `isSupplier`, `isTrader`, `scrapedAt`. `suppliers` mode adds `sellerProfileUrl`, `listingCount`, `moqMin`, `moqMax`, `topProductUrls` (and uses `priceMinAmount`/`priceMaxAmount`/`priceText` as company ranges). `detail` adds `gstin`, `businessAddress`, `website`, `turnoverBand`, `brand`, `latitude`, `longitude`, `mapUrl`, `extraImages`, `specifications`, `tradeInformation` (plus existing supply/delivery/certification fields). `monitor` adds `changeType`, `firstSeen`, and on changed rows `previousPriceText`, `previousMoq`, `previousProduct`, `previousCompany`; removed rows carry last published company/product/price/MOQ.

## Troubleshooting and honest limits

- **No exact title matches:** search returns the closest titles and STATUS explains that no title matched every word instead of silently returning empty; read STATUS and refine the keyword. A keyword with truly no matches/dead URL is reported in STATUS and the run still succeeds (zero rows → zero charge).
- **`partial` / fewer rows than `totalMatches`:** filters excluded some listings or `maxPages` stopped paging first; STATUS reports TradeIndia's match count and reason. Raise caps or narrow the query/city/category; don't present a capped list as exhaustive.
- **Price/MOQ oddities:** prices are seller-published listings, not verified transaction prices; units and currencies vary (`INR`, `USD`). `priceOnRequest: true` -> `priceAmount: null`. Filters `minPrice`/`maxPrice` drop listings with no numeric price when set — say so if the user sees fewer rows.
- **Blocked/empty pages:** check STATUS/SUMMARY for failed/empty reasons; if TradeIndia challenges datacenter traffic, switch proxy to residential. Retry failed pages later rather than assuming no suppliers exist.
- **Monitor/onlyNew:** `onlyNewSinceLastRun` keeps a list fresh in search; `monitor` is the watch for price/MOQ/stock/badge changes (state per keyword). A new monitor watch's first run is a baseline, not an alert; quiet runs free. Unchanged/removed rows are free.
- **No contact data:** the Actor omits emails, phone numbers and contact people; detail mode only returns what the seller published publicly. Don't imply verification or endorsement of suppliers.
