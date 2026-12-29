---
name: apify-resale-price-research
description: "Research resale and used-goods prices with three Apify Actors: Mercari Japan (sold comps, price history, deals, listings, monitor), DBA.dk Denmark (classifieds and vehicles, market median, deals, monitor) and Otomoto.pl Poland (used cars and motorcycles, market median, price drops, dealer inventory, VIN/CEPiK detail, monitor). Returns flat rows with price, currency (JPY, DKK, PLN), condition, title, location, category/make/model, market median, savings, URL and changeType. Use when the user asks what an item sold for, wants sold comps, underpriced listings, resale price benchmarks, used-car prices in Poland or Denmark, Japanese resale research, or daily price-drop and new-listing alerts. Pay per delivered row, monitor charges only new/changed rows, no start fee."
metadata:
  category: data-extraction
  keywords: "resale prices, sold comps, used goods, second hand, mercari, mercari japan, dba dk, denmark classifieds, otomoto, poland used cars, used car prices, price benchmark, deals, underpriced, price monitor, resale research, market median"
author: Redomic
author_url: https://apify.com/redomic
---

# Resale and used-goods price research

Turn "what does this sell for?" or "find underpriced listings" into the right country/second-hand Actor and mode: sold comps for real transaction evidence, market medians/deals for asking-price shortlists, tick-level search/detail rows, and monitors for new or repriced stock.

Disclosure: the three routed Actors (`redomic/mercari-sold-comps`, `redomic/dba-scraper`, `redomic/otomoto-scraper`) are built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "What do used Canon cameras actually sell for on Mercari Japan, like-new grade only?"
- "Find underpriced bikes on DBA.dk in Copenhagen below 70% of the local median."
- "Show me BMW 3 Series cars in Warsaw priced below market; alert me on price drops."
- "Watch these Mercari keywords and tell me which items were repriced or sold today."

Out of scope (the boundary):

- "Buy or bid on this item for me." These Actors only read public listings and prices; they do not place orders/bids or log in.
- "Private seller contact details or phone numbers." No personal contact data is returned; business dealer fields are public where published, and private sellers are not identified.
- "New retail prices or fashion catalogues in other markets": use `apify-ecommerce` or an appropriate retail Actor. This skill is second-hand/resale and used vehicles in Japan, Denmark and Poland.

## Actor routing

| User need | Actor ID | Market and best for | Tier |
|-----------|----------|---------------------|------|
| Japanese second-hand goods, collectibles, cards, electronics, fashion | `redomic/mercari-sold-comps` | Japan (Mercari); sold comps/median/quartiles/sell-through, price history, deals, listings, condition grades, monitor | community |
| Danish classifieds and vehicles | `redomic/dba-scraper` | Denmark (DBA.dk); recommerce categories plus car/motorcycle/boat (`mobilityType`), market median, deals, monitor | community |
| Polish used cars, motorcycles, parts and dealer stock | `redomic/otomoto-scraper` | Poland (Otomoto.pl); car search/detail with VIN/CEPiK, market median/bargain flags, price drops, dealer visibility, monitor | community |
| Other country/market or new retail | see `apify-ecommerce` | Not this skill | community |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party). Pick by marketplace/country, not by keyword: Mercari = Japan/JPY, DBA = Denmark/DKK, Otomoto = Poland/PLN.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Pin marketplace, item/vehicle, condition and what price means
- [ ] Step 2: Pick the Actor and mode (comps vs medians vs listings vs monitor)
- [ ] Step 3: Set filters/caps and estimate cost
- [ ] Step 4: Run, read STATUS/summary, fetch dataset
- [ ] Step 5: Deliver with currency, sample size, median and caveats
```

### Step 1: Clarify the question

- **Sold comps** ("what did it sell for") → Mercari `comps` (completed + in-trade price picture), `history` for a dated series, or Mercari `search` with sold-only (`statusFilter: "sold_out"` / `soldOnly: true`) for individual sold rows. DBA and Otomoto report **asking prices** and market medians, not completed sale prices (DBA has no sold-only mode; Otomoto shows current listings and price drops). State this distinction clearly.
- **Underpriced finds** → Mercari `deals`, DBA `deals`, Otomoto `onlyBelowMarket: true` or `priceDroppedOnly`/`minPriceDropPct`.
- **Full listing details** → `detail` mode (Mercari/DBA/Otomoto) or Otomoto detail default; DBA `enrichDetails`; Mercari detail fields.
- **Ongoing alerts** → `monitor` mode (new/changed/removed); stateful and charges only new/changed rows (Mercari: new/changed; removed/unchanged free; DBA: removed/unchanged free; Otomoto: new/changed only).

### Step 2: Build input per Actor

**Mercari Japan** — key inputs: `mode` (`comps`, `history`, `deals`, `search`, `detail`, `monitor`; default `search`), `query`/`queries`, `excludeKeywords`, `itemCondition` (ids 1–6 or `new`, `likeNew`, `good`, `fair`, `damaged`, `poor`; narrows comps/deals too), `categoryId`/`categoryIds`, `brandId`/`brandIds`, `priceMin`/`priceMax`, `statusFilter` (`sold_out` default/sold-only, `on_sale`, `trading`, `all`), `sortBy` (`bestMatch`, `newest`, `priceLowToHigh`, `priceHighToLow`, `mostLiked`), `maxItems` (default 100, max 1000), `maxSoldRatio` (deals, default 0.7), `onlySanePrices`, `fetchDetails`, `startUrls`/`itemUrls`. Use `mode: "comps"` for one summary row per keyword instead of hundreds of listings; `mode: "history"` for up to 30 dated points (schedule daily; cannot be backfilled).

**DBA.dk Denmark** — key inputs: `mode` (`search`, `detail`, `monitor`, `deals`), `query`/`queries`, `startUrls`/`listingUrls`/`listingIds`, `priceMin`/`priceMax`, `condition` (`Brugt`/`Ny` or `used`/`new`), `sellerType` (`private`/`business`), `shippingOnly`, `buyNowOnly`, `location`, `category`, `sortBy`, `maxAgeDays`, `postedAfter`/`postedBefore`, `maxItems` (default 100), `maxPriceRatio` (deals, default 0.7), `enrichDetails`, and vehicles: `mobilityType` (`car`, `mc`, `boat`), `yearFrom`/`yearTo`, `mileageFrom`/`mileageTo`, `fuel`, `transmission`, `dealerSegment`. `location` and `category` names are resolved; unknown ones are named in status rather than silently ignored.

**Otomoto.pl Poland** — key inputs: `mode` (**default is `detail`; set `search` or `monitor` explicitly**), `make`, `model`, `location`, `priceMin`/`priceMax`, `yearFrom`/`yearTo`, `mileageMin`/`mileageMax`, `fuelType`, `gearbox`, `bodyType`, `category` (default `osobowe`; accepts `motorcycles`, etc.), `sellerType`, `sellerUuid`, `dealerVisibilityIds`, `startUrls`, `searches`, `maxItems` (default 100), `maxItemsPerSource`, `noAccident`, `originalOwner`, `registeredInPoland`, `verifiedOnly`, `invoiceIssuedOnly`, `hasVinOnly`, `excludeLeaseTransfers`, `includeNoPrice`, `onlyPriceDrops`, `priceDroppedOnly`, `durablePriceDropsOnly`, `minPriceDropPct`, `newWithinDays`, `bumpedWithinDays`, `listedWithinDays`, `onlyBelowMarket`, `priceRating`, `sort`, `query`, `output` (`rows` default; `report` aggregate by make/model/year/fuel/region), `alertWebhookUrl`. For compact vehicles, `search` is fast and cheap; `detail`/default enriches description, equipment, VIN/CEPiK history (slower and richer).

### Step 3: Estimate cost and caps

Live prices at the time of writing (free-plan rates; read live prices with `apify actors info` before a large batch; **no start fee** on any):

| Actor | Price | Examples | Billing notes |
|---|---|---|---|
| `redomic/mercari-sold-comps` | **$0.0025 per result** ($2.50/1,000 rows) in search/deals/detail/history | 100-row search = $0.25; comps/history = one result per keyword | Monitor bills only new/changed rows; removed/unchanged free; quiet run = $0 |
| `redomic/dba-scraper` | **$0.002 per result** ($2/1,000 listings) | 1,000 listings = $2.00 | Monitor bills only new/changed listings; unchanged and removed free; deals rows billed as results |
| `redomic/otomoto-scraper` | **$0.00075 per car** ($0.75/1,000 cars) in every mode | 100 cars in detail = $0.075; 1,000 = $0.75 | Monitor bills only new/changed cars; quiet day = $0; comparable-cohort lookups not charged |

Cost traps: `mode: "search"` with several `queries` on Mercari/DBA shares the run cap across keywords; Mercari/DBA default `maxItems` 100; Otomoto default 100 (detail mode opens offer pages and is slower, but per-car price is the same); `history` on Mercari stores state per keyword, so schedule it and avoid resetting; deals modes run both sold/asking legs but bill only delivered rows. Start with 10–30 rows to sample, then scale to the user's need. For a run over $5, confirm the cap; over $20, get explicit confirmation. Use `maxItems` and a hard `maxTotalChargeUsd` via API/MCP where available.

### Step 4: Run and read status

```bash
apify actors info "redomic/mercari-sold-comps" --input --json \
  --user-agent apify-awesome-skills/apify-resale-price-research 2>/dev/null

apify actors info "redomic/dba-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-resale-price-research 2>/dev/null

apify actors info "redomic/otomoto-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-resale-price-research 2>/dev/null
```

Examples:

```bash
apify actors call "redomic/mercari-sold-comps" \
  -i '{"mode":"comps","query":"camera","excludeKeywords":["case","cover","strap"],"itemCondition":["likeNew"]}' \
  --json \
  --user-agent apify-awesome-skills/apify-resale-price-research \
  2>/dev/null

apify actors call "redomic/dba-scraper" \
  -i '{"mode":"deals","query":"cykel","location":"København","maxPriceRatio":0.7,"maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-resale-price-research \
  2>/dev/null

apify actors call "redomic/otomoto-scraper" \
  -i '{"mode":"search","make":"BMW","model":"Seria 3","location":"warszawa","yearFrom":2018,"maxItems":20,"onlyBelowMarket":true}' \
  --json \
  --user-agent apify-awesome-skills/apify-resale-price-research \
  2>/dev/null
```

Read rows from `defaultDatasetId`:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-resale-price-research 2>/dev/null
```

Read the run key-value store `STATUS`/`SUMMARY` for per-input reasons, counts and receipts before reporting. For scheduled monitors, save the task; the first run is a baseline and later runs return only changes.

### Step 5: Deliver honestly

- Always state the currency (`JPY`, `DKK`, `PLN`) and whether the numbers are **sold/transaction evidence** (Mercari) or **asking prices/medians** (DBA, Otomoto). Never present an asking-price median as achieved sale price.
- Include the sample size behind any median: Mercari `soldCount`, `soldTotalFound`, `medianDaysToSale`; DBA `marketReport.n`/`nPriced`/`marketMedianPrice`/`marketP25`/`marketP75`/`fresh7d`; Otomoto `marketMedianPrice`/`priceVsMarketPct`/`marketOutlier`/`bargainEligible`.
- Note that prices exclude or include what the source publishes only: Mercari price is the listed JPY price, with `shippingPayer` separately; Otomoto may show `priceIsGross`/`netPrice`/`invoiceIssued`/`vatIncluded`; DBA price is asking price in DKK. Do not invent buyer fees/taxes/shipping unless returned.
- For condition-sensitive resale, filter Mercari by `itemCondition` (grades), DBA by `condition`, and say which grade(s) the median covers. Missing values stay empty; no invented prices.
- For comparable-market claims on Otomoto: medians require at least 5 comparable cars (same model, model year ±1, within 30,000 km); with fewer comparables the market columns stay empty. Otomoto cars 40%+ below median are marked `marketOutlier` and not `bargainEligible` — mention this so a "cheap" listing is not oversold.
- Monitor rows: report `changeType`, `changedFields`/`previousPrice`/`priceChange` where present; quiet run = no rows and no charge. First run baseline is not a change feed.

## Output fields (verified names)

**Mercari (`redomic/mercari-sold-comps`)**

- Item/search/detail rows: `id`, `url`, `title`, `priceAmount`, `priceCurrency`, `priceSanity`, `status`, `sellerId`, `condition`, `conditionId`, `categoryId`, `brand`, `brandId`, `shippingPayer`, `shippingPayerId`, `shippingMethodId`, `postedAt`, `updatedAt`, `thumbnailUrl`, `photoUrls`, `itemType`, `isAuction`, `auctionId`, `auctionBidCount`, `auctionCurrentBid`, `auctionStartPrice`, `auctionEndsAt`, `query`, `source`. Detail adds `description`, `sellerName`, `sellerRatingGood`, `sellerRatingNormal`, `sellerRatingBad`, `sellerSalesCount`, `sellerSince`, `shipsFrom`, `categoryPath`, `rootCategoryName`, `shippingMethod`, `shippingDuration`, `likes`, `commentCount`, `availability`, `isSold`, `soldAt`. Monitor adds `changeType`, `previousPrice`, `changedFields`.
- Comps rows: `query`, `soldCount`, `soldOutCount`, `tradingCount`, `minPriceJpy`, `avgPriceJpy`, `p25PriceJpy`, `medianPriceJpy`, `p75PriceJpy`, `maxPriceJpy`, `medianDaysToSale`, `soldTotalFound`, `activeTotalFound`, `sellThroughRate`, `asOf`, `itemConditionIds`, `itemConditionLabels`. History rows add `firstSeen` and `history` (dated points) and later `medianChangePct`/`soldCountChange`.
- Deals rows: `query`, `itemId`, `url`, `askingPriceJpy`, `soldMedianJpy`, `soldSampleCount`, `askingVsSoldPct`, `asOf`, `itemConditionIds`, `itemConditionLabels`.
- Status rows include sample size, median, `maxSoldRatio`, `priceThresholdJpy` and deals returned per keyword.

**DBA (`redomic/dba-scraper`)**

- Common/listing rows: `id`, `title`, `description`, `url`, `image`, `imageUrls`, `priceAmount`, `priceCurrency`, `availability`, `condition`, `conditionText`, `brand`, `category`, `categoryId`, `locationStreet`, `locationPostalCode`, `locationCity`, `locationCountry`, `latitude`, `longitude`, `sellerName`, `sellerVerified`, `sellerType`, `organisationName`, `tradeType`, `shippingAvailable`, `buyNow`, `postedAt`, `editedAt`, `adId`, `query`, `changeType`, `changes`, `lastSeen`, `firstSeen`, `daysTracked`, `priceHistory`, `lowestPrice`, `priceChangeCount`, `marketMedianPrice`, `marketP25`, `marketP75`, `priceVsMedian`. Vehicle mode adds `make`, `model`, `modelVariant`, `year`, `mileageKm`, `fuel`, `transmission`, `registrationClass`, `regno`, `chassisNumber`, `dealerSegment`, `bodyType`, `color`; `deals` adds median/price-vs-median/savings fields on each row; `marketReport` is written on STATUS/SUMMARY (`n`, `nPriced`, median/p25/p75/min/max, private/business splits, `fresh7d`, `asOf`).

**Otomoto (`redomic/otomoto-scraper`)**

- Rows: `id`, `url`, `title`, `priceAmount`, `priceCurrency`, `priceIsGross`, `make`, `model`, `version`, `year`, `mileageKm`, `fuelType`, `gearbox`, `engineCapacityCm3`, `enginePowerHp`, `bodyType`, `categoryCode`, `categoryName`, `city`, `region`, `sellerType`, `sellerId`, `sellerUuid`, `mainFeatures`, `attributes`, `createdAt`, `daysListed`, `firstSeen`, `daysTracked`, `previousPrice`, `priceChange`, `priceChangePct`, `marketMedianPrice`, `priceVsMarketPct`, `belowMarket`, `marketOutlier`, `bargainEligible`, `priceEvaluation`, `url`, `recordFingerprint`, `scrapedAt`. Monitor rows add `changeType` (`new`/`changed`/`removed`), `previousPrice`, `priceChange`, `priceChangePct`, `durablePriceDrop`, `priceHistory7d` where applicable. Detail adds `description`, `photos`, `equipment`, `equipmentGroups`, `details`, `vin`, `hasVin`, `firstRegistrationDate`, `numberOfOwners`, `verifiedCar`, `noAccident`, `serviceRecord`, `damaged`, `status`, `netPrice`, `priceIsNegotiable`, `sellerLogoUrl`, `spatialHash`, `firstSeenAt`, `daysToFirstList` and other published fields.

## Troubleshooting and honest limits

- **Mercari returns no sold items:** `statusFilter` defaults to `sold_out` (sold + in-trade) but if you chose `all`/`on_sale` you get live listings instead. Set `statusFilter: "sold_out"` (or `soldOnly: true`) for comps. A keyword with no matches or a blocked/dead item is named in `STATUS` and not charged; `priceSanity` values `missing_price`/`currency_mismatch`/`out_of_range`/`low_for_category` flag bad rows, use `onlySanePrices: true` to drop them.
- **Mercari `sold_at` is the last update time reported by the page, not necessarily the exact checkout timestamp; `medianDaysToSale` uses completed sales only. Prices are JPY; condition grades and Japanese titles matter — use `itemCondition`, `excludeKeywords` (e.g. case, cover, strap) and `categoryId`/`brandId` to avoid mixed medians.
- **DBA:** unknown `location` or `category` is reported in status instead of silently searching all Denmark/categories. A query with no priced listings gets no benchmark keys. Vehicle prices are DKK; mobility URLs are auto-detected. `deals` uses the observed median, not sold prices. Monitor removed/unchanged rows are free; first run baseline.
- **Otomoto:** proxy/reachability is checked before a run; if blocked/timed out the run fails with a clear reason rather than looking like a quiet day — retry later. If a requested `model` does not exist for that `make` in the chosen category, the Actor may return the whole make and says so in status. Medians need ≥5 comparables; fewer means empty market columns (not zero). `mode: "detail"` is the default — explicitly set `search` when you only need cards/cheap rows. Price drops need historical observations; first run records prices and may not show drops. `dealerVisibility` returns "not observed" only after two consecutive daily snapshots, never a claim of sale/removal.
- **All three:** rows/fields absent when the marketplace does not publish them — never inferred. No personal contact data from private sellers. Prices omit platform fees/tax/shipping unless a returned field states them; don't compare across currencies without explicit conversion.
