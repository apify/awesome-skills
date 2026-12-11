# Gotchas: tiktok-shop-product-research

Cost guardrails, limits and fixes. Read this when estimating a run or when a result looks wrong.

## Cost guardrails

`batscrape/tiktok-shop-scraper` is pay per event. Prices checked on 2026-12-10:

| Event | Charged for | Price |
|---|---|---|
| Actor start | each run | $0.0005 |
| Product or review | each unique listing row from a keyword or store (`product`), and each buyer review (`review`) | $0.00099 each ($0.99 per 1,000) |
| Product details | each full product record from a product URL (`productDetail`) | $0.00529 each ($5.29 per 1,000) |

- **Confirm the current prices:**
  `curl -s -A apify-awesome-skills/apify-tiktok-shop-product-research https://api.apify.com/v2/actors/batscrape~tiktok-shop-scraper`
  returns them in the last entry of `data.pricingInfos`. No token is needed. After the first run, compare the cost settled in Console with
  your estimate.
- **The start event is counted per GB of run memory, with a minimum of one.** At the Actor's default
  memory that is one event, so keep the default.
- **The cost ceiling** is `$0.0005 + (listing + reviews) × $0.00099 + details × $0.00529`, where
  listing ≤ `maxItemsPerQuery × (keywords + stores)`, details ≤ the number of product URLs (0 with
  `includeProductDetails: false`), and reviews ≤ `maxReviewsPerProduct × product URLs`. A duplicate
  listing row is charged once, and an input with no matches or a product not found adds no result
  charge.
- **Budget first:** when `maxItems` is below the sum of the caps, the ceiling drops to
  `$0.0005 + maxItems × $0.00099 + min(details, maxItems) × $0.0043`, because a product record costs
  $0.0043 more than a row or a review. The run may then stop before every input is done.
- **Lifted caps are the worst case.** `maxItemsPerQuery: 0` lets a store page up to 1,200 products
  (about $1.19) and a keyword run to the end of its search (about 100–200 products). At
  `maxReviewsPerProduct: 5000`, one product URL costs up to about $4.96 with its record, so ten such
  URLs approach $50. `maxItems: 0` removes the run total.
- **`maxItems` is the only cap on the whole run,** and it counts every type. The form's pre-filled
  1,000 doesn't apply to an input you send, so always set it.
- **Product records cost over five times as much as a listing row.** Use rows where they answer the
  question, and fetch records only for a shortlist.
- **REST API:** also pass `maxTotalChargeUsd` as a hard stop. The Actor checks every result against
  the run's charge budget before storing it, so the run stops cleanly.
- **Apify CLI:** it has no charge-limit flag, so `maxItems` and the per-mode caps are your caps.
- **Free plan:** one request per run. It is the first page of the first keyword or store (about
  20–40 products), the record of the first product URL, or its first 10 reviews when
  `includeProductDetails` is off. Keywords come first, then stores, then product URLs, and the rest
  of the run is skipped.

## The traps

1. **US only.** The Actor looks everything up in the US TikTok Shop and has no region input. Store
   and product links from other markets may not be found, which adds no items.
2. **A keyword search ends by itself at about 100–200 products.** That is where TikTok Shop's search
   ends, not a partial result. For more products, add keywords: brand names, product types and
   common variations.
3. **An empty `maxItemsPerQuery` means 100,** and the one value applies to every keyword and every
   store. A run that needs different caps for keywords and stores is better split in two.
4. **Reviews are off by default.** `maxReviewsPerProduct` is `0`, and reviews come only from product
   URLs, never from keywords or stores.
5. **`maxItems` counts every type.** In a mixed run, set it to `listing + details + reviews`; a lower
   value can stop the run before every input is done.
6. **Listing rows are not product records.** Rows have the price, discount, rating, units sold, shop
   and categories, but no SKUs, stock, shipping, creator videos or description. Store rows carry
   only the shop's `id`, so label them with `inputShopUrl`.
7. **The same product can appear twice:** as a listing row, and as a `productDetail` record from its
   product URL. They are separate items with separate charges.
8. **Short links don't work.** Open a `vt.tiktok.com` or `vm.tiktok.com` link and use the full link,
   or the product ID. Invalid entries are skipped with a warning in the log.
9. **Missing means absent, not zero.** Fields an item doesn't have, such as a discount, a trust badge
   or review photos, are left out rather than set to `null`. Treat a missing `discountPercent` as no
   discount, and don't count a missing `rating` as 0.
10. **Media are links.** Image and video URLs come back, not files. Reviewer avatar URLs are signed
    and expire, so fetch them right away if the user needs them.
11. **`customMapFunction` must not filter.** The input form warns that accounts doing so may be
    banned. Filter the items after you fetch them.
12. **`createDate` has no documented time zone.** Use `createTime`, in Unix seconds, when the exact
    day matters.
13. **Some sample fields are undocumented.** `labels`, `hasVideo`, `category`, `categoryId`,
    `country` and `authorMeta.id` appear in the README's samples without a description. Check a run
    before relying on them.
14. **The default run timeout is 300 seconds** (checked on 2026-12-10). A run that hits it ends as
    TIMED-OUT, and the items it stored stay in its dataset.

## Symptoms and fixes

| Symptom | Likely cause | Fix |
|---|---|---|
| 0 items, status SUCCEEDED | No `searchQueries`, `shopUrls` or `productUrls` reached the Actor (wrong field names); short, malformed or non-US links; or product URLs with `includeProductDetails: false` and `maxReviewsPerProduct: 0` | Use the real field names and full US links, and ask for a record or reviews. |
| Each keyword or store stops at 100 | `maxItemsPerQuery` was left empty | Set it higher, or to `0` with a `maxItems` cap. |
| Fewer products than the cap | The search or the catalogue ended, or `maxItems` or the budget stopped the run | Read the log line that ends each input (`GET https://api.apify.com/v2/logs/RUN_ID`, or the run's Log tab in Console); add keywords for more products. |
| No reviews | `maxReviewsPerProduct` is `0`, or there are no product URLs | Add `productUrls` and set `maxReviewsPerProduct`. |
| About 20–40 products, one record or 10 reviews | The Apify free plan's one request per run | Move to a paid Apify plan. |
| Store rows without a shop name | Store rows carry only `shopMeta.id` | Use `inputShopUrl`, or a product record for the name. |
| HTTP 401 or 403 | The token is missing or wrong | Run `apify login`, or export `APIFY_TOKEN`. |
| HTTP 408 from run-sync | The run took longer than 300 seconds | Run it asynchronously and poll. |
| Status TIMED-OUT | The Actor's default run timeout, 300 seconds | Keep what was stored, and rerun the unfinished inputs asynchronously with a longer `timeout`. |
| Run ended at the budget | It reached `maxTotalChargeUsd` | Raise the limit with the user's consent, or narrow the input. |
