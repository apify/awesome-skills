---
name: apify-mycelia-ebay-sold-comps-pricing
description: Price used goods from real eBay sold history: landed price (item + shipping), purity-gated comps, 90-day sell-through, and a target-ROI max-buyback ceiling. Use when asked what something sells for on eBay, whether a used price is fair, what to pay a flip at, how fast an item sells, or to build a buyback/quote offer from eBay sold listings. Async HTTP, no browser, 10 marketplaces.
author: Mycelia
author_url: https://apify.com/mycelia
metadata:
  category: data-extraction
  keywords: ebay sold listings, ebay value check, sold comps, resale pricing, buyback pricing, flip arbitrage, sell-through rate, price history, liquidation pricing, used goods valuation
---

# Price anything from eBay sold history

Given a product name, model number or UPC, this skill returns what the item **actually sold for** on
eBay — landed price (item + shipping), how many units sold in 90 days against active supply, and the
most you can pay and still hit a target ROI. It reads completed listings only (`LH_Sold=1&LH_Complete=1`),
so nobody can quote you a seller's ask.

Disclosure: the primary Actor here (`mycelia/ebay-sold-comps-intelligence`) is built and maintained by
the author of this skill and is paid, pay-per-event (`$2.00` per 1,000 sold comps); community fallbacks
in `references/actor-index.md` are third-party and paid too. Links have no referral parameters.

## Example prompts

Prompts this skill handles:

- "What does a used Nintendo Switch OLED actually sell for on eBay, and what should I pay if I want
  a 25% margin after fees?"
- "Is $180 a fair price for this second-hand Sony WH-1000XM5?"
- "How fast do these sell? Give me a 90-day sell-through rate and the P10–P90 price bands."
- "Build me a buyback quote engine: max payout for any iPhone model from eBay sold history."

Out of scope (the boundary):

- "Scrape this eBay item page's description, images and seller rating" — that is item-page extraction,
  not market pricing; use a general eBay scraper (see `references/actor-index.md`).
- "What is this brand-new sealed item's MSRP / Amazon price?" — this skill is sold-history based
  (used market); new-condition pricing needs an Amazon/Google Shopping Actor.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)
- **A route that eBay will answer.** It does not: eBay refuses `/sch/` and `LH_Sold=1` specifically, and the
  refusal has been measured from datacenter egress, US residential egress **and** a real headless browser
  (Actor `0.5` ships `fetchEngine: "browser"`, which launches branded Chrome — see
  `references/gotchas.md`). A blocked run still finishes in seconds and costs nothing, returning
  `blocked_by_challenge: true` (http) or `blocked_browser_chrome` (browser).

## Workflow

1. Decide what number the user actually needs: a **sale price** ("what did it go for"), a
   **buy ceiling** ("what can I pay"), or a **liquidity call** ("will this sit on the shelf"). The
   output field differs for each — `total_landed_price`, `recommended_max_buy_price`,
   `sell_through_90d_pct`. Do not answer from the median alone.
2. Write the input: `queries` (product names / models / UPCs) or `searchUrls` (pre-filtered eBay URLs),
   plus `marketplace` (default `EBAY_US`; also UK, DE, CA, AU, FR, IT, ES, NL, IE), `condition`
   (`ANY`, `NEW`, `OPEN_BOX`, `USED`, `FOR_PARTS`), `maxSoldItemsPerQuery` (default 60, max 240),
   `feeRatePct` (default 13.25 + $0.40/order), `targetRoiPct` (default 25) and — only if you want the browser
   instead of plain HTTP — `fetchEngine` (`http` default, `browser`; it adds ~30 s and proxy bandwidth, and it
   is not the unlock, see `references/gotchas.md`).
3. Run it and read the **KV summary**, not just the dataset:

```bash
apify actors call mycelia/ebay-sold-comps-intelligence \
  --input '{"queries":["Nintendo Switch OLED Console"],"condition":"USED","onlyCleanComps":true,"maxSoldItemsPerQuery":120}' \
  --user-agent apify-awesome-skills/apify-mycelia-ebay-sold-comps-pricing \
  --json 2>/dev/null
```

4. Pull the per-query valuation record from the run's key-value store — it already contains the
   percentile bands, the liquidity grade and the buy ceiling, so you do not recompute statistics
   (`<defaultKeyValueStoreId>` comes from the JSON output of the previous command):

```bash
apify api GET "key-value-stores/<defaultKeyValueStoreId>/records/VALUATION_SUMMARIES" \
  --user-agent apify-awesome-skills/apify-mycelia-ebay-sold-comps-pricing 2>/dev/null
```

5. Quote from clean comps. If `purity_breakdown` shows many `parts_or_broken`, `lot_bundle` or
   `accessory_or_box_only` rows, re-run with `onlyCleanComps: true` and say so; a query like
   `"iPhone 12 for parts"` intentionally keeps those rows, a generic one should not price them.

   To list the sold rows themselves:

```bash
apify datasets get-items <defaultDatasetId> --format json \
  --user-agent apify-awesome-skills/apify-mycelia-ebay-sold-comps-pricing 2>/dev/null
```

Full input schema (token-free): `GET https://api.apify.com/v2/acts/mycelia~ebay-sold-comps-intelligence/builds/default`

## Key output fields

| Field | Use |
|---|---|
| `total_landed_price` | What the buyer actually paid (item + shipping) — the number for "what did it sell for" |
| `comp_purity` | `clean_comp`, `accessory_or_box_only`, `parts_or_broken`, `lot_bundle`, `variation_price_range`, `best_offer_hidden_price` |
| `final_price_known` | `false` = Best Offer / price-range row: the shown number is not a transacted price |
| `is_iqr_outlier` | Tukey `1.5×IQR` fence applied before the quartiles |
| `landed_price_p10/p25/median/p75/p90` | Price bands per query (in `VALUATION_SUMMARIES`) |
| `active_supply_count`, `sell_through_90d_pct`, `liquidity_grade` | Demand vs. supply: `A_HIGH` → `D_SLOW` |
| `est_net_payout_after_fees` | Median minus your `feeRatePct` and the `$0.40` order fee |
| `recommended_max_buy_price` | The ceiling for `targetRoiPct` — use this to answer "what should I pay" |
| `blocked_by_challenge` | eBay refused this query; the query is **not** billed |

## Routing and cost notes

- Actor list, fallbacks and per-Actor pricing: [references/actor-index.md](references/actor-index.md)
- Cost guardrails, the eBay blocking reality, and how to diagnose an empty run:
  [references/gotchas.md](references/gotchas.md)
