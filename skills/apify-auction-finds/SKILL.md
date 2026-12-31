---
name: apify-auction-finds
description: "Find auction lots and sold-price comps on GovDeals (US/Canada government surplus: trucks, heavy equipment, generators, fleet vehicles) and HiBid (coins, jewelry, collectibles, estate, equipment). Search live or closing lots, read bid history, pull sold-price comps and median hammer prices, track bids and new lots, or browse whole auctions. Returns flat rows with lot id, title, current bid, bid count, currency, close time, seller/auctioneer, location, category, URL and changeType. Use when the user asks 'what's for sale/ending soon on GovDeals/HiBid', 'what did similar lots sell for', 'find underpriced auction lots', 'watch this auction', or 'sentiment/price comps for surplus equipment'. Pay per row ($3/1,000), monitor charges only new/changed rows, no start fee."
metadata:
  category: data-extraction
  keywords: "auctions, auction lots, govdeals, hibid, government surplus, surplus equipment, heavy equipment auctions, fleet trucks, sold comps, hammer price, auction monitor, bidding research, coins, collectibles, liquidation"
author: Redomic
author_url: https://apify.com/redomic
---

# Auction finds: GovDeals and HiBid

Turn "find lots / what did they sell for / watch this auction" into the right auction Actor, mode (live search, closing-soon feed, sold comps, archive, whole-auction catalogue, monitor) and a capped flat table.

Disclosure: the two routed Actors (`redomic/govdeals-scraper`, `redomic/hibid-scraper`) are built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "Find Ford F-550 trucks on GovDeals in Texas closing in the next 48 hours."
- "What did used forklifts sell for at government surplus auction recently?"
- "Watch this HiBid coin auction and tell me about new lots and bid changes."
- "Pull the whole catalogue of HiBid auction 795677, including sold prices."

Out of scope (the boundary):

- "Place a bid or buy the lot for me." These Actors only read public listing and bid data; they do not log in, bid or purchase.
- "Private seller contact details or bidder identities." GovDeals/HiBid mask bidder handles; no private personal data is collected beyond publicly published fields.
- "Other auction sites (eBay, Copart, Ritchie Bros, etc.)." This skill only covers GovDeals and HiBid.

## Actor routing

| User need | Actor ID | Market and best for | Tier |
|-----------|----------|---------------------|------|
| US/Canada government surplus auctions | `redomic/govdeals-scraper` | GovDeals: trucks, fleet, heavy equipment, generators, electronics; keywords/categories/URLs, state, closing window, sold comps, monitor | community |
| HiBid auctions, collectibles, whole-auction catalogues, archive comps | `redomic/hibid-scraper` | HiBid: coins, jewelry, estate, collectibles and equipment; search, auctions, detail, monitor, comps, archive, full auction, bid history | community |
| Other auction marketplaces | see a suited marketplace Actor/skill | Not this skill | community |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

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
- [ ] Step 1: Pick marketplace and what the user wants (live, sold comps, whole auction, monitor)
- [ ] Step 2: Build input and filters (currency/region/category/price cap)
- [ ] Step 3: Estimate cost and set maxItems
- [ ] Step 4: Run, read STATUS/RUN_STATS, fetch dataset
- [ ] Step 5: Deliver with lot links, close times, currency and evidence
```

### Step 1: Pick the Actor and mode

- **GovDeals** (`redomic/govdeals-scraper`): `mode` = `search` (default; live lots), `monitor` (new/changed/removed lots since last run), `sold_comps` (sold lots with final sale price & bid history). Postcode/state is `locationStates` array (codes or names); `query` or `keywords` or `categories`/`category` or `startUrls`; empty query scope with no categories/URLs browses the whole marketplace. `includeDetails` adds VIN/odometer/title/condition/description/photos/seller contact/pickup; `includeBidHistory` adds bid ladder.
- **HiBid** (`redomic/hibid-scraper`): `mode` = `search` (default; defaults to `status: "CLOSED"`, `soldOnly: true` — i.e. recent sold lots), `auctions`, `detail`, `monitor`, `comps` (one sold-price summary row per search term+currency). For live lots set `status: "OPEN"` or `"CLOSING"` and `soldOnly: false`; `archive: true` searches the sold-price archive (with `soldWithinDays`). `fullAuction: true` with `auctionIds`/catalog URL walks the whole sale instead of keyword matches. `comps` returns median/mean/min/max `priceRealized`; it charges one summary row per term/currency (much cheaper than listing every lot). `includeBidHistory` adds each lot's bid ladder.

### Step 2: Build input

**GovDeals key inputs:** `query` (single keyword), `keywords` (multiple terms in one run, deduped), `categories`/`category` (names or codes, parent expands children), `startUrls` (lot/search/category URLs), `mode`, `maxItems` (default 50, max 500), `locationStates`, `minCurrentBid`/`maxCurrentBid`, `make`/`model`/`modelYear`, `hasReservePrice`, `excludeSold`, `includeClosedLots`, `includeDetails`, `includeBidHistory`, `seller`, `sellerType`, `saleType`, `closingWithinHours`, `sortBy` (`ending_soonest`, `newest`, `bid_low`, `bid_high`).

**HiBid key inputs:** `mode`, `query`/`queries`, `status` (`OPEN`, `CLOSING`, `CLOSED`, `ALL`, `TOP`, `HOT`, `FEATURED`; default `CLOSED`), `soldOnly` (default true), `archive` (sold-price archive), `soldWithinDays`, `maxItems` (default 100, max 1000), `auctionId`/`auctionIds`/`auctionUrls` (ids or catalog URLs), `lotIds`/`lotUrls`/`startUrls`, `fullAuction`, `closingWithinHours`, `zip`/`miles` (radius from US ZIP), `category` (string or list), `state`/`states`, `country` (`US`/`CA`), `minCurrentBid`/`maxCurrentBid`, `shippingOffered`, `sortOrder` (`TIME_LEFT`, `LOT_NUMBER`, `NO_ORDER`, `NEAREST`), `includeBidHistory`.

### Step 3: Estimate cost and caps

Live prices at the time of writing (free-plan rates; confirm with `apify actors info`; **no start fee**):

| Actor | Price | Examples | Billing notes |
|---|---|---|---|
| `redomic/govdeals-scraper` | **$3 per 1,000 lots** ($0.003/result) | 100 lots = $0.30; 500-lot max = $1.50 | Monitor bills only new/changed lots (quiet day = $0); `sold_comps` bills returned comp lots |
| `redomic/hibid-scraper` | **$3 per 1,000 results/rows** ($0.003); monitor `change` event $0.003 | 300-row search = $0.90; 12 changed lots = $0.036; comps over 100 lots = **$0.003 for the summary** | Monitor bills only new/changed lots; unchanged/removed free; a `comps` summary is one result regardless of lots checked |

Start with `maxItems` 10–25 for a sample; for full inventory or all-auction sweeps state the cap and estimate. `includeDetails`/`includeBidHistory` add requests per lot (slower, not extra result charge unless documented). If estimated cost exceeds about $5, confirm; above $20 get explicit confirmation. Use `maxTotalChargeUsd` where supported via API/MCP as a hard cap.

### Step 4: Run and read results

```bash
apify actors info "redomic/govdeals-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-auction-finds 2>/dev/null

apify actors info "redomic/hibid-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-auction-finds 2>/dev/null
```

Examples:

```bash
apify actors call "redomic/govdeals-scraper" \
  -i '{"mode":"search","query":"forklift","locationStates":["TX"],"closingWithinHours":48,"maxItems":15}' \
  --json \
  --user-agent apify-awesome-skills/apify-auction-finds \
  2>/dev/null

apify actors call "redomic/govdeals-scraper" \
  -i '{"mode":"sold_comps","query":"pickup truck","maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-auction-finds \
  2>/dev/null

apify actors call "redomic/hibid-scraper" \
  -i '{"mode":"search","query":"morgan dollar","status":"OPEN","soldOnly":false,"sortOrder":"TIME_LEFT","maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-auction-finds \
  2>/dev/null

apify actors call "redomic/hibid-scraper" \
  -i '{"mode":"comps","query":"morgan dollar","archive":true,"soldWithinDays":90,"maxItems":100}' \
  --json \
  --user-agent apify-awesome-skills/apify-auction-finds \
  2>/dev/null
```

Read rows from `defaultDatasetId`:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-auction-finds 2>/dev/null
```

Read `STATUS` / `RUN_STATS` / `SUMMARY` in the run's key-value store for reasons, counts, `soldDropped`, `compLaddersParsed`, `offTargetDropped`, `closingNow` etc. Save working monitor inputs as scheduled tasks; first run records a baseline.

### Step 5: Deliver

- State marketplace, currency (use each row's `currency`/`currencyCode`; never add different currencies), and whether numbers are **current bids**, **asking/minimum bids**, **buy-now**, or **realized sold prices**. Don't call a current bid a sold price.
- Include lot identity/link (`id`, `url` or `title`, `lotNumber`/`assetId`), close time (`auctionEndDateUtc`/`hoursLeft` for GovDeals; `auctionCloseAt`/`timeLeft` for HiBid), location, category/seller/auctioneer, and bid count/reserve status where relevant (`isReserveNotMet`/`hasReservePrice`, `reserveSatisfied`).
- For sold comps: show the evidence basis — HiBid `comps` summary row (`soldCount`, `lotsChecked`, median/mean/min/max `priceRealized`, `firstSoldAt`/`lastSoldAt`, currency); GovDeals `sold_comps` rows (`finalSalePrice`, `soldAt`, `bidCount`, `daysOnMarket`). HiBid mixes currencies only as separate rows; never aggregate across currencies. Mention that sold comps are historical evidence, not a guarantee of future price.
- For monitors: first run is baseline; later changed/new rows carry `changeType` (`new`/`changed`/`removed`), and `previousBid`/`bidChange` (GovDeals) or `previousCurrentBid`/`previousBidCount`/`previousStatus`/`previousPriceRealized` (HiBid) — report what moved. A quiet day returns 0 rows and costs nothing.
- For HiBid whole-auction or loose keyword searches, check `queryMatch`: false means HiBid matched the auction's text, not the lot; say how many off-target lots were filtered/reported.

## Output fields (verified names)

**GovDeals (`redomic/govdeals-scraper`):** search rows: `id`, `url`, `title`, `assetId`, `auctionId`, `auctionTypeId`, `saleType` (`Online Auction`, `Buy Now`, `Make Offer`, `Sealed Bid`), `inventoryId`, `category`, `categoryCode`, `categoryDescription`, `makeBrand`, `model`, `modelYear`, `currentBid`, `assetBidPrice`, `bidIncrement`, `bidCount`, `buyNowPrice`, `strikePriceCents`, `buyersPremium`, `quantity`, `condition`, `vin`, `meter`, `currencyCode`, `hasReservePrice`, `isReserveNotMet`, `isSold`, `auctionStartDate`, `auctionEndDate`, `auctionEndDateUtc`, `locationCity`, `locationState`, `locationZip`, `country`, `companyName`, `description`, `photo`, `gallery`, `hoursLeft`, `query`, `scrapedAt`, `changeType`, `firstSeen`, `daysTracked`, `previousBid`, `bidChange`. Detail adds `attributes`, `titleStatus`, `odometer`, `meterUnit`, `pickupAddress`, `latitude`, `longitude`, `sellerUrl`, `sellerType`, `sellerInstructions`, `inspectionTerms`, `paymentTerms`, `pickupTerms`, `specialTerms`, `sellerContactName`/`Email`/`Phone` (when published), `viewCount`, `visitorCount`, `watcherCount`, `highBidder`, `openingBid`. `includeBidHistory` adds `bidHistory[]` (`amount`, `bidder`, `bidderId`, `bidAt`, `isWinning`). `sold_comps` adds `finalSalePrice`, `winningBidder`, `winningBidderId`, `soldAt`, `bidCount`, `daysOnMarket`.

**HiBid (`redomic/hibid-scraper`):** common lot rows: `id`, `url`, `query`, `queryMatch`, `title`, `lotNumber`, `itemId`, `status`, `currency`, `currentBid`, `minBid`, `buyNow`, `priceRealized`, `bidCount`, `reserveSatisfied`, `timeLeft`, `auctionId`/`auctionName`/`auctionUrl`/`auctionCloseAt`, `auctioneer`, `auctionCity`/`auctionState`, `category`, `description`, `estimate`, `estimateSource`, `hibidEstimate`, `isClosed`, `pictureCount`, `thumbnailUrl`, `imageUrls`, `shippingOffered`, `bidType`, `scrapedAt`; monitor adds `changeType`, `firstSeen`. `includeBidHistory` adds `bidHistory[]` (`amount`, `bidder`, `masked`, `placedAt`), `uniqueBidders`, `firstBidAt`, `lastBidAt`, `bidIncrement`, `nextMinimumBid`. `auctions` mode rows add `auctionStatus`, `lotCount`, `matchingLotCount`, `openLotCount`. `comps` rows: `query`, `currency`, `soldCount`, `lotsChecked`, `medianPriceRealized`, `meanPriceRealized`, `minPriceRealized`, `maxPriceRealized`, `firstSoldAt`, `lastSoldAt`, `scrapedAt`; status rows report `offTargetDropped`.

## Troubleshooting and honest limits

- **GovDeals empty/odd results:** a two-letter keyword like `rv` is matched strictly to titles/categories that actually say RV (GovDeals full-text also matches "Reserve"); if nothing names it, you get an honest empty/quiet result. An unmatched pasted category returns no lots with a `reason` in status (paste a search URL or use `query`). Narrow filters that match nothing still return in-scope lots and a STATUS `note` naming what matched nothing; re-run with fewer filters. A removed/unreadable lot URL still succeeds with a status reason. Check `RUN_STATS` (`lotsFetched`, dropped ended lots, returned counts, detail/bid fills).
- **GovDeals live vs ended:** lots whose auction already ended are dropped before enrichment/billing unless `includeClosedLots: true`; `sold_comps` keeps only sold lots and ignores conflicting closing/excludeSold filters. `excludeSold` skips sold lots. A lot with no published end time has no `hoursLeft`.
- **HiBid default mode returns closed sold lots:** if the user wants live lots set `status: "OPEN"` or `"CLOSING"` and `soldOnly: false` explicitly. `comps` always reads closed sold lots regardless of `status`. Archive search is capped at 1,000 results; use `soldWithinDays` to narrow. `fullAuction` without an auction id just runs the keyword search and says so; mixed auctions include non-matching categories (e.g. shirts/rugs in a coin sale) unless you filter via `category`.
- **HiBid off-target matches:** keyword search matches auction text too; `queryMatch` tells whether the individual lot names a search word. Sold comps drop off-target lots (count in `offTargetDropped`); live search keeps them unless you filter. Filter by `category`, `minCurrentBid`/`maxCurrentBid`, `state`, `zip`/`miles` to focus.
- **Empty/quiet monitor runs are healthy:** first run baseline, later 0 rows = no change and no charge. Removed/unchanged rows are free. Report a missing/blocked page or status reason rather than treating it as "no lots exist".
- **Prices:** HiBid `priceRealized` in archive/comps is hammer price evidence; current/live `currentBid` is not final and reserve may not be met. GovDeals `strikePriceCents` is GovDeals' strike figure in cents, not a bid/final price; `buyNowPrice`, `assetBidPrice`, `currentBid` are distinct fields. Always show currency per row and don't sum cross-currency values. Bidder handles are masked; no contact details are returned.
