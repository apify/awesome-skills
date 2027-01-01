# Gotchas: apify-southeast-asia-marketplaces

Base prices live in one place, Step 3 of [SKILL.md](../SKILL.md). Each Actor's Pricing tab is the
authority if they differ.

## Hard cost cap

`apify actors call` has no cost-cap flag. The Run API does; `apify api` reaches it with the login
you already have:

```bash
apify api POST "acts/lergassy~lazada-scraper/runs" \
  -p '{"maxTotalChargeUsd":0.10}' \
  -d '{"mode":"search","country":"MY","searchTerms":["sunscreen"],"maxItems":40}' \
  --user-agent apify-awesome-skills/apify-southeast-asia-marketplaces 2>/dev/null
```

It returns at once with the run's `id` and `defaultDatasetId`. When the cap is reached the run
stops and keeps the rows already delivered. Set the cap to the estimate plus about 20%.

## Paid add-ons that are off by default

| Option | Actor | Extra cost | Use it when |
|---|---|---|---|
| `enrichProducts` | Shopee, Lazada | Each product found is billed at the details price | The user needs variants or specifications for a short list. Lower `maxItems` first. |
| `liveData` | Lazada | $0.0077 per product on top of details | The stock or variant price of this minute matters |
| `fullCardDetails` | Shopee (Indonesia in this region) | $0.05 per card; paid Apify plans only | A handful of products need every variant and seller fact. `maxFullCards` is 10 by default. |

## Shopee

- `sortBy: "sales"` ranks by recent sales (`soldRecent`), not by the total since listing
  (`soldTotal`). Name the one you rank by.
- Since 25 November 2026 Shopee refuses its search to every visitor without a login, in all
  countries. What a keyword returns depends on the source that answers:

  | Country | Best case | When the main source is busy or closed (paid plans) | Free plan |
  |---|---|---|---|
  | Indonesia, Thailand | Up to 60 products with units sold | Usually up to 20 with a price, sometimes a rating, no units sold | Often only a `notice` |
  | Singapore, Malaysia, Philippines, Vietnam | Up to 60 products without units sold, paid plans only | Up to 20 with a price, sometimes a rating | A `notice` |

- Plan on 20 rows and check `soldRecent` before you rank by sales. If it is empty on most rows, say
  that Shopee sales were not available, and use Tokopedia and Lazada in Indonesia or Lazada elsewhere.
- A refused search is not charged as a product, but the $0.005 start fee of the run is.
- More than 60 products means more keywords, not a larger `maxItems`.
- A shop link lists products in Indonesia and Thailand. Elsewhere Shopee shows a shop's products only to
  signed-in visitors: search for the brand name.
- `rating` and `ratingCount` may be missing on cards from the backup source.

## Lazada

- `isLazMall` may be empty on every row of a search. Do not use it to tell official stores apart.
- `sortBy` works as `relevance`, `price_asc` or `price_desc`. Lazada has no "best sellers" order:
  sort the rows by `soldQuantity` yourself, and say that only the fetched rows were ranked.
- Search prices are live. The full record behind `enrichProducts` is Lazada's saved copy, between a
  few hours and five days old when measured. `dataAsOf` gives its date.
- `reviewsRating` takes one star value. "1 and 2 stars" is two runs.
- Product links of the form `.../products/pdp-i<id>.html` are the most reliable input.

## Tokopedia

- One Actor does search and reviews despite its name. Search rows have `type: "product"`; product
  reviews have `type: "product_review"`; reviews from a shop's feed have `type: "review"`.
- `includeProductReviews: true` reads up to 50 reviews for every product found. 20 products is up to
  1,000 review rows, about $1.50. For a shortlist, put product links in `startUrls` instead.
- `ratingFilter` takes one value: `all`, `1` to `5`, or `with_media`.
- Offer labels are in Indonesian, as on the site.
- In monitor mode the first run returns every product as `new` and is billed in full. Raising
  `maxProductsPerTerm` later brings more `new` rows that are not really new.

## Comparing fairly

- Indonesian and Vietnamese prices run to many digits: `price: 189000` with `currency: "IDR"` is
  about 189 thousand rupiah, not a parsing error.
- Shipping, vouchers and flash sales are outside these prices. Say so when the gap between two
  sites is small.
- One seller often lists the same product several times. Compare sellers, not listings, when
  counting competitors.
