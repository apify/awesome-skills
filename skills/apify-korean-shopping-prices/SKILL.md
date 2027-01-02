---
name: apify-korean-shopping-prices
description: "Compare product prices in South Korea across Naver Shopping (Plus Store, Smart Store, Brand Store), Market Kurly and Ohouse. Searches each store by Korean keyword, then reads discount, stock, rating and review counts for the products that matter. Use when the user asks for Korean product prices, a Naver Shopping or Smart Store scraper, Korean competitor prices, what a product sells for in Korea, where a product ranks for a keyword on Kurly or Ohouse, or asks in Korean for 네이버 쇼핑 가격 비교, 스마트스토어 크롤링, 마켓컬리 상품 or 오늘의집 상품. Not for Coupang, for buying, or for seller account data."
author: battery (the routed Actors are built by the author and are paid Apify Store Actors)
author_url: https://apify.com/battery
metadata:
  category: data-extraction
  keywords: "naver-shopping, smartstore, naver, kurly, market-kurly, ohouse, korea, korean-ecommerce, price-comparison, competitor-prices, stock, product-search, keyword-rank"
---

# Korean shopping prices (Naver Shopping, Kurly, Ohouse)

Find what a product sells for in South Korea, who sells it, and how many reviews it has.

**Disclosure:** all Actors below are built by the author (battery) and are paid. The links have no referral parameters.

## Example prompts

Prompts this skill handles:

- "What do wireless earbuds sell for on Naver Shopping? Show the 20 top results with seller, price and review count."
- "Compare Greek yogurt prices on Naver Shopping and Market Kurly."
- "Which position does this Ohouse desk have when people search 책상?"

Out of scope (the boundary):

- "Get Coupang prices" or "show sales for my own Smart Store". These Actors read public pages on Naver, Kurly and Ohouse only. Search the Apify Store for Coupang. Seller data needs Naver's Commerce API.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

Never put a token in a URL.

## Workflow

1. Turn the product into a Korean search phrase. Product names on these stores are in Korean, so search `무선 이어폰`, not `wireless earbuds`. Tell the user which phrase you used.
2. Pick the stores. Naver Shopping covers almost any product. Add Kurly for food and beauty, and Ohouse for furniture and home goods.
3. Read the live input schema and price of each Actor you will run:

```bash
apify actors info "battery/naver-plusstore-product-search" --input --json \
  --user-agent apify-awesome-skills/apify-korean-shopping-prices \
  2>/dev/null
```

```bash
apify actors info "battery/naver-plusstore-product-search" --json \
  --user-agent apify-awesome-skills/apify-korean-shopping-prices \
  2>/dev/null
```

4. Search with a small limit first (10 to 20 products per store). Estimate the cost and ask before going over about $5.
5. Drop results that are a different product, size or pack count. Compare the price per unit when pack sizes differ.
6. Read product pages only for the few products the user cares about, to get stock and the seller's discount.
7. Deliver a table with store, product, price in KRW, seller, rating, review count and link. Mark ads (`isAd` on Kurly and Ohouse). Say when the prices were read.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Search Naver Shopping by keyword | `battery/naver-plusstore-product-search` | community | Price, seller, rating and review count, up to 10,000 products |
| Read Smart Store or Brand Store links | `battery/naver-smartstore-product-info` | community | Stock, discount, category, delivery fee |
| Count ratings by star for one product | `battery/naver-smartstore-review-info` | community | Star breakdown, photo and repurchase review counts |
| Search Market Kurly, or read its products | `battery/kurly-scraper` | community | Food and beauty, keyword rank, latest reviews |
| Search Ohouse, or read its products | `battery/ohouse-scraper` | community | Furniture and home goods, keyword rank, reviews |

`Tier` = `apify` (Apify-maintained) or `community` (third-party).

## Calling Actors

### Option A: Apify CLI

Search Naver Shopping:

```bash
apify actors call "battery/naver-plusstore-product-search" -i '{"query":"무선 이어폰","maxItems":10}' \
  --json \
  --user-agent apify-awesome-skills/apify-korean-shopping-prices \
  2>/dev/null
```

Search Kurly. Ohouse takes the same input:

```bash
apify actors call "battery/kurly-scraper" -i '{"mode":"search","query":"그릭요거트","maxItems":10}' \
  --json \
  --user-agent apify-awesome-skills/apify-korean-shopping-prices \
  2>/dev/null
```

```bash
apify actors call "battery/ohouse-scraper" -i '{"mode":"search","query":"책상","maxItems":10}' \
  --json \
  --user-agent apify-awesome-skills/apify-korean-shopping-prices \
  2>/dev/null
```

Read stock and discount from product links:

```bash
apify actors call "battery/naver-smartstore-product-info" -i '{"startUrls":[{"url":"https://smartstore.naver.com/main/products/12814037724"}],"failOnError":false}' \
  --json \
  --user-agent apify-awesome-skills/apify-korean-shopping-prices \
  2>/dev/null
```

Take `storage.defaultDatasetId` from the JSON output as `DATASET_ID`, then read the rows:

```bash
apify datasets get-items "$DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-korean-shopping-prices \
  2>/dev/null
```

### Option B: Apify MCP connector

Add `https://mcp.apify.com/?tools=battery/naver-plusstore-product-search,battery/naver-smartstore-product-info,battery/kurly-scraper,battery/ohouse-scraper` to an MCP client and sign in to Apify. See <https://docs.apify.com/platform/integrations/mcp>.

## Output fields

- Naver search: `productName`, `salePrice`, `discountedSalePrice`, `discountedRatio`, `mallName`, `averageReviewScore`, `totalReviewCount`, `deliveryBaseFee`, `pcUrl`
- Smart Store product: `productName`, `salePrice`, `discountedPrice`, `discountRatio`, `stockQuantity`, `channelName`, `wholeCategoryName`, `averageReviewScore`, `totalReviewCount`, `baseFee`, `status`
- Review counts: `totalReviewCount`, `averageReviewScore`, `score5ReviewCount` to `score1ReviewCount`, `photoReviewCount`, `repurchaseReviewCount`
- Kurly and Ohouse search: `position`, `name`, `price`, `sellerName`, `isAd`, `url`, `totalResults`

Use the discounted price when it is present. `salePrice` on Naver is the price before the discount.

## Cost

Prices on the free Apify plan on January 2, 2027. Paid plans pay less. Read `pricingInfos` from `apify actors info` before a large run.

| What | Price |
|------|-------|
| Naver search | $0.0006 per product |
| Smart Store product | $0.003 per product |
| Smart Store review counts | $0.0025 per product |
| Kurly or Ohouse search | $0.0013 per product |
| Kurly or Ohouse rank check | $0.0025 per check |
| Kurly or Ohouse reviews | $0.0009 per review |

20 products from each of the three stores cost about $0.064. Reading 5 Smart Store pages adds $0.015.

`maxItems` is the cap on a search. Naver accepts up to 10,000 products, which is $6, so never leave a broad keyword without a limit. On review runs the cap is `maxReviewsPerProduct` times the number of products.

## When a run fails or looks wrong

- **No rows or unrelated products:** try a shorter phrase of 1 to 3 Korean words.
- **`Items in input.startUrls ... do not contain valid URLs`:** each entry must be an object, `{"url": "..."}`, not a plain string.
- **One bad link stops a Smart Store run:** set `failOnError` to `false`. The bad link then gets an error row.
- **Empty star counts on Kurly:** Kurly shows only the total number of reviews. Don't report the empty fields as zero.
- **The naver search run fails after a wait:** run it again once. If it fails twice, tell the user instead of retrying in a loop.

## Limits

- Prices are public prices at the time of the run. Coupon, member and card discounts may not be included.
- Search order changes during the day, so a rank is one reading.
- No Coupang, 11st or Gmarket.
