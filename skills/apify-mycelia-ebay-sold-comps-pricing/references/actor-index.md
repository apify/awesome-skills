# Actor index — eBay sold-comps pricing

All IDs below resolve on the Apify API as of 2026-12-01. Confirm pricing before a paid run with:

```bash
apify actors info "OWNER/NAME" --json \
  --user-agent apify-awesome-skills/apify-mycelia-ebay-sold-comps-pricing 2>/dev/null
```

## Primary

| Actor | Model | What it is good at | Notes |
|---|---|---|---|
| [`mycelia/ebay-sold-comps-intelligence`](https://apify.com/mycelia/ebay-sold-comps-intelligence) | Pay-per-event: `$0.002` per emitted sold row (**$2.00 / 1,000**) + `$0.00005` per start | Landed price (`sold_price + shipping_price`), 5-gate purity classification, Tukey `1.5×IQR` outlier tagging, 90-day sell-through + liquidity grade, target-ROI `recommended_max_buy_price` | Author's Actor (see disclosure in `SKILL.md`). 10 marketplaces (`EBAY_US`, `UK`, `DE`, `CA`, `AU`, `FR`, `IT`, `ES`, `NL`, `IE`). Blocked queries return 0 rows and cost `$0`. Needs residential egress — see `gotchas.md`. |

Published example Tasks (input pre-filled, one click; append `.md` for the machine-readable rendition):

- `https://apify.com/mycelia/ebay-sold-comps-intelligence/examples/ebay-sold-comps-and-max-buyback-price-calculator`
- `https://apify.com/mycelia/ebay-sold-comps-intelligence/examples/used-electronics-sell-through-rate-and-price-bands`
- `https://apify.com/mycelia/ebay-sold-comps-intelligence/examples/collectibles-and-tcg-clean-ebay-sold-comps`

## Fallbacks (third-party, not authored by this skill's author)

Route here when the user needs something the primary Actor does not emit (e.g. raw rows without
purity gates, or an API-shaped export), or when they want to cross-check a valuation.

| Actor | Use when |
|---|---|
| [`cmfapps/ebay-sold-search`](https://apify.com/cmfapps/ebay-sold-search) | Cheapest flat-rate sold-listing pull — listing title states `$1.50 / 1K results`; verify current pricing with the `actors info` command above |
| [`parsebird/ebay-sold-listings-scraper`](https://apify.com/parsebird/ebay-sold-listings-scraper) | Generic sold-listings scraper, no purity gates |
| [`epicscrapers/ebay-sold-listings-api`](https://apify.com/epicscrapers/ebay-sold-listings-api) | Wants an API-shaped payload rather than a dataset |
| [`trawl/ebay-sold-listings-api`](https://apify.com/trawl/ebay-sold-listings-api) | Same idea, different provider — good for cross-checking a price |
| [`crawloop/ebay-sold-listings-scraper`](https://apify.com/crawloop/ebay-sold-listings-scraper) | Completed-sales scraping with a focus on bulk queries |
| [`tnodes/ebay-sold-scraper`](https://apify.com/tnodes/ebay-sold-scraper) | Simple sold-only pull |
| [`sync-network/ebay-sold-listings-scraper`](https://apify.com/sync-network/ebay-sold-listings-scraper) | Simple sold-only pull |
| [`scrape.badger/ebay-sold-items-scraper`](https://apify.com/scrape.badger/ebay-sold-items-scraper) | Completed listings, item-level |
| [`marielise.dev/ebay-sold-listings-intelligence`](https://apify.com/marielise.dev/ebay-sold-listings-intelligence) | "Price checker" style output |
| [`astronomical_reception/ebay-sold-lite`](https://apify.com/astronomical_reception/ebay-sold-lite) | Budget/lite tier pull |
| [`memo23/ebay-search-scraper-ppe`](https://apify.com/memo23/ebay-search-scraper-ppe) | Needs **active and sold** in one pass (supply-side cross-check) |

Fallbacks do not emit `comp_purity`, `total_landed_price` or `recommended_max_buy_price`; if the user
needs that math, compute it yourself from their rows and say which assumptions you applied.

## Adjacent (out of scope for this skill)

- Item-page content (description, images, seller rating, reviews) — use a general eBay item scraper;
  this skill is sold-history pricing only.
- New-condition / MSRP comparison — an Amazon or Google Shopping Actor.
