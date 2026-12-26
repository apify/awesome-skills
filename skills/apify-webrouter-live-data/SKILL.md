---
name: apify-webrouter-live-data
description: "Find, inspect and run Apify Store Actors from the WebRouter CLI or Python library, for agents and apps that already use WebRouter for web search and page extraction. Three steps on one Apify token: search the Store for an Actor, read its live input schema, example input and pricing, then run it with a spend cap (maxTotalChargeUsd, maxItems) and get the dataset items back as JSON records. Routes Google Maps places to compass/crawler-google-places and Google results pages to apify/google-search-scraper, and any other site to the Actor a Store search finds. Use when the user says get structured data from a site with Apify through WebRouter, run an Apify Actor from webrouter, webrouter live-data with Apify, scrape Google Maps or Google results from a WebRouter agent, or wants Apify records in a pipeline that already calls WebRouter. Runs are billed to the user's Apify account; the skill's author maintains WebRouter (see Disclosure)."
author: Yogev Heskia
author_url: https://github.com/yogev-nimble
license: Apache-2.0
metadata:
  category: data-extraction
  keywords: "webrouter, live-data, actor-search, input-schema, spend-cap, google-maps, google-search, serp, structured-data, python, cli, agents, web-scraping"
---

# Apify Actors through WebRouter live data

Run Apify Store Actors from [WebRouter](https://github.com/Nimbleway/webrouter), an open-source Python library, CLI and MCP server for web search, extraction and live data. Its `live_data` methods put the Apify Store behind three commands: find an Actor, read what it takes, run it. A run calls Apify's synchronous run endpoint and returns the run's dataset items as records. Use this skill when the agent or app already uses WebRouter, so Apify data arrives through the same tool and the same JSON shape as its other web calls.

**Disclosure:** the author of this skill maintains WebRouter (open source, Apache-2.0). No Actor routed here is built by the author, and no link carries an affiliate or referral parameter.

## Example prompts

Prompts this skill handles:

- "Using webrouter, get 20 coffee shops in Austin from Google Maps with their ratings and addresses."
- "Find an Apify Actor that scrapes Zillow listings, show me what input it needs and what it costs, then run it for one ZIP code."
- "Pull the first page of Google results for 'vector database benchmarks' as JSON through webrouter live-data."

Out of scope (the boundary):

- Plain web search or reading one page. Use `webrouter search` and `webrouter extract`, which have a free keyless tier and need no Apify token.
- Actor runs that take longer than 300 seconds, such as a whole-site crawl. The synchronous run endpoint stops waiting at 300 seconds and answers 408. Start those with `apify actors call` and read the dataset afterwards.
- Building, deploying or editing Actors. See the actor-development skills in this repository.

## Prerequisites

- Apify account ([sign up](https://apify.com)) and an `APIFY_TOKEN` environment variable with a token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations). WebRouter sends it as an `Authorization: Bearer` header to `api.apify.com` and never puts it in a URL.
- WebRouter 0.17 or later: `pip install "webrouter>=0.17"` (or `uv tool install webrouter`). Check with `webrouter live-data --help`.
- Searching the Store and describing an Actor bill nothing. Only `live-data run` starts a billed Actor run.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Places from Google Maps: name, address, rating, phone, website | `compass/crawler-google-places` | apify | A search term plus a place, such as "coffee in Austin" |
| Google results pages for a query: organic results, ads, related questions | `apify/google-search-scraper` | apify | One page of results per query |
| Any other site (Zillow, Booking, TikTok, a job board) | the Actor a Store search returns | apify or community | Search first, then check its schema, pricing and recent runs |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

How to choose:

1. The user names Google Maps or local businesses: `compass/crawler-google-places`.
2. The user wants a search engine results page as data: `apify/google-search-scraper`.
3. Anything else: search the Store with the site and the kind of page (`"zillow listings"`, `"booking hotel reviews"`) and pick an Apify-maintained Actor when there is one; otherwise the result whose description matches the page the user wants.

## Workflow

### 1. Find an Actor

```bash
webrouter live-data sources -p apify -q "google maps" --limit 5 --pretty
```

The query goes to the Apify Store's own search, in its relevance order. Each source's `name` is the Actor ID as `username~name` (`username/name` is accepted everywhere too), with `extra.title` and `description` beside it. Page further with `--offset`.

### 2. Read its input schema, example input and pricing

```bash
webrouter live-data source compass/crawler-google-places -p apify --pretty
```

- `input_schema` is the Actor's live input schema, read from its default build. Build the input from it; do not guess field names.
- `samples[0].input` is the Actor's own example input, a safe first call to adapt.
- `extra.pricing_infos` is the Actor's pricing, including the price per event for pay-per-event Actors. Estimate the cost of the run from it and tell the user before running.

### 3. Run it with a spend cap

```bash
webrouter live-data run compass/crawler-google-places -p apify \
  --inputs '{"searchStringsArray": ["coffee"], "locationQuery": "Austin, Texas", "maxCrawledPlacesPerSearch": 20}' \
  --option maxTotalChargeUsd=0.25 \
  --option maxItems=20
```

```bash
webrouter live-data run apify/google-search-scraper -p apify \
  --inputs '{"queries": "vector database benchmarks", "maxPagesPerQuery": 1}' \
  --option maxTotalChargeUsd=0.05
```

- `--inputs` is the Actor's input, sent to Apify untouched. Use `--inputs @input.json` for a long one.
- Every `--option` goes to the run's query string: `maxTotalChargeUsd` caps what a pay-per-event run may charge, `maxItems` caps the dataset items, and `memory`, `timeout` and `build` work as in Apify's API. Always set `maxTotalChargeUsd` on a pay-per-event Actor.
- `-p apify` keeps every call on Apify even when the machine has keys for other WebRouter vendors.

The output is one JSON object: `records` holds one dict per dataset item with the Actor's own field names, `data` the first record, and `provider` is `apify`. Add `--raw` to keep Apify's untouched response beside it.

### 4. Deliver

Report the Actor run, the number of records, the fields the user asked for, and the cost cap that applied. For a spreadsheet, write `records` to CSV or point the user to the run's dataset in Apify Console, which exports CSV and Excel.

## From Python

The same three calls in the library, for an app or agent that already builds a `WebRouter`:

```python
from web_router import WebRouter

with WebRouter() as router:  # reads APIFY_TOKEN
    page = router.live_data_sources(provider="apify", query="google maps", limit=5)
    source = router.live_data_source("compass~crawler-google-places", provider="apify")
    print(source.input_schema, source.extra.get("pricing_infos"))
    result = router.live_data(
        "compass~crawler-google-places",
        {"searchStringsArray": ["coffee"], "locationQuery": "Austin, Texas", "maxCrawledPlacesPerSearch": 20},
        provider="apify",
        provider_options={"maxTotalChargeUsd": 0.25, "maxItems": 20},
    )
    for place in result.records:
        print(place.get("title"), place.get("totalScore"), place.get("address"))
```

To pass the token explicitly instead of reading the whole environment, build the router with `WebRouter(provider_config={"apify": {"api_key": token}}, use_environment=False)`.

WebRouter's MCP server (`web-router-mcp`) exposes the same three calls as the tools `live_data_sources`, `live_data_source` and `live_data`. See [WebRouter live data](https://docs.webrouter.net/live-data).

## Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `ConfigurationError`, exit status 3: no API key for provider 'apify' | `APIFY_TOKEN` is not set in this process | Export `APIFY_TOKEN` and run again |
| `LiveDataSourceNotFoundError` | The Actor ID is wrong or the Actor is not public | Search again with `live-data sources -p apify -q ...` and copy `name` |
| `ProviderError` with Apify's 400 message | The input does not match the Actor's schema | Re-read `input_schema` and start from `samples[0].input` |
| `ProviderError` with a 408 | The run took longer than 300 seconds | Lower `maxItems` or the Actor's own limit, or start the run with `apify actors call` and read the dataset later |
| `records` is empty | The Actor finished with an empty dataset | Check the search term and location; some Actors need a full URL rather than a keyword |

- `fetched_at` is always `null` for Apify: Apify documents no per-item scrape time, so WebRouter does not invent one. Use the Actor's own timestamp fields where it has them.
- Requests from WebRouter carry WebRouter's own HTTP user agent, not an `apify-awesome-skills/...` one.
- For pricing models, confirmation thresholds and recovery from failed runs, see the [ultimate-scraper gotchas](https://github.com/apify/agent-skills/blob/main/skills/apify-ultimate-scraper/references/gotchas.md).
