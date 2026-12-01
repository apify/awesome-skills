# Actor index: TikTok Shop winning products and seller audit

Routing table and input notes. The agent reads this after `SKILL.md` to pick the right Actor and
build a valid input. Prices are Store list prices at the time of writing (Free plan / Gold tier);
confirm with `apify actors info "<ACTOR_ID>" --json --user-agent apify-awesome-skills/apify-tiktok-shop-winning-products 2>/dev/null`.

| Platform | User intent | Actor ID | Tier | Notes |
|----------|-------------|----------|------|-------|
| TikTok Shop US | Ranked best sellers per category or keyword | `studio001/tiktok-shop-best-sellers-scraper` | community | Pay per event: `bestseller-scraped` $0.0025 / $0.0018. Inputs: `categories`, `queries`, `maxProductsPerCategory` (1-100), `sortBy`, `minSoldCount`, `maxPriceUsd`, `minRating`, `deduplicateAcrossCategories`. |
| TikTok Shop US | Keyword search, category listing, single product page, taxonomy | `studio001/tiktok-shop-products-sellers-api` | community | Pay per event: `product-scraped` $0.003 / $0.0024, `product-detail-scraped` $0.006 / $0.0045. Inputs: `mode` (`auto`, `category`, `keyword`, `product`, `store`, `categories_catalog`), `categoryUrls`, `queries`, `productUrls`, `storeUrls`, `includeProductDetails`, `maxProductsPerTarget` (1-100), `minSoldCount`, `minRating`. |
| TikTok Shop US | Seller storefront: shop totals and catalog | `studio001/tiktok-shop-seller-store-scraper` | community | Pay per event: `store-product-scraped` $0.0025 / $0.0018, `store-pdp-enriched` $0.005 / $0.0038. Inputs: `storeUrls` (storefront URLs or numeric seller IDs), `maxProductsPerStore` (1-100), `includeSkuDetails`, `sortBy` (`default`, `top_selling`, `price_asc`, `price_desc`, `top_rated`), `minSoldCount`, `minRating`. |

All three: `apify-actor-start` $0.00005 per run, `maxConcurrency` (1-4, default 2),
`proxyConfiguration` (default Apify datacenter proxy), optional `maxTotalChargeUsd` spend cap.

## Best-sellers `sortBy`

| Value | Ranks by |
|-------|----------|
| `top_selling` (default) | `sold_count`, lifetime units |
| `estimated_gmv` | `estimated_gmv_usd` = `price_usd x sold_count` |
| `highest_discount` | `discount_pct` |
| `top_rated` | `rating` |

`sales_velocity_tier` buckets `sold_count`: `viral` 50,000+, `breakout` 10,000+, `trending` 1,000+,
`emerging` 100+, `early` under 100.

## TikTok Shop US category IDs (28 top-level)

Pass the numeric ID, the slug, or the full `https://shop.tiktok.com/us/c/<slug>/<id>` URL. `["all"]`
(best-sellers scraper) sweeps every category.

| ID | Slug | ID | Slug |
|----|------|----|------|
| `601450` | beauty-personal-care | `700645` | health |
| `601152` | womenswear-underwear | `824328` | menswear-underwear |
| `605248` | fashion-accessories | `601352` | shoes |
| `824584` | luggage-bags | `802184` | kids-fashion |
| `601303` | modest-fashion | `953224` | jewelry-accessories-derivatives |
| `601739` | phones-electronics | `601755` | computers-office-equipment |
| `604206` | toys-hobbies | `951432` | collectibles |
| `801928` | books-magazines-audio | `600001` | home-supplies |
| `600024` | kitchenware | `600154` | textiles-soft-furnishings |
| `600942` | household-appliances | `604453` | furniture |
| `604968` | home-improvement | `604579` | tools-hardware |
| `602118` | pet-supplies | `603014` | sports-outdoor |
| `605196` | automotive-motorcycle | `602284` | baby-maternity |
| `700437` | food-beverages | `856720` | pre-owned |

To list subcategories, run the products API with `{"mode":"categories_catalog"}`.

## How to extend

1. Search for candidates: `apify actors search "tiktok shop" --json --limit 20 --user-agent apify-awesome-skills/apify-tiktok-shop-winning-products 2>/dev/null`
2. Fetch the input schema: `apify actors info "ACTOR_ID" --input --json --user-agent apify-awesome-skills/apify-tiktok-shop-winning-products 2>/dev/null`
3. Add a row above with the user intent that should trigger it.
