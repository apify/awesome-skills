---
name: apify-swiggy-scraper
description: "Swiggy restaurant and menu data as clean rows. Search restaurants by keyword and location, fetch full menus, or monitor for new and changed listings. Pay only for results. Uses the Apify Actor redomic/swiggy-scraper. Use when the user asks to 'swiggy scraper', 'swiggy restaurant scraper', 'swiggy menu scraper', or wants Swiggy Scraper results as structured JSON or CSV."
metadata:
  category: data-extraction
  keywords: "swiggy scraper, swiggy restaurant scraper, swiggy menu scraper"
author: Redomic
author_url: https://apify.com/redomic
---

# Swiggy Scraper

Swiggy restaurant and menu data as clean rows. Search restaurants by keyword and location, fetch full menus, or monitor for new and changed listings. Pay only for results.

Disclosure: the routed Actor, `redomic/swiggy-scraper`, is built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "Get Swiggy Scraper results for mode search; query pizza; location Bangalore; maxItems 10"
- "Get Swiggy Scraper results for mode search; query biryani; location Mumbai; maxItems 15"
- "Get Swiggy Scraper results for mode search; query burger; location Delhi; maxItems 12"

Out of scope (the boundary):

- Personal contact data or logged-in content: this Actor reads public pages only.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via `apify login`, the `APIFY_TOKEN` environment variable, or a token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Workflow

1. Map the request onto the input fields below; fetch the live schema for anything unusual.
2. Run the Actor and read its dataset. Rows with a `_status` field are per-input status rows, not data.
3. Deliver a count, a short table of the key fields, and the dataset link or an export.

## Input

- `mode` (string): What to do. 'search' finds restaurants by keyword and location. 'detail' returns menu items for specific restaurant IDs or Swiggy URLs. 'monitor' returns only restaurants that are new, changed, or rem
- `query` (string): Keyword to search for, for example 'pizza', 'biryani', or 'burger'. Used in search and monitor modes.
- `location` (string): City name (for example 'Bangalore', 'Mumbai', 'Delhi') or 'lat,lng' coordinates. Used to find restaurants that deliver to this area.
- `lat` (number): Optional latitude. When set with Longitude, overrides Location.
- `lng` (number): Optional longitude. When set with Latitude, overrides Location.
- `restaurantIds` (array): Restaurant IDs or Swiggy restaurant URLs to fetch menus for in detail mode. Also accepted as comma-separated text.
- `maxItems` (integer): Maximum number of result rows to return.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Swiggy Scraper | `redomic/swiggy-scraper` | community | swiggy scraper |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Calling the Actor

    apify actors call "redomic/swiggy-scraper" \
      -i '{"mode": "search", "query": "pizza", "location": "Bangalore", "maxItems": 20}' \
      --json \
      --user-agent apify-awesome-skills/apify-swiggy-scraper \
      2>/dev/null

    apify actors info "redomic/swiggy-scraper" --input --json \
      --user-agent apify-awesome-skills/apify-swiggy-scraper 2>/dev/null

    apify datasets get-items "DATASET_ID" --format json \
      --user-agent apify-awesome-skills/apify-swiggy-scraper 2>/dev/null
