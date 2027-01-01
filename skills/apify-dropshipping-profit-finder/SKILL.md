---
name: apify-dropshipping-profit-finder
description: Find AliExpress products to dropship and work out the money before listing them - product price plus shipping to the buyer's country, landed cost, suggested selling price, profit per sale and margin, sorted by real order counts. Then check a short list in depth - every variant's price and stock, shipping method and delivery days per country. Use when the user says "find products to dropship", "what is my profit if I sell this from AliExpress", "winning products for dropshipping", "what does shipping to Germany cost for this AliExpress product", "landed cost from AliExpress", "which of these AliExpress products has the best margin", or "can this product be delivered in under 15 days". Not for finding the factory on 1688 or Alibaba (use apify-cross-border-sourcing), for price-drop alerts (use apify-price-drop-tracker), or for placing orders.
author: Serenido
author_url: https://github.com/serenido
metadata:
  category: data-extraction
  keywords: "dropshipping, aliexpress, winning-products, landed-cost, profit-margin, profit-calculator, shipping-cost, delivery-time, product-research, shopify, ecommerce, apify"
---

# Dropshipping profit finder: from a product idea to profit per sale

Turn "what should I sell?" into one table: products with real order counts, what each one costs delivered to the buyer's country, and what is left after the product and the shipping are paid.

Disclosure: both routed Actors are paid community Actors on the Apify Store, built by this skill's author, who earns from their use. No referral or tracking parameters are used.

## Example prompts

Prompts this skill handles:

- "Find 20 phone holders I can dropship to Germany and show me the profit per sale at 2.5 times my cost."
- "Which portable blenders on AliExpress have 1,000+ orders, 4.5+ stars and arrive in the US within 15 days?"
- "Here are 5 AliExpress links. What does each variant cost delivered to France?"

Out of scope (the boundary):

- "Find the factory for this product on 1688." Use `apify-cross-border-sourcing`.
- "Tell me when the price drops." Use `apify-price-drop-tracker`.
- "How much will I earn per month?" Order counts are AliExpress sales, not a forecast for the user's shop. Say so.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| A niche or keyword, wants products with profit | `serenido/aliexpress-dropshipping` | community | landed cost, suggested price, profit, margin |
| AliExpress links or product ids | `serenido/aliexpress-product-details` | community | every variant with price and stock, shipping fee and delivery days to 89 countries |

## Workflow

### Step 1: Ask for the two things that change the result

The buyer's country (`shipTo`) and the currency. Shipping cost and delivery days are different for every country. If the user gives no country, ask; do not silently use US.

### Step 2: State the cost, then run a small first search

`serenido/aliexpress-dropshipping` costs $0.004 per saved product on the free plan (20 products = $0.08, January 2027). Check the current price on the Store page. Ask first when a run can go over $1.

```bash
apify actors call "serenido/aliexpress-dropshipping" \
  -i '{"keywords":["phone holder"],"productsPerKeyword":20,"shipTo":"DE","currency":"EUR","markup":2.5,"sortBy":"orders","minOrders":500,"minRating":4.5,"skipNewShopperDeals":true}' \
  --json --user-agent apify-awesome-skills/apify-dropshipping-profit-finder 2>/dev/null
```

`markup` is the selling price divided by the landed cost. `skipNewShopperDeals` leaves out first-order prices that the user will not get on later orders.

### Step 3: Read the rows

```bash
apify datasets get-items DATASET_ID --format json \
  --user-agent apify-awesome-skills/apify-dropshipping-profit-finder 2>/dev/null
```

| Field | Meaning |
|---|---|
| `price`, `shippingFee`, `landedCost` | product, shipping to `shipTo`, and both together |
| `suggestedPrice`, `profitPerSale`, `marginPct` | calculated from `markup`, not a market price |
| `orders`, `rating`, `reviewCount` | proof that the product sells and holds up |
| `deliveryDaysMin`, `deliveryDaysMax` | delivery window to `shipTo` |
| `costBasis`, `priceNote` | which price the cost is built on, and any warning about it |
| `inStock`, `totalStock`, `skuCount` | stock and number of variants |

Filter on `deliveryDaysMax` yourself when the user names a delivery limit.

### Step 4: Check the best 3 to 5 in depth

```bash
apify actors call "serenido/aliexpress-product-details" \
  -i '{"productUrls":["https://www.aliexpress.com/item/1005006994627477.html"],"shipTo":"DE","currency":"EUR"}' \
  --json --user-agent apify-awesome-skills/apify-dropshipping-profit-finder 2>/dev/null
```

$0.001 per product plus $0.002 per run. Look at the price of each variant: the lowest price often belongs to an accessory or the smallest size, and the profit of Step 2 is only true for the variant that the user will really sell.

### Step 5: Deliver

One table, best profit first: product, orders, rating, landed cost, suggested price, profit per sale, delivery days, link. Under it, always say that ads, payment fees, returns and import tax are not included.

## Cost guardrails

- Start with 10 to 20 products per keyword. 5 keywords with 300 products each = 1,500 rows = $6.
- Filters run before rows are saved, so a strict filter costs less, not more.
- Products that cannot be shipped to the country, are out of stock or show no shipping cost are skipped and not charged.

## Troubleshooting

- **Fewer products than asked:** the filters or the country removed them. The run's status message says how many were skipped and why. Lower `minOrders` first, then `minRating`.
- **Empty dataset:** use a broader keyword in plain words ("phone holder", not a brand or model), or check that `shipTo` is right. Report it; do not invent products.
- **A row with `status` other than `ok`** from `serenido/aliexpress-product-details`: the product is gone, is not sold in that country, or could not be read. Say so for that link and continue with the others.
- **A run fails with "AliExpress kept refusing":** a temporary block, not charged. Run the same input once more a few minutes later.
- **`unavailable_in_region`:** AliExpress does not sell this product to the chosen country. Only send links from a Step 2 run with the same `shipTo`.
- **Price differs from the website:** AliExpress shows other prices per country, currency and for new shoppers. Compare with the same `shipTo` and `currency`.
