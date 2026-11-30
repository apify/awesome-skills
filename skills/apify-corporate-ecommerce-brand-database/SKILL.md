---
name: corporate-ecommerce-brand-database
description: Query incorporated Shopify and WooCommerce brands by business model plus installed SaaS app stack via Apify Actor `mellowbot/corporate-ecommerce-brand-database`.
---

# Corporate E-Commerce Brand & App-Stack Database

Query incorporated Shopify, Shopify Plus, or WooCommerce storefronts filtered by installed SaaS tools (`Klaviyo`, `Recharge`, `Gorgias`, `Yotpo`, `Triple Whale`), business model (`OWN_BRAND_DTC`, `B2B_WHOLESALE`, `DROPSHIPPER`), sub-niche, country, or generic department role emails.

## Cost & Billing Disclosure (Paid Pay-Per-Event)

This skill invokes the paid Apify Pay-Per-Event (PPE) Actor `mellowbot/corporate-ecommerce-brand-database`:
- **Actor start:** `$0.005` per batch run.
- **Per record returned (`brand-record`):** `$0.004` (`$4.00` per 1,000 verified brand records; platform compute is absorbed by the Actor creator).
- **Spend guardrails:** Always set `maxResults` in the Actor input (for example `25` or `50`) and set `maxTotalChargeUsd` on the Apify run request (for example `0.25`) so the Actor stops cleanly before exceeding your budget.
- **Zero-charge discovery:** Standby MCP `initialize` plus `tools/list`, `prompts/list`, and `resources/list` incur `$0`.

## Prerequisites

- An Apify API token stored in `APIFY_TOKEN` (never hardcode tokens in prompts or scripts).
- Optional: Apify MCP Server URL `https://mcp.apify.com?tools=mellowbot/corporate-ecommerce-brand-database` or immutable Standby MCP endpoint `https://mrTHhreuuBNgcAaIQ.apify.actor/mcp`.

## Workflow

1. Confirm the user's target criteria before running a paid query:
   - `platforms`: `["shopify", "shopify_plus", "woocommerce"]`
   - `businessModels`: `["OWN_BRAND_DTC", "B2B_WHOLESALE", "DROPSHIPPER"]`
   - `requiredApps`: e.g., `["Klaviyo", "Recharge"]`
   - `verifiedCorporateOnly`: `true` (enforces LLC, Ltd, Inc, or GmbH legal entity filtering)
   - `requireRoleEmail`: `true` when generic department inboxes (`wholesale@`, `info@`, `press@`) are needed
   - `maxResults`: bounded integer (default to `25` for initial previews)
2. Execute via Apify API (`POST /v2/acts/mellowbot~corporate-ecommerce-brand-database/run-sync-get-dataset-items?maxTotalChargeUsd=0.25`) or call the MCP tool `query_ecommerce_brands`.
3. Present returned domains alongside brand names, business models, app stacks, and legal entity fields in a concise table noting the exact record count returned.

## Example Input (Bounded Preview)

```json
{
  "platforms": ["shopify", "shopify_plus"],
  "businessModels": ["OWN_BRAND_DTC"],
  "requiredApps": ["Klaviyo", "Recharge"],
  "verifiedCorporateOnly": true,
  "maxResults": 25
}
```

## Example MCP Tool Call

```json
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
```

## Compliance Notes

- Returns corporate storefront records and generic corporate role inboxes only; natural-person personal emails and private phone numbers are excluded at ingestion.
- Standby HTTP `/query` responses stay under 200 KB before billing to remain compatible with spreadsheet and Clay HTTP cells.
