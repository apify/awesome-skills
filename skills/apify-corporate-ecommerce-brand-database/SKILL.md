---
name: apify-corporate-ecommerce-brand-database
description: Query incorporated Shopify, Shopify Plus, and WooCommerce brands by business model (DTC, B2B wholesale, dropshipper), installed SaaS app stack, niche, country, or corporate role emails via Apify Actor mellowbot/corporate-ecommerce-brand-database.
metadata:
  version: "1.0"
  keywords: "apify, ecommerce, shopify, shopify-plus, woocommerce, saas-app-stack, klaviyo, b2b-leads, dtc-brands, corporate-data"
---

# Corporate E-Commerce Brand & App-Stack Database

Query incorporated Shopify, Shopify Plus, and WooCommerce storefronts filtered by installed SaaS apps (`Klaviyo`, `Recharge`, `Gorgias`, `Yotpo`, `Triple Whale`), business model (`OWN_BRAND_DTC`, `B2B_WHOLESALE`, `DROPSHIPPER`), sub-niche, country, or generic department role emails.

## Prompts this skill handles

- "Find 25 incorporated Shopify Plus DTC brands using Klaviyo and Recharge."
- "Export Shopify and WooCommerce B2B wholesale companies with generic wholesale or info emails."
- "Compare SaaS app stacks across direct-to-consumer Shopify brands in the US."

## Out of scope

- Live single-page checkout scraping or real-time product SKU inventory tracking.
- Personal consumer emails, private phone numbers, or unincorporated sole-trader contacts (excluded at ingestion).

## Cost & Billing Disclosure (Paid Pay-Per-Event)

This skill calls the author-maintained paid Pay-Per-Event Actor `mellowbot/corporate-ecommerce-brand-database`:

- **Actor start (`apify-actor-start`):** `$0.005` per batch run.
- **Per record (`brand-record`):** `$0.004` (`$4.00` per 1,000 records; platform compute is absorbed by the Actor creator).
- **Spend caps:** Always start with a small `maxResults` (`20` to `50`) and pass `maxTotalChargeUsd` (for example `0.25`) so the run stops cleanly before exceeding your budget. Confirm with the user before running queries above `100` records.
- **Zero-charge MCP discovery:** Standby MCP `initialize`, `tools/list`, `prompts/list`, and `resources/list` incur `$0`.

## Prerequisites

- Apify account authenticated via `apify login` (Apify CLI) or the `APIFY_TOKEN` environment variable. Never paste tokens into URLs or command arguments.
- Optional MCP connection: `https://mcp.apify.com?tools=mellowbot/corporate-ecommerce-brand-database` or immutable Standby URL `https://mrTHhreuuBNgcAaIQ.apify.actor/mcp`.

## Workflow

1. Clarify the user's filter criteria before triggering a paid run:
   - `platforms`: `["shopify", "shopify_plus", "woocommerce"]`
   - `businessModels`: `["OWN_BRAND_DTC", "B2B_WHOLESALE", "DROPSHIPPER"]`
   - `requiredApps`: array of installed SaaS app names (e.g., `["Klaviyo", "Recharge"]`)
   - `verifiedCorporateOnly`: `true` to require verified legal entities (LLC, Inc., Ltd., GmbH, SAS, B.V.)
   - `requireRoleEmail`: `true` when generic department inboxes (`wholesale@`, `info@`, `press@`) are needed
   - `maxResults`: bounded integer (default `25` for initial previews)
2. Run a small preview first using Apify CLI (Option A) or MCP (Option B).
3. Inspect the returned row count and columns (`domain`, `brand_name`, `platform`, `business_model`, `app_stack_json`, `legal_entity_name`), then ask the user if they want to widen filters or raise `maxResults`.

## How to Run

### Option A: Apify CLI (Recommended)

~~~bash
apify actors call "mellowbot/corporate-ecommerce-brand-database" \
  -i '{"platforms":["shopify","shopify_plus"],"businessModels":["OWN_BRAND_DTC"],"requiredApps":["Klaviyo","Recharge"],"verifiedCorporateOnly":true,"maxResults":25}' \
  --max-total-charge-usd 0.25 \
  --json \
  --user-agent apify-awesome-skills/apify-corporate-ecommerce-brand-database \
  2>/dev/null
~~~

### Option B: Streamable HTTP MCP (`query_ecommerce_brands`)

~~~json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "query_ecommerce_brands",
    "arguments": {
      "platforms": ["shopify_plus"],
      "businessModels": ["OWN_BRAND_DTC"],
      "requiredApps": ["Klaviyo"],
      "verifiedCorporateOnly": true,
      "maxResults": 20
    }
  }
}
~~~

## Caveats & Troubleshooting

- **Zero rows returned:** Drop one restrictive filter (such as `requireRoleEmail` or a multi-app `requiredApps` combination) and retry with `maxResults: 25`.
- **Payload size in Standby mode:** Standby HTTP `/query` responses stay under `200 KB` before billing for Clay and spreadsheet cell compatibility; use batch runs for large exports.
- **Compliance:** Returns corporate storefront metadata and generic corporate role inboxes only.
