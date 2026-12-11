# Output: one dataset item per unique product, product record or review

Every item has a `type`. Fields an item doesn't have, such as a discount, a trust badge or review
photos, are left out rather than set to `null`. A keyword or store with no matches, or a product
that is not found, adds no items. The Actor has no typed dataset schema; the fields below come from
its README and samples (build 0.0.6), checked on 2026-12-10. Prices are in USD.

| `type` | What it is | From | Charged as |
|---|---|---|---|
| `product` | A listing row | A keyword search or a store | Product or review |
| `productDetail` | A full product record | A product URL, with `includeProductDetails` on | Product details |
| `review` | One buyer review | A product URL, with `maxReviewsPerProduct` above 0 | Product or review |

## Listing rows (`product`)

| Field | Meaning |
|---|---|
| `id`, `url`, `title` | The product ID, its page (`https://www.tiktok.com/shop/pdp/<id>`) and its title. |
| `imageUrl` | The product image URL. |
| `price`, `originalPrice`, `discountPercent` | The current price, the price before the discount, and the discount in percent. `discountPercent` is left out when there is no discount. |
| `currency`, `currencySymbol` | `USD` and `$`. |
| `rating`, `soldCount` | The product rating and the units sold. A row leaves out a rating that TikTok Shop doesn't show on it. |
| `shopMeta` | The shop's `id` and `name` on search rows; only its `id` on store rows. |
| `categories` | The product's categories. |
| `trustLabel` | Search rows only: a badge such as `blue_v`, `most_loved` or `best_seller`, when the product has one. |
| `searchPosition` | Search rows: the position in the keyword's results, starting at `0`. |
| `searchKeyword`, `inputKeyword` | Search rows: the keyword that found the product. |
| `inputShopUrl` | Store rows: the store URL that listed the product. |

## Product records (`productDetail`)

| Field | Meaning |
|---|---|
| `id`, `url`, `title` | As on listing rows. |
| `description` | The product description, when TikTok Shop provides one. |
| `images` | Product image URLs. |
| `price`, `originalPrice`, `discountPercent`, `currency`, `currencySymbol`, `soldCount` | As on listing rows. |
| `rating`, `reviewCount` | The product rating and the number of reviews. |
| `specifications` | `name` and `value` pairs, when TikTok Shop provides them. |
| `variants` | The option names and their values, such as `Color` with `Black` and `White`. |
| `skus` | One entry per purchasable variant: `id`, `name`, `price`, `originalPrice`, `currency`, `stock` and `purchaseLimit`. |
| `shopMeta` | The shop's `id`, `name`, `logoUrl`, `productCount` and `rating`. |
| `isVerifiedSeller` | A verified-seller flag, when TikTok Shop provides it. |
| `categoryPath` | On some records: the full category path. |
| `shipping` | When TikTok Shop provides it: `name`, `fee`, `currency`, `freeShipping`, `deliveryMinDays`, `deliveryMaxDays` and `leadTime`. |
| `relatedVideos` | Creator videos linked to the product, with `playCount` and `likeCount`; `isAffiliate` marks affiliate creators. The README's sample also shows `id`, `url`, `title`, `durationSec`, `createTime`, `authorId`, `authorName` and `authorUrl`. |
| `inputProductUrl` | The product URL, exactly as it was given. |

## Reviews (`review`)

| Field | Meaning |
|---|---|
| `id`, `productId` | The review ID and the reviewed product's ID. |
| `rating`, `text` | The reviewer's rating and the review text. |
| `createTime`, `createDate` | The publish time in Unix seconds, and the same moment as a `YYYY-MM-DD` date. |
| `skuSpecification` | The SKU bought, such as `Color: Black`. |
| `images` | Review photo URLs. |
| `isVerifiedPurchase`, `isIncentivized` | Whether the reviewer bought the product, and whether the review was marked as incentivized. |
| `authorMeta` | The reviewer's `name`, and an `avatar` URL that is signed and expires. |
| `inputProductUrl` | The product URL, exactly as it was given. |

## Seen in samples, undocumented

`labels` (as `["Free shipping"]`) and `hasVideo` on search rows, `category` and `categoryId` on
product records, and `country` and `authorMeta.id` on reviews appear in the README's samples
without a description. Check a run of your own before relying on them.

## Example: search row (made-up values)

```json
{
  "type": "product",
  "id": "1700000000000000001",
  "url": "https://www.tiktok.com/shop/pdp/1700000000000000001",
  "title": "Example wireless earbuds with charging case",
  "imageUrl": "https://example.com/product-1.jpg",
  "price": 24.99,
  "originalPrice": 31.99,
  "discountPercent": 22,
  "currency": "USD",
  "currencySymbol": "$",
  "rating": 4.6,
  "soldCount": 1250,
  "shopMeta": { "id": "7400000000000000001", "name": "Example Store" },
  "categories": ["Electronics", "Audio"],
  "searchPosition": 0,
  "searchKeyword": "wireless earbuds",
  "inputKeyword": "wireless earbuds"
}
```

## Example: store row (made-up values, trimmed)

```json
{
  "type": "product",
  "id": "1700000000000000002",
  "url": "https://www.tiktok.com/shop/pdp/1700000000000000002",
  "title": "Example phone case with stand",
  "price": 12.99,
  "currency": "USD",
  "soldCount": 480,
  "shopMeta": { "id": "7400000000000000001" },
  "inputShopUrl": "https://www.tiktok.com/shop/store/example-store/7400000000000000001"
}
```

## Example: product record (made-up values, trimmed)

```json
{
  "type": "productDetail",
  "id": "1700000000000000001",
  "url": "https://www.tiktok.com/shop/pdp/1700000000000000001",
  "title": "Example wireless earbuds with charging case",
  "description": "An example product description.",
  "images": ["https://example.com/product-1.jpg"],
  "price": 24.99,
  "originalPrice": 31.99,
  "discountPercent": 22,
  "currency": "USD",
  "soldCount": 1250,
  "specifications": [{ "name": "Brand", "value": "Example" }],
  "rating": 4.6,
  "reviewCount": 320,
  "variants": [{ "name": "Color", "values": ["Black", "White"] }],
  "skus": [
    { "id": "1700000000000000101", "name": "Black", "price": 24.99, "originalPrice": 31.99, "currency": "USD", "stock": 500, "purchaseLimit": 5 }
  ],
  "shopMeta": {
    "id": "7400000000000000001",
    "name": "Example Store",
    "logoUrl": "https://example.com/shop-logo.jpg",
    "productCount": 40,
    "rating": 4.7
  },
  "shipping": {
    "name": "Standard shipping",
    "fee": 0,
    "currency": "USD",
    "freeShipping": true,
    "deliveryMinDays": 4,
    "deliveryMaxDays": 6
  },
  "relatedVideos": [
    {
      "id": "7400000000000000201",
      "url": "https://www.tiktok.com/@example_creator/video/7400000000000000201",
      "durationSec": 30,
      "playCount": 15000,
      "likeCount": 900,
      "authorName": "Example Creator",
      "isAffiliate": true
    }
  ],
  "inputProductUrl": "https://www.tiktok.com/shop/pdp/1700000000000000001"
}
```

## Example: review (made-up values)

```json
{
  "type": "review",
  "id": "7500000000000000001",
  "productId": "1700000000000000001",
  "skuSpecification": "Color: Black",
  "rating": 5,
  "text": "An example review text.",
  "createTime": 1791288000,
  "createDate": "2026-10-06",
  "images": [],
  "isVerifiedPurchase": true,
  "isIncentivized": false,
  "authorMeta": { "id": "6600000000000000001", "name": "Example buyer" },
  "inputProductUrl": "https://www.tiktok.com/shop/pdp/1700000000000000001"
}
```

## Numbers worth deriving

- **Best-sellers:** rank by `soldCount` within a keyword or store. To see what is moving now,
  compare the same `id` across scheduled runs.
- **Price position:** the median `price` and `discountPercent` per keyword or shop. Use the median,
  because a few outliers skew the mean.
- **Sales value:** `price × soldCount` is only a rough proxy, because prices and discounts change
  over time. Label it as an estimate.
- **Stock:** the sum of `skus[].stock` per product, and the SKUs running low.
- **Creator activity:** the number of `relatedVideos`, the share with `isAffiliate`, and the top
  videos by `playCount`.
- **Review health:** the rating distribution, the shares of `isVerifiedPurchase` and
  `isIncentivized`, and reviews per month from `createDate`.
