---
name: apify-property-price-research
description: "Search, compare and monitor property listings in Poland and Japan with two Apify Actors: Otodom.pl (sale and rent flats, houses, rooms, plots, commercial; filters for price, area, rooms, floor, build year, amenities, district, radius, market) and SUUMO (rentals, used/new condos, houses, land by prefecture with price, area, layout like 1LDK/2LDK, station walk minutes, management fees, deposit/key money and move-in cost). Returns flat rows with price, currency (PLN/JPY), price per m2, area, rooms/layout, location, agency, URL and monitor changeType. Use when the user asks for property prices, rents, price per m2, listings in Warsaw/Krakow/Tokyo/Osaka, Japanese floor plans explained, move-in costs, or new-listing and price-drop alerts. Pay per listing, monitor charges only new/changed listings, no start fee."
metadata:
  category: data-extraction
  keywords: "property prices, real estate, apartment listings, rent prices, otodom, poland property, warsaw flats, krakow rent, suumo, japan property, tokyo apartments, osaka rent, 1ldk, 2ldk, price per m2, property monitor, relocation, real estate investment"
author: Redomic
author_url: https://apify.com/redomic
---

# Property search and price research: Poland and Japan

Turn "find flats/rents in this city and compare prices" into the right country Actor, modes for search vs monitoring, and flat rows with price, price per m², area and location. Supports sale and rent in Poland (Otodom) and rents/sales in Japan (SUUMO).

Disclosure: the two routed Actors (`redomic/otodom-scraper`, `redomic/suumo-scraper`) are built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "Find 2–3 room flats for sale in Warsaw under 900,000 PLN with a balcony, max 20 results."
- "What do 1LDK rentals near Shinjuku cost per month, including management fee, deposit and key money?"
- "Compare price per m² of new vs resale flats in Kraków and Gdańsk."
- "Monitor these Warsaw and Kraków searches and tell me about new listings and price drops."

Out of scope (the boundary):

- "Other countries' property portals (Rightmove, Zillow, Idealista, etc.)." This skill only routes Otodom.pl (Poland) and SUUMO (Japan); use another Actor/skill for other markets.
- "Book a viewing, contact the landlord, or make an offer." These Actors only read public listings; they do not contact agents or transact.
- "Private individual contact data beyond what the site publishes." SUUMO can include the publicly listed agency name/phone only when `includeAgencyContacts` is on; no private owner details are invented.

## Actor routing

| User need | Actor ID | Market and best for | Tier |
|-----------|----------|---------------------|------|
| Poland sale/rent listings | `redomic/otodom-scraper` | Otodom.pl: flats/houses/rooms/plots/commercial; city/district/POI radius/polygon filters; primary vs secondary market; agency portfolios; price-drop monitor; PLN | community |
| Japan rent/sale listings | `redomic/suumo-scraper` | SUUMO: rentals, used/new condos, used houses, land by prefecture; layout, station walk, management fee, deposit/key money/move-in cost; JPY; Japanese layouts explained | community |
| Other property markets | see `apify-ecommerce` or other suited skill | Not this skill | community |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party). Pick by country/market: Poland/PLN → Otodom; Japan/JPY → SUUMO.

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
- [ ] Step 1: Pin country, city/area, sale vs rent and budget/unit
- [ ] Step 2: Build input (structured filters or URL); pick search or monitor
- [ ] Step 3: Estimate cost and set maxItems
- [ ] Step 4: Run and read dataset + STATUS/SUMMARY
- [ ] Step 5: Normalize (price per m2, rent vs sale, move-in costs) and deliver
```

### Step 1: Pin the basics

- Country/market: Poland (`Otodom`, PLN) or Japan (`SUUMO`, JPY).
- Deal/property type:
  - Otodom: `dealType` `sale` or `rent`; `propertyType` `flat`, `house`, `room`, `plot`, `commercial`, `garage`, `hall`; `market` `PRIMARY` (new) or `SECONDARY` (resale) or empty for all.
  - SUUMO: `propertyCategory` `rent` (default), `used_condo`, `new_condo`, `used_house`, `land`; use `prefecture` (name or code) or paste a SUUMO search/listing URL in `startUrls`.
- Clarify whether rent or sale budget is monthly rent vs total sale price; the two are not comparable. Record currency (PLN/JPY) and whether fees/deposit/key money are included.

### Step 2: Build input

**Otodom key inputs:** `mode` (`search` default, `monitor`), `location` (city or Otodom path, or `locations` array of place names), `startUrls`, `dealType`, `propertyType`, `priceMin`/`priceMax` (PLN), `maxItems` (default 100), `areaMin`/`areaMax`, `pricePerM2Min`/`pricePerM2Max`, `roomsMin`/`roomsMax`, `floorMin`/`floorMax`, `buildYearMin`/`buildYearMax`, `amenities`, `market`, `advertiserType` (`all`/`private`/`agency`/`developer`), `postedWithinDays`, `sortBy`, `lat`/`lng`/`radiusKm`, `polygon`, `districts`, `droppedOnly` (monitor: price drops only), `includeNoPrice`, `includeDevelopments`, `agencyPortfolio`, `fetchDetails` (default **true**: adds GPS/build year/floors/monthly charges/heating/building details/photos; turn off for faster lighter rows), `includeRaw`.

**SUUMO key inputs:** `mode` (`search` default, `monitor`), `prefecture` (e.g. `tokyo`, `osaka`, `kyoto` or 2-digit code), `propertyCategory`, `startUrls` (SUUMO rental/sale/listing URLs), `maxItems` (default 100), `minPriceYen`/`maxPriceYen`, `minPricePerM2`/`maxPricePerM2`, `minAreaM2`/`maxAreaM2`, `maxWalkMinutes`, `minBuiltYear`/`maxBuiltYear`, `minLayoutRooms`/`maxLayoutRooms`, `layoutType` (`K`, `DK`, `LDK`, `R`, `ワンルーム`), `layoutContains`, `filters` (native SUUMO params), `fetchDetails` (default false; adds structure, floors, direction, parking, move-in date, published/next update dates, gallery), `includeAgencyContacts` (agency name/phone, slower), `resumeCursor`, `monitorStateKey`.

For "Japanese layouts" questions, use SUUMO's real fields: `layout` (e.g. `1LDK`), `layoutRooms`, `layoutType`, and the README's explanation. In short: `R` = one room; `1K` = one room + kitchen area; `DK/LDK` = dining/kitchen (LDK = living+dining+kitchen); the number is the count of main rooms (e.g. `2LDK` = two rooms plus living/dining/kitchen). Don't guess from the title; use returned `layout`/`layoutRooms`/`layoutType` and explain the term to non-Japanese users.

### Step 3: Estimate cost and caps

Live prices at the time of writing (free-plan rates; confirm with `apify actors info`; **no start fee**):

| Actor | Price | Examples | Billing notes |
|---|---|---|---|
| `redomic/otodom-scraper` | **$1.20 per 1,000 listings** ($0.0012) | 100 listings = $0.12 | Monitor bills only new and changed listings; quiet day = $0; `agencyPortfolio`/development rows follow listing prices |
| `redomic/suumo-scraper` | **$3 per 1,000 listings** ($0.003) | 100 listings = $0.30 | Monitor bills only new and changed listings; quiet day = $0; SUUMO uses residential proxy by default (included in price) |

Start with `maxItems: 10–20` to validate the city/filters, then raise to the user's need. State the cap and price before batches above a few hundred rows. If estimated cost exceeds about $5, confirm; above $20 get explicit confirmation. `fetchDetails`/`includeAgencyContacts` add requests/time (not necessarily listing count) — check status/runtime and use only when needed.

### Step 4: Run and read results

```bash
apify actors info "redomic/otodom-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-property-price-research 2>/dev/null

apify actors info "redomic/suumo-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-property-price-research 2>/dev/null
```

Examples:

```bash
apify actors call "redomic/otodom-scraper" \
  -i '{"location":"warszawa","dealType":"sale","propertyType":"flat","priceMax":900000,"roomsMin":2,"roomsMax":3,"maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-property-price-research \
  2>/dev/null

apify actors call "redomic/suumo-scraper" \
  -i '{"prefecture":"tokyo","propertyCategory":"rent","maxWalkMinutes":10,"layoutType":"LDK","maxPriceYen":250000,"maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-property-price-research \
  2>/dev/null
```

Read rows from `defaultDatasetId`:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-property-price-research 2>/dev/null
```

Read `STATUS` and `SUMMARY` in the run's key-value store before delivering: both Actors keep per-source status and run summaries there (not in the dataset). For monitor schedules, save the task and use a distinct `monitorStateKey` on SUUMO per search; a quiet day returns no rows and costs nothing.

### Step 5: Normalize and deliver

- State the currency and deal type. Convert/compare only like-for-like: sale price vs sale price, monthly rent vs monthly rent. Do not average PLN and JPY together.
- Compare value with `pricePerM2` (Otodom computed even for rent when missing; SUUMO also has `pricePerTsubo`, 1 tsubo ≈ 3.31 m²). Show area in m² and rooms/layout.
- For Japanese rentals, show the full cost picture when relevant: monthly rent (`priceAmount`), `managementFeeAmount`, `monthlyTotalJpy`, `depositAmount`/`depositMonths`, `keyMoneyAmount`/`keyMoneyMonths`, `moveInCostJpy`; don't quote only rent as the total move-in cost. For Polish rentals, mention `priceAmount` monthly plus `monthlyCharges`/`deposit` when returned.
- Mention `daysOnMarket` (Otodom) or `publishedAt`/`nextUpdateDue` (SUUMO with `fetchDetails`) and `asOf`/`scrapedAt` so the user knows how fresh the listing is.
- For monitoring: report baseline vs changes (`changeType`, `changedFields`, `previousPriceAmount`, `priceDirection`, `priceChangePct` on Otodom; `priceHistory`/`priceDelta` on SUUMO). First run is a baseline; removed/changed listings may omit some fields. Filter to price drops with Otodom `droppedOnly: true` where requested.
- Mention when a returned listing is promoted (`isPromoted`/`isPremium`/`isExclusiveOffer` on Otodom) or a development (`propertyType: "development"` only when `includeDevelopments` is on), so ad placements aren't confused with market rankings.

## Output fields (verified names)

**Otodom (`redomic/otodom-scraper`):** `id`, `url`, `title`, `dealType`, `propertyType`, `market`, `priceAmount`, `priceCurrency` (`PLN`), `priceOnRequest`, `priceFormatted`, `pricePerM2`, `pricePerM2Formatted`, `areaM2`, `plotArea`, `rooms`, `floor`, `totalFloors`, `buildYear`, `daysOnMarket`, `asOf`, `monthlyCharges`, `rentPrice`, `deposit`, `heating`, `buildingType`, `buildingMaterial`, `windowsType`, `ownership`, `constructionStatus`, `condition`, `elevator`, `energyCertificate`, `availableFrom`, `features`, `amenities`, `media`, `parkingType`, `isPromoted`, `isExclusiveOffer`, `isPremium`, `region`, `province`, `county`, `city`, `district`, `subdistrict`, `displayAddress`, `developmentTitle`, `developmentUrl`, `street`, `lat`, `lng`, `advertiserType`, `agencyName`, `agencyId`, `agencyUrl`, `agencyLicenseNumber`, `description`. Monitor rows add `previousPriceAmount`, `priceDirection`, `priceChangePct`, `changedFields`. `agencyPortfolio` returns one row per agency/developer with counts, median price per m² and listing links. `includeDevelopments` adds rows with `propertyType: "development"`, unit count, starting price/m², area/rooms ranges, delivery quarter and build state.

**SUUMO (`redomic/suumo-scraper`):** `id`, `url`, `title`, `listingType`, `propertyType`, `address`, `station`, `stationAccess`, `stations`, `walkMinutes`, `priceAmount`, `priceCurrency` (`JPY`), `managementFeeAmount`, `monthlyTotalJpy`, `depositAmount`, `depositMonths`, `keyMoneyAmount`, `keyMoneyMonths`, `moveInCostJpy`, `layout`, `layoutRooms`, `layoutType`, `areaM2`, `pricePerM2`, `pricePerTsubo`, `floor`, `builtYear`, `structure`, `thumbnailUrl`, `images`, `agencyName`, `agencyPhone`, `amenities`, `publishedAt`, `nextUpdateDue` (with `fetchDetails`), `zoning` (detail-enriched sale/land), `scrapedAt`. Rows from a single property URL also carry `contractTerm`/`transactionType` when shown. Monitor rows add `changeType`, `previousPriceAmount`, `priceDelta`, `priceHistory` (oldest first with `observedAt`), `observationCount`, `daysTracked`.

## Troubleshooting and honest limits

- **Unknown/unsupported location:** Otodom resolves named `locations`; a name it does not know does not stop the run — it searches the `location` fallback (all of Poland by default) and names the skipped place in status. Check the status and tell the user if a district/city was skipped instead of presenting widened results as that place. SUUMO: validate prefecture names/codes or paste a real SUUMO search URL; status/summary records explain per-source outcomes.
- **Empty or partial results:** check `STATUS`/`SUMMARY` (not in the dataset) for per-source reasons. SUUMO may stop at a time/page limit and still return rows; `resumeCursor` lets you continue from the next unprocessed page instead of starting over. Otodom with a very narrow filter can legitimately return zero rows — loosen price/area/rooms/amenities or raise `maxItems`.
- **Hidden prices:** Otodom sellers can hide asking price; rows carry `priceOnRequest: true` and `priceAmount: null` only if `includeNoPrice: true` (otherwise dropped). Don't treat null as zero or estimate a price.
- **SUUMO blocking/proxy:** SUUMO often blocks data-centre traffic; the Actor uses residential proxy by default (cost included) and reports per-source status. If a run returns nothing, check status/summary before retrying; don't hammer the site.
- **Layouts/units:** SUUMO layouts and Japanese units are explained in the Actor README (`1LDK`, `2LDK`, tsubo = ~3.31 m²). `layoutContains`/`layoutType` filter the site's own fields; do not assume a title mentioning "2LDK" is encoded the same way. Otodom `pricePerM2` is computed for rentals from price and area even when the card omits it.
- **Monitor limits:** state is keyed to the input/source (use `monitorStateKey` on SUUMO for separate searches). The first monitor run records the baseline; later runs return only new/changed/removed listings. Price history/`daysOnMarket`/`priceHistory` only grows from observed runs and cannot be backfilled. A quiet day is a successful 0-row run and costs nothing.
- **Scope:** this skill covers public property listings in Poland and Japan only; it does not contact agents, schedule viewings or transact.
