# Input: batscrape/tiktok-shop-scraper

Field names, types and defaults come from the Actor's input schema (build 0.0.6),
checked on 2026-12-10. If a field is rejected, fetch the live schema with
`apify actors info batscrape/tiktok-shop-scraper --input --json --user-agent apify-awesome-skills/apify-tiktok-shop-product-research 2>/dev/null`.
Without the CLI or a token, read `data.inputSchema` from
`curl -s -A apify-awesome-skills/apify-tiktok-shop-product-research https://api.apify.com/v2/actors/batscrape~tiktok-shop-scraper/builds/default`.

A run needs at least one of `searchQueries`, `shopUrls` or `productUrls`, and they combine in one
run.

| Field | Type | Applies to | Meaning |
|---|---|---|---|
| `searchQueries` | string[] | keyword search | Keywords to search TikTok Shop for, one per entry. Each returns the products TikTok Shop shows for it; a search ends by itself at about 100–200 products, depending on the keyword. |
| `shopUrls` | string[] | stores | Store URLs, as `https://www.tiktok.com/shop/store/<store-name>/<store-id>`. Each lists the store's products, up to 1,200. |
| `shopSort` | `top` or `newest` | stores | The order of store products: `top` ("Best selling"), the default, or `newest` ("Newest"). |
| `productUrls` | string[] | product URLs | Product pages, as `https://www.tiktok.com/shop/pdp/<product-name>/<product-id>` or `shop.tiktok.com/view/product/...`, or bare product IDs. Short links (`vt.tiktok.com`, `vm.tiktok.com`) are not supported. Invalid entries are skipped with a warning in the log. |
| `includeProductDetails` | boolean | product URLs | Fetch the full record for each product URL. The default is `true`; set `false` to collect only reviews. |
| `maxReviewsPerProduct` | integer, 0–5,000 | product URLs | The reviews to collect per product URL. The default, `0`, collects none. |
| `maxItemsPerQuery` | integer ≥ 0 | keywords and stores | The cap per keyword and per store. Empty means 100, which the form also pre-fills; `0` removes it, up to 5,000. It doesn't apply to reviews. It is a ceiling, not a target. |
| `maxItems` | integer ≥ 0 | whole run | The overall cap, counting listing rows, product records and reviews together. `0` or empty means unlimited, so always set it. The form pre-fills 1,000, which doesn't apply to an input you send. |
| `customMapFunction` | string (JavaScript) or null | every item | An optional `(object) => object` that reshapes or enriches each item; the form pre-fills `(object) => { return {...object} }`. It must return an item for every item. Never use it to filter: the input form warns that accounts doing so may be banned. |

## How a run works

- **A keyword** returns the products TikTok Shop shows for it, in its order (`searchPosition` starts
  at `0`), until the search ends or a cap or the budget stops it.
- **A store** is paged, best selling or newest first, until its catalogue ends, up to 1,200
  products, or a cap or the budget stops it.
- **A product URL** returns one full record while `includeProductDetails` is on, plus up to
  `maxReviewsPerProduct` buyer reviews.
- **Dedup:** a product found by several keywords, or by a keyword and a store, is stored and charged
  once, credited to the input that found it first. A product URL's record is a separate
  `productDetail` item, so the same product can also appear as a listing row.
- **No match, no result charge:** a keyword or store with no matches, or a product that is not
  found, adds no items.
- **The log** ends each keyword, store and review list with a line that names the limit that
  stopped it.

## Recipes

Costs below are ceilings at the prices checked on 2026-12-10.

A small keyword sample, to inspect the output first (at most about $0.01):

```json
{ "searchQueries": ["wireless earbuds"], "maxItemsPerQuery": 10, "maxItems": 10 }
```

Three product keywords, up to 100 products each (at most about $0.30):

```json
{
  "searchQueries": ["wireless earbuds", "led strip lights", "phone case"],
  "maxItemsPerQuery": 100,
  "maxItems": 300
}
```

A store's 50 newest products (at most about $0.05):

```json
{
  "shopUrls": ["https://www.tiktok.com/shop/store/<store-name>/<store-id>"],
  "shopSort": "newest",
  "maxItemsPerQuery": 50,
  "maxItems": 50
}
```

A store's whole catalogue, which pages up to 1,200 products (at most about $1.19):

```json
{
  "shopUrls": ["https://www.tiktok.com/shop/store/<store-name>/<store-id>"],
  "maxItemsPerQuery": 1200,
  "maxItems": 1200
}
```

Full records for a shortlist, without reviews (at most about $0.01):

```json
{
  "productUrls": [
    "https://www.tiktok.com/shop/pdp/<product-name>/<product-id>",
    "<product-id>"
  ],
  "maxItems": 2
}
```

One product's record and up to 200 reviews (at most about $0.20):

```json
{
  "productUrls": ["https://www.tiktok.com/shop/pdp/<product-name>/<product-id>"],
  "includeProductDetails": true,
  "maxReviewsPerProduct": 200,
  "maxItems": 201
}
```

Reviews only, up to 300 for each of three products (at most about $0.89):

```json
{
  "productUrls": [
    "https://www.tiktok.com/shop/pdp/<product-name>/<product-id>",
    "https://www.tiktok.com/shop/pdp/<product-name>/<product-id>",
    "https://www.tiktok.com/shop/pdp/<product-name>/<product-id>"
  ],
  "includeProductDetails": false,
  "maxReviewsPerProduct": 300,
  "maxItems": 900
}
```

All three modes in one run, with `maxItems` as the sum of the caps: 100 + 100 listing rows, 1
record and 100 reviews (at most about $0.30):

```json
{
  "searchQueries": ["led strip lights"],
  "shopUrls": ["https://www.tiktok.com/shop/store/<store-name>/<store-id>"],
  "productUrls": ["https://www.tiktok.com/shop/pdp/<product-name>/<product-id>"],
  "maxItemsPerQuery": 100,
  "maxReviewsPerProduct": 100,
  "maxItems": 301
}
```

A label added to every item:

```json
{ "searchQueries": ["phone case"], "maxItems": 20, "customMapFunction": "(object) => ({ ...object, source: \"tiktok-shop\" })" }
```

## Turning a request into input

- **"What's selling", "winning products":** search the product types as separate keywords and rank
  the rows by `soldCount`. For more than about 100–200 products per niche, add brand names, product
  types and common variations as more keywords.
- **"Everything in this store":** `shopUrls` with `maxItemsPerQuery` and `maxItems` at 1,200, the
  most a store pages. "What's new in this store" is `shopSort: "newest"` with a small cap.
- **Price, discount or rating limits, such as "under $20":** there is no filter input. Fetch, then
  filter the items.
- **"Stock", "variants", "shipping", "which creators promote it":** these need product records, so
  put the product URLs in `productUrls`.
- **"What do buyers say":** `productUrls` with `maxReviewsPerProduct`, plus
  `includeProductDetails: false` when the record isn't needed.
- **A short link, such as `vt.tiktok.com/...`:** ask the user to open it and paste the full product
  link, or the product ID.
- **A store or product outside the US:** say that only the US TikTok Shop is supported.
- **"Track prices", "alert me when stock drops":** one run is a snapshot. Offer a first run now and
  an Apify schedule with the same input.
- **Search, then go deep:** run the keywords first, pick the products worth a closer look, and send
  their `url` values as `productUrls` in a second run. Records cost over five times a row, so keep
  that list short.
