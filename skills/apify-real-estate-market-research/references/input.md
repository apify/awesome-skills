# Input: batscrape/realtor-scraper

Input schema (build 0.0.11) checked on 2026-12-10. If a field is rejected, fetch the live schema with
`apify actors info batscrape/realtor-scraper --input --json --user-agent apify-awesome-skills/apify-real-estate-market-research 2>/dev/null`,
or, without a token, read `data.inputSchema` from
`curl -s -A apify-awesome-skills/apify-real-estate-market-research https://api.apify.com/v2/actors/batscrape~realtor-scraper/builds/default`.

The schema marks no field as required, but a run needs at least one location or start URL.

| Field | Type | Applies to | Meaning |
|---|---|---|---|
| `locations` | string[] | search | Places, one per entry: a city (`"Austin, TX"`), a 5-digit ZIP code (`"78701"`), a neighborhood, or a county (`"Travis County, TX"`). Each one is searched on its own. The form pre-fills `["Austin, TX"]`. |
| `startUrls` | `{ "url": "…" }`[] | URLs | Realtor.com URLs. Search pages (`/realestateandhomes-search/…`, `/rentals/…`, `/apartments/…`, `/show-recently-sold`) keep their own mode and filters. A property page (`/realestateandhomes-detail/…`) returns that one property. |
| `mode` | string: `BUY`, `RENT` or `SOLD` | `locations` | For sale (the default), for rent, or recently sold. Search URLs use the mode in the URL. |
| `maxResultsPerQuery` | integer, 0–10,000 | each location or search URL | The cap per search. `0` fetches all available results, and Realtor.com shows at most 10,000 per search. The schema sets no default (the form pre-fills 100), so always send it. It is a ceiling, not a target. |
| `maxItems` | integer ≥ 0 | whole run | The overall cap across all locations and URLs. `0` or empty means unlimited, so always set it. The form pre-fills 1,000. |
| `includeDetails` | boolean, default `true` | every item | `true`: the full property record, with the description, all photos, price and sale history, tax history, schools, agents, HOA fee, estimates, and flood and noise data. `false`: a lighter summary with the price, beds, baths, size, address and up to 3 photos. Same price either way. |
| `includeFloorplans` | boolean, default `false` | full records | Adds floor plans. Only community rentals (apartment buildings) have them. |
| `type` | string[] | filter | Property types; empty means all: `single-family-home`, `multi-family-home`, `condo`, `condop`, `coop`, `townhome`, `apartments`, `mfd-mobile-home`, `farms-ranches`, `land`. |
| `sort` | string | filter | Result order; see the table below. Empty keeps Realtor.com's default order. |
| `minPrice`, `maxPrice` | integer ≥ 0, USD | filter | The price range. In `RENT` mode it is the monthly rent; in `SOLD` mode it filters on the listing price. |
| `minBed`, `maxBed` | integer ≥ 0 | filter | The bedroom range. `minBed: 0` includes studios. |
| `minBath`, `maxBath` | integer ≥ 0 | filter | The bathroom range. |
| `minSqft`, `maxSqft` | integer ≥ 0 | filter | Interior size in square feet. |
| `minLotSqft`, `maxLotSqft` | integer ≥ 0 | filter | Lot size in square feet; 1 acre is 43,560 sqft. |
| `minYearBuilt`, `maxYearBuilt` | integer, 1500–2100 | filter | Year built, shown in the form as "Built after" and "Built before". |
| `keyword` | string | filter | Only listings whose text contains it, such as `pool` or `waterfront`. |
| `radius` | integer, 0–50 | filter | Widens the search to this many miles around the location. |
| `daysOnMarket` | integer ≥ 1 | filter | Only listings added to Realtor.com within this many days. |
| `tags` | string[] | filter | Amenities a listing must all have: `garage-1-or-more`, `garage-2-or-more`, `garage-3-or-more`, `swimming-pool`, `spa-or-hot-tub`, `horse-facilities`. |
| `includePending` | boolean, default `true` | filter | `false` hides listings that are already pending or contingent. |
| `soldWithin` | string, default `"6"` | `SOLD` mode | How many months back to look for sales: `"1"`, `"3"`, `"6"`, `"12"`, `"24"` or `"36"`. Send a string, not a number. |
| `customMapFunction` | string (JavaScript) | every item | An optional `(object) => object` that reshapes or enriches each item. It must return an item for every item. Never use it to filter: the input form warns that accounts doing so may be banned. |

Filters apply to every location, and on top of the filters already in a search URL. Leave a filter
out to skip it.

`sort` values by mode. A value that doesn't fit the mode is ignored, and the run log says so.

| Mode | Values |
|---|---|
| `BUY` | `relevant`, `newest`, `newest-built`, `luxury`, `affordable`, `highest-price`, `lowest-price`, `open-house-date`, `recently-reduced`, `largest-sqft`, `lot-size`, `photo-count` |
| `RENT` | `best-match`, `recently-added`, `newest-built`, `luxury`, `affordable`, `highest-price`, `lowest-price` |
| `SOLD` | `sold-date`, `newest-built`, `luxury`, `affordable`, `highest-price`, `lowest-price`, `largest-sqft`, `lot-size`, `photo-count` |

## How a run works

- Each location and each search URL is its own search, capped by `maxResultsPerQuery`. A property
  page URL adds one property.
- Results are deduplicated across the whole run. A property found by several searches is stored and
  charged once, with one `inputSource`.
- The run stops at `maxItems`, at each search's cap, when the results run out, or when it can't
  afford another result within the run's charge budget. Every result is checked against the budget
  before it is stored.
- With `includeDetails` on, a property whose full details can't be loaded comes back as a summary
  instead of being dropped.

## Recipes

A small sample, to check a place and its filters first:

```json
{ "locations": ["Austin, TX"], "maxResultsPerQuery": 10, "maxItems": 10 }
```

Single-family homes under $600,000 with at least 3 bedrooms, in two cities:

```json
{
  "locations": ["Austin, TX", "Round Rock, TX"],
  "mode": "BUY",
  "type": ["single-family-home"],
  "maxPrice": 600000,
  "minBed": 3,
  "maxResultsPerQuery": 200,
  "maxItems": 400
}
```

Sold comps for a 2-bedroom condo, from the last 3 months in one ZIP code, newest sales first:

```json
{
  "locations": ["78701"],
  "mode": "SOLD",
  "sort": "sold-date",
  "soldWithin": "3",
  "type": ["condo"],
  "minBed": 2,
  "maxBed": 2,
  "minSqft": 900,
  "maxSqft": 1400,
  "maxResultsPerQuery": 100,
  "maxItems": 100
}
```

Two-bedroom rentals up to $2,500 a month:

```json
{
  "locations": ["Denver, CO"],
  "mode": "RENT",
  "minBed": 2,
  "maxBed": 2,
  "maxPrice": 2500,
  "maxResultsPerQuery": 100,
  "maxItems": 100
}
```

New listings from the past week, without pending ones, for a weekly schedule:

```json
{
  "locations": ["Travis County, TX"],
  "mode": "BUY",
  "daysOnMarket": 7,
  "includePending": false,
  "sort": "newest",
  "maxResultsPerQuery": 300,
  "maxItems": 300
}
```

A filtered Realtor.com search plus one property page (the permalink is made up):

```json
{
  "startUrls": [
    { "url": "https://www.realtor.com/realestateandhomes-search/Austin_TX/type-condo/price-200000-500000" },
    { "url": "https://www.realtor.com/realestateandhomes-detail/123-Example-St_Austin_TX_78701_M00000-00001" }
  ],
  "maxResultsPerQuery": 50,
  "maxItems": 51
}
```

A label added to every item:

```json
{ "locations": ["78701"], "maxResultsPerQuery": 20, "maxItems": 20, "customMapFunction": "(object) => ({ ...object, project: \"downtown-condos\" })" }
```

## Turning a request into input

- **"Under $500k", "between $300k and $400k":** `maxPrice: 500000`, or `minPrice: 300000` with
  `maxPrice: 400000`. Prices are whole US dollars.
- **"3+ beds", "at least 2 baths":** `minBed: 3`, `minBath: 2`. `minBed: 0` includes studios.
- **"Half an acre or more":** `minLotSqft: 21780`.
- **"New this week", "listed in the last 30 days":** `daysOnMarket: 7` or `30`.
- **"With a pool", "a 2-car garage":** `tags: ["swimming-pool"]` or `tags: ["garage-2-or-more"]`.
  For a feature without a tag, such as "waterfront", use `keyword`.
- **"Within 10 miles of …":** the place in `locations` and `radius: 10`.
- **"Condos", "townhouses", "land":** `type: ["condo"]`, `["townhome"]` or `["land"]`.
- **"Not under contract":** `includePending: false`.
- **"Comps for a house":** `mode: "SOLD"`, the house's ZIP code, `sort: "sold-date"`, a `soldWithin`
  window, and bed, bath and size ranges around the subject property.
- **A neighborhood:** spellings vary, so run a 10-property sample first and check `inputSource` and
  the addresses that come back.
- **"The whole market":** each location or search URL can return up to 10,000 properties. Give the
  estimate first, and offer a sample, narrower filters or a cap.
