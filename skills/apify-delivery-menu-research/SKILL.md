---
name: apify-delivery-menu-research
description: "Research restaurants, menus and prices across food-delivery apps with four Apify Actors: Talabat (UAE, Saudi Arabia, Kuwait, Qatar, Bahrain, Oman, Egypt, Jordan), Wolt (Finland, Germany, Poland and other Wolt cities), Foodpanda (Singapore, Malaysia, Philippines, Hong Kong, Taiwan, Pakistan, Bangladesh, Cambodia, Myanmar, Laos) and Swiggy (India). Search restaurants, read full menus with prices and options, compare delivery fees, or monitor new/changed/removed venues and dishes on a schedule. Returns flat rows with rowType, name, city, currency, rating, delivery fee/time, menu section, price, old price, choices, changeType and URL. Use when the user asks for restaurant or menu prices in these markets, delivery-fee comparisons, basket prices, competitor menu monitoring, or new restaurant/price-drop feeds. Pay per delivered row, monitor charges only changes, no start fee."
metadata:
  category: data-extraction
  keywords: "food delivery, restaurant menu, menu prices, delivery fees, talabat, wolt, foodpanda, swiggy, menu monitor, price comparison, ghost kitchen, restaurant data, qsr pricing, uae restaurants, india restaurants, europe delivery"
author: Redomic
author_url: https://apify.com/redomic
---

# Restaurant and menu research across delivery apps

Turn "compare menus/prices on delivery apps" into the right Actor for the market, with modes for restaurant discovery, dish-level menus, baskets and scheduled change monitoring. Each Actor returns flat rows and records per-input `STATUS` in the run's key-value store, never in the dataset.

Disclosure: the four routed Actors (`redomic/talabat-scraper`, `redomic/wolt-restaurant-scraper`, `redomic/foodpanda-scraper`, `redomic/swiggy-scraper`) are built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "Compare pizza delivery fees and margherita prices in Abu Hail, Dubai."
- "What chicken rice dishes cost under S$15 on Foodpanda in Singapore?"
- "Watch these 10 Helsinki restaurants on Wolt and tell me when menu prices change."
- "Compare Burger King outlet menus and prices across Bangalore and Mumbai on Swiggy."

Out of scope (the boundary):

- "Order food or book a table for me." These Actors only read public menus/restaurants; they do not place orders or use accounts.
- "Private offers, customer reviews with personal data, or phone/email lists." Only publicly published restaurant/menu data is returned; no personal customer data or hidden pricing.
- Markets outside the four listed platforms/countries: use the platform that serves that country, or a general web scraper; Grocery/errand apps outside these Actors are not covered.

## Actor routing

| User need | Actor ID | Markets / best for | Tier |
|-----------|----------|--------------------|------|
| Talabat | `redomic/talabat-scraper` | UAE, Saudi Arabia, Kuwait, Qatar, Bahrain, Oman, Egypt, Jordan (+ Iraq via links); area delivery terms, menus, baskets, watchlist, flags | community |
| Wolt | `redomic/wolt-restaurant-scraper` | Wolt cities globally (city slugs e.g. helsinki, berlin, warsaw, vienna; optional ISO country); venue search, city grid, menu mode, grocery catalogs | community |
| Foodpanda | `redomic/foodpanda-scraper` | Singapore, Malaysia, Philippines, Hong Kong, Taiwan, Pakistan, Bangladesh, Cambodia, Myanmar, Laos; vendors, dish menus, dish watchlist, venue recovery | community |
| Swiggy | `redomic/swiggy-scraper` | India; restaurant search/browse, menus, monitor, brand-outlet rollup | community |
| Grocery/retail platforms or general multi-country restaurant aggregators | see `apify-ecommerce` or another suitable skill | Not the same delivery-menu use case | community |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party). Pick by country/market first, then by mode:

- Delivery-area comparison (fees, minimum order, ETA, branch menus) → Talabat `area`.
- Keyword/dish search across venues → Talabat `search`, Wolt `search`/`menu`, Foodpanda `search`/`detail`, Swiggy `search`.
- Full menu of named venues → Talabat `menu`/`detail`, Wolt `detail`/`menu`, Foodpanda `detail`, Swiggy `detail`.
- Price/change monitoring on a schedule → `monitor` (venues/restaurants) or Talabat `watchlist` / Foodpanda `dishMonitor` (dish-level, free watchlists). Wolt `menu`/`monitor` charges only new/changed rows.
- Chain-wide comparison → Swiggy `brandOutlets` or Talabat `flags` / `basketPrice`.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)
- No platform accounts/cookies are needed; all Actors read public pages. Swiggy uses Apify datacenter proxy by default and may need residential if blocked.

## Workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Pin market, city/area, platform and mode
- [ ] Step 2: Build input (units, currency, caps, language)
- [ ] Step 3: Estimate cost and cap maxItems / menu reads
- [ ] Step 4: Run, read STATUS/SUMMARY, fetch dataset
- [ ] Step 5: Normalize currencies and deliver comparison/change table
```

### Step 1: Pin market, place and mode

- Ask for country/city (and area or lat/lng when delivery fees matter). Talabat uses `country` tokens (`uae`, `ksa`, `kuwait`, `qatar`, `bahrain`, `oman`, `egypt`, `jordan`) plus `areas`/`areaIds`; Wolt uses `city` slugs plus optional `country`; Foodpanda uses `country` codes (`sg`, `my`, `ph`, `hk`, `tw`, `pk`, `bd`, `kh`, `mm`, `la`) plus `location`/lat-lng; Swiggy uses `location`/`cities` + `query`.
- Choose mode per prompt: discovery (`search`/`area`/`browse`), menus (`menu`/`detail`/`includeMenu`), or monitoring (`monitor`, `watchlist`, `dishMonitor`, `brandOutlets`).
- Record what a "row" means for the chosen mode: venue/restaurant row vs dish/menu-item row; don't mix them in one comparison table.

### Step 2: Build input per Actor

**Talabat** — key inputs: `mode` (`search`, `area`, `menu`, `detail`, `monitor`, `watchlist`, `basketPrice`, `flags`, `newRestaurants`, `darkWindowSLA`), `country`, `areas`/`areaIds`, `query`/`queries`, `restaurants`, `maxItems` (default 10), `maxPagesPerArea`, `includeMenus` (default true in area mode), `nestedMenu`, `includeChoices`, `menuItemQuery`, `basketItems`, `watchlistIds`, `minRating`, `openNow`, `freeDelivery`, `maxDeliveryFee`, `maxDeliveryTimeMinutes`, `cuisines`, `vendorType`, `includeArabic`, `includeReviews`, `includeMerchantLeads`. Talabat Mart/grocery links work in menu mode and return product rows.

**Wolt** — key inputs: `mode` (`search` default, `city`, `detail`, `menu`, `monitor`), `city` (comma-separated allowed), `query`/`queries`, `venueSlug`, `country`, `lat`/`lon`, `maxItems` (default 300 via API; UI prefill 30), `maxVenues` (default 10, up to 250), `maxMenuItems` (default 50, up to 500), `minRating` (0–10 scale), `minRatingCount`, `maxPriceRange` (1–4), `onlineOnly`, `itemQuery`, `expandCatalogs` (for grocery stores), `gridSpacingKm`, `language`.

**Foodpanda** — key inputs: `mode` (`search`, `detail`, `monitor`, `dishMonitor`, `recoverySLA`), `country`, `location` or `latitude`/`longitude`, `vendors` (vendor codes for detail), `search` (vendor keyword in search; dish watch keyword in detail/dishMonitor), `cuisine`, `maxItems` (default 20), `minRating`, `freeDelivery`, `maxDeliveryFee`, `maxDeliveryTimeMinutes`, `openNow`, `hasDiscount`, `includeNonFood`, `language` (`auto`, `en`, `local`, `both`), `localLanguage`. Note: `dishMonitor` and `recoverySLA` are free watchlists and the first run saves a baseline with no rows.

**Swiggy** — key inputs: `mode` (`search`, `browse`, `detail`, `monitor`, `brandOutlets`), `location` or `lat`/`lng`, `cities`/`queries` baskets, `query`, `restaurantIds` (detail), `brandName`/`brandId` (brandOutlets), `includeMenu` (search/browse), `maxItems` (default 20; max 500 restaurants in search/browse/monitor; menu rows per restaurant in detail), `minRating`, `maxCostForTwo`, `maxDeliveryTimeMinutes`, `vegOnly`, `openNow`, `sortBy`.

### Step 3: Estimate cost and set caps

Live prices at the time of writing (free-plan rates; confirm with `apify actors info` before a big run). **No start fee** on any of these:

| Actor | Price | Examples | Billing notes |
|---|---|---|---|
| `redomic/talabat-scraper` | $1 per 1,000 restaurant rows and $1 per 1,000 complete menus now; **$4 per 1,000 each from 13 January 2027** | 5 restaurants = $0.005 now / $0.02 new; 100 restaurants with all menus = $0.20 now / about $0.80 new | Monitor bills only new/changed restaurants; `newRestaurants` only newly seen; `watchlist`/`basketPrice` charge only moved items; `darkWindowSLA` adds no result charge |
| `redomic/wolt-restaurant-scraper` | $2 per 1,000 rows | 100 venues = $0.20; 300 menu items = $0.60 | `menu`/`monitor` bill only new/changed rows; removed rows reported but not charged |
| `redomic/foodpanda-scraper` | $2.50 per 1,000 rows | 20 vendors = about $0.05 | `dishMonitor` and `recoverySLA` are free watchlists; quiet monitor runs return no rows and no charge |
| `redomic/swiggy-scraper` | $1 per 1,000 result rows | 100 restaurants = $0.10 | Monitor bills only new/changed rows; `brandOutlets` first run free, later only new/changed outlets; closed/receipt free |

Cost traps: `includeMenus`/`menu`/`detail` multiplies rows (one row per dish, though Talabat menu events are per menu, not per dish); Wolt `maxVenues × maxMenuItems` can read many dishes; `maxItems` caps delivered rows, but check menu-related caps too (`maxMenuItems`, `maxVenues`, `maxPagesPerArea`). Start with a small `maxItems` (10–20) for a sample, show the user the cost, then widen. If a run is likely over $5, state the cap and estimate; get confirmation over $20.

### Step 4: Run, read status, fetch dataset

```bash
apify actors info "redomic/talabat-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-delivery-menu-research 2>/dev/null

apify actors info "redomic/wolt-restaurant-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-delivery-menu-research 2>/dev/null

apify actors info "redomic/foodpanda-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-delivery-menu-research 2>/dev/null

apify actors info "redomic/swiggy-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-delivery-menu-research 2>/dev/null
```

Examples (start small; replace query/location with the user's):

```bash
apify actors call "redomic/talabat-scraper" \
  -i '{"mode":"area","country":"uae","areas":["https://www.talabat.com/uae/restaurants/1169/abu-hail"],"includeMenus":true,"maxItems":5,"menuItemQuery":"margherita"}' \
  --json \
  --user-agent apify-awesome-skills/apify-delivery-menu-research \
  2>/dev/null

apify actors call "redomic/wolt-restaurant-scraper" \
  -i '{"mode":"menu","city":"helsinki","country":"FI","queries":["pizza"],"maxVenues":3,"maxMenuItems":20,"language":"en"}' \
  --json \
  --user-agent apify-awesome-skills/apify-delivery-menu-research \
  2>/dev/null

apify actors call "redomic/foodpanda-scraper" \
  -i '{"mode":"search","country":"sg","location":"Singapore","search":"prata","maxItems":10}' \
  --json \
  --user-agent apify-awesome-skills/apify-delivery-menu-research \
  2>/dev/null

apify actors call "redomic/swiggy-scraper" \
  -i '{"mode":"search","query":"biryani","location":"Bangalore","maxItems":10}' \
  --json \
  --user-agent apify-awesome-skills/apify-delivery-menu-research \
  2>/dev/null
```

Read the dataset:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-delivery-menu-research 2>/dev/null
```

Read the run's key-value store `STATUS` / `SUMMARY` for per-input rows, reasons, partial/area coverage and receipts before reporting. Datasets contain result rows only; status rows never enter the dataset and are never billed.

### Step 5: Validate and deliver

- Report currency for every price (`currency` field) and never sum or average prices across different currencies. If comparing markets, show each in its own currency and label any conversion separately.
- State the mode/unit: `restaurant`/`venue` rows vs `dish`/`menuItem` rows. For dish prices with options, use `fromPrice` (Talabat) / `priceMin`/`priceMax` (Swiggy variants) or list option surcharges rather than treating the base price as final; say whether delivery fee, minimum order or discounts are included.
- Note that search rankings and promoted placements are platform results, not exhaustive market coverage: Talabat `isSponsored`/`isPaidPlacement` flags are present, Wolt/Foodpanda may include featured/promoted venues. Report filters and caps used so the user knows the sample size.
- For scheduled monitoring: explain baseline vs delta; a quiet run with no rows is healthy. Use `new`/`changed`/`removed` `changeType` and `changedFields`/`previousPriceAmount` where documented. Keep the same input/state between runs.

## Output fields (verified names by Actor/mode)

**Talabat** (row types `restaurant`, `dish`, `chain`, `basketPrice`; fields vary by mode): `rowType`, `id`, `name`, `country`, `url`, `cuisines`, `rating`, `ratingCount`, `deliveryFee`, `deliveryTimeMinutes`, `minimumOrder`, `isOpen`, `promotion`, `talabatPro`, `isSponsored`, `isPaidPlacement`, `areas`/zone fields; with menus: nested `menu` with `itemCount`, `dishes` (`itemName`/`name`, `section`, `price`, `oldPrice`, `discountPercent`, `currency`, `fromPrice`, `choices`/`choiceGroups`, `hasChoices`, `inStock`); menu mode flat dish rows with `name`, `section`, `price`, `currency`, `oldPrice`, `description`; monitor rows add `changeType`, `firstSeen`, `daysTracked`, `priceChange`, `priceChangePct`; `watchlist` dishes carry `firstSeen`, `daysTracked`, `priceChange`, `priceChangePct`; `basketPrice` rows carry cheapest item matches, `deliveryFee`, `menuSubtotal`, `menuPlusDeliveryFee`, `minimumOrderShortfall`, `currency`. See the Actor README for the Full details view.

**Wolt** (row types `venue`, `menuItem`): venue rows: `rowType`, `id`, `url`, `name`, `slug`, `city`, `country`, `address`, `latitude`, `longitude`, `currency`, `priceRange`, `ratingScore`, `ratingStars`, `ratingCount`, `estimateMinMin`, `estimateMaxMin`, `estimateMinutes`, `online`, `productLine`, `menuPreviewCount`, `menuPreviewAvailable`, `previewMinPriceAmount`, `previewMaxPriceAmount`, `query`, `scrapedAt`; menu/detail rows: `rowType` (`menuItem`), `itemId`, `name`, `categoryName`, `priceAmount`, `originalPriceAmount`, `lowestPriceAmount`, `unitPriceAmount`, `unitPriceUnit`, `barcodeGtin`, `vatPercentage`, `dietaryPreferences`, `available`, `optionGroups`, `menuItemCount`, `menuComplete`, `merchantName`, `merchantBusinessId`, `language`, `isAutotranslated`, `scrapedAt`; monitor rows add `changeType` (`new`/`changed`/`removed`), `changedFields`, `previousValues`, `previousPriceAmount`, `firstSeenAt`, `lastSeenAt`, `daysTracked`.

**Foodpanda** (row types `restaurant`, `dish`, `venueSLA`): search rows: `rowType`, `id`, `vendorCode`, `name`, `address`, `city`, `country`, `currency`, `latitude`, `longitude`, `distanceKm`, `rating`, `reviewCount`, `cuisines`, `cuisineCount`, `minimumOrderAmount`, `minimumDeliveryFee`, `minimumDeliveryTime`, `isFeatured`, `vertical`, `url`, `query`; dish rows: `rowType`, `vendorCode`, `vendorName`, `name`, `variationName`, `description`, `section`, `price`, `priceBeforeDiscount`, `isSoldOut`, `openingHours`, `firstSeen`, `previousPrice`, `priceChange`, `priceChangePct`, `daysTracked`, `currency`; monitor rows add `changeType` (`new`/`changed`/`removed`); dishMonitor rows add `changeType`, `priceBefore`, `priceAfter`, `priceChangePct`, `asOf`, `historyCeilingDays`; recoverySLA rows are `rowType: "venueSLA"` with `currentlyDark`, `darkStart`, `darkEnd`, `darkDurationHours`, `recovered`, `recoveryHours`.

**Swiggy** (row types `restaurant`, menu item, `brandOutlet`, `receipt`): restaurant rows: `rowType`, `id`, `name`, `url`, `query`, `cuisines`, `rating`, `ratingCount`, `googleRating`, `googleRatingCount`, `costForTwo`, `costForTwoText`, `deliveryTimeMinutes`, `distanceKm`, `slaString`, `areaName`, `locality`, `city`, `isOpen`, `veg`, `discountText`, `sourceQuery`, `sourceCity`, `scrapedAt`; menu rows: `rowType`, `id`, `restaurantId`, `restaurantName`, `itemId`, `itemName`, `category`, `section`, `description`, `priceAmount`, `priceCurrency`, `defaultPriceAmount`, `isVeg`, `inStock`, `variantCount`, `variantNames`, `variantPrices`, `priceMin`, `priceMax`, `addonCount`, `addonNames`, `url`, `scrapedAt`; monitor adds `changeType` (`new`/`changed`/`removed`), `changedFields`, `previousValues`, `previousPriceAmount`; `brandOutlets` rows add `brandId`, `brandName`, `menuPriceMin`, `menuPriceMax`, `menuItemCount`, `offers`, later `changeType` (`new`/`changed`/`closed`); every brandOutlets run ends with a free `receipt` row.

## Troubleshooting and honest limits

- **Empty result / no rows:** a keyword with no match, unmatched city/area, closed venue or unreadable menu returns `STATUS` with an `empty`/`partial`/`failed` reason and no charge. Check the status first; do not retry the same input blindly. Wolt returns named reasons for unknown cities, blocked requests and unmatched searches — leave `query` empty for the full city listing. Talabat: a pasted restaurant slug/link no longer listed ends `empty` with an unmatched-slug reason; a city run stopped by the time limit reports `areas` read/unread/skipped. Swiggy: if the listing ends before `maxItems`, `STATUS` says `partial` and how many unique restaurants it found; if Swiggy blocks/refuses requests the run fails with a clear status — retry or switch to residential proxy.
- **Foodpanda `dishMonitor` returns nothing on the first run:** this is by design; the first run saves the baseline and costs nothing. Run it again on a schedule to get new/repriced/removed dishes. `recoverySLA` also saves a baseline and returns baseline rows on the first run. Dish price history starts on first observation; deltas are null until a second run.
- **Wolt grocery store returns no menu:** Wolt Market/large grocery catalogues live on category pages; turn on `expandCatalogs` for detail/menu runs. Otherwise the run status names the skipped store. `menuComplete: false` means `maxMenuItems` cut the catalogue; `menuItemCount` tells the full size.
- **Missing prices/fields:** platforms leave some prices, ratings or descriptions blank (or choices make the displayed price vary). Do not infer a price; use `fromPrice`/variant fields and report currency. Talabat dishes with choice-dependent price leave base price unset until `includeChoices` (default true) reads the option tree.
- **Talabat disclaimers:** delivery platforms show sponsored/paid placement; use `isSponsored`/`isPaidPlacement` to separate ads. Talabat basket `menuPlusDeliveryFee` excludes tax/service fee because Talabat publishes neither on those pages — state this, don't treat it as final checkout total.
- **Wolt ratings are 0–10** (`ratingScore`), not 0–5; Swiggy/Talabat/Foodpanda use their own scales. Swiggy `costForTwo` is INR; Talabat/Foodpanda/Wolt use local currency per market. Don't compare scales/currencies without conversion and normalisation.
- **Language/localisation:** use `language`/`includeArabic`/`localLanguage` deliberately; translated names may differ across runs. `isAutotranslated` (Wolt) marks machine-translated menu text.
