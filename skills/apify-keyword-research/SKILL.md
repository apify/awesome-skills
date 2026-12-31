---
name: apify-keyword-research
description: Do keyword research with real Google numbers from an AI assistant. Looks up monthly search volume, CPC, competition and a 12 to 48 month trend for a keyword list in any country and language, expands a seed into related keywords with the same metrics, and collects the long-tail searches and questions people type into Google, YouTube and Bing. Returns one exact number per keyword, not a range, and needs no Google Ads account. Use when the user asks for search volume, keyword volume, keyword research, keyword ideas, long-tail keywords, "how many people search for X", CPC for a keyword list, which of these topics is searched most, questions people ask about a topic, a content plan from one seed keyword, or seasonality of a keyword. Not for keyword difficulty, backlinks, competitor keywords or rank tracking.
author: Aitor Sánchez (routed Actors are built by the author; no affiliate or referral parameters)
author_url: https://github.com/aitorsm
license: MIT
metadata:
  version: "1.0"
  category: data-extraction
  keywords: "apify, keyword-research, search-volume, cpc, seo, long-tail-keywords, keyword-ideas, google-keyword-planner, content-planning, mcp"
---

# Keyword Research: Search Volume, CPC and Long-Tail Ideas

Answer "what do people search for, and how often?" with numbers. This skill picks the right Actor for the question, estimates the cost before spending, runs it and returns a table the user can act on.

## Example prompts

Prompts this skill handles:

- "Get US search volume and CPC for these 30 keywords and sort them by volume."
- "Which of these blog topics get more than 1,000 searches a month in Germany, in German?"
- "I sell standing desks in the UK. Find related keywords and the questions people ask, with volumes."

Out of scope (the boundary):

- "How hard is it to rank for this keyword, and which keywords does my competitor rank for?" This skill returns demand data (volume, CPC, advertiser competition). It has no keyword difficulty, backlink, competitor or ranking data. Say so and suggest a SERP or rank-tracking tool instead.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Either the Apify MCP connector already connected in the assistant, or the Apify CLI
- CLI authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Volume, CPC and trend for keywords the user already has | `aitorsm/keyword-volume` (mode `metrics`) | community | Lists of any size. One row per keyword |
| Related keywords for a seed, each with volume and CPC | `aitorsm/keyword-volume` (mode `ideas`) | community | "Give me keyword ideas for X" where every idea needs a number |
| Long-tail searches and questions people type | `aitorsm/keyword-fanout` | community | Content plans, FAQ sections, question keywords. Volume is optional |

How to choose:

- The user gives a list: `metrics`.
- The user gives a topic and wants the biggest related terms: `ideas`.
- The user wants questions, how-to phrasing or many specific variations: `aitorsm/keyword-fanout`. Add `enrichVolume` only when the user needs numbers, because it more than doubles the price per row.

## Workflow

1. **Pin down the market.** Ask for country and language if the user did not give them. Volumes differ a lot by country, and an empty `geo` means worldwide. Do not guess a country.
2. **Pick the Actor and mode** from the routing table. If the Apify MCP tools are available, run it through the connector (see below); otherwise use the Apify CLI.
3. **Estimate the cost** as rows times price (see Cost). Tell the user the estimate. Ask for confirmation above about $5.
4. **Fetch the input schema if you need a field not shown here:**

       apify actors info "aitorsm/keyword-volume" --input --json \
         --user-agent apify-awesome-skills/apify-keyword-research 2>/dev/null

5. **Run the Actor**, then read `storage.defaultDatasetId` from the JSON it prints and fetch the rows (commands below).
6. **Deliver a table** sorted by `search_volume`, with CPC and competition. Show `null` volumes as "no data", never as 0. State the country, language and the number of rows charged.

## Run it with the Apify CLI

Volume and CPC for a list:

```bash
apify actors call "aitorsm/keyword-volume" \
  -i '{"keywords":["standing desk","ergonomic chair"],"geo":"us","language":"en"}' \
  --json \
  --user-agent apify-awesome-skills/apify-keyword-research \
  2>/dev/null
```

Related keywords for a seed, capped at 50 rows:

```bash
apify actors call "aitorsm/keyword-volume" \
  -i '{"keywords":["standing desk"],"mode":"ideas","maxIdeas":50,"geo":"gb","language":"en"}' \
  --json \
  --user-agent apify-awesome-skills/apify-keyword-research \
  2>/dev/null
```

Long-tail searches and questions, capped at 100 rows per seed:

```bash
apify actors call "aitorsm/keyword-fanout" \
  -i '{"seeds":["standing desk"],"countries":["us"],"coverage":"quick","maxKeywordsPerSeed":100,"generateArtifact":false}' \
  --json \
  --user-agent apify-awesome-skills/apify-keyword-research \
  2>/dev/null
```

Each call prints run details as JSON. Take `storage.defaultDatasetId` and fetch the rows:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-keyword-research \
  2>/dev/null
```

## Inputs that matter

`aitorsm/keyword-volume`:

- `keywords` (array, required): the list in `metrics` mode, the seeds in `ideas` mode.
- `mode`: `metrics` (default) or `ideas`.
- `maxIdeas` (default 100): cap on rows returned in `ideas` mode. This is the cost control.
- `geo`: country code or name (`us`, `gb`, `de`, `spain`). Empty means worldwide.
- `language`: language code or name (`en`, `de`, `french`). Empty means all languages.
- `historyMonths` (12 to 48, default 12): length of the monthly series, for seasonality.

`aitorsm/keyword-fanout`:

- `seeds` (array): topics to expand. Specific seeds ("email marketing for restaurants") work better than broad ones ("marketing").
- `countries` (array of codes such as `us`, `gb`, `de`) and `sources` (`google`, `youtube`, `bing`; default `google`).
- `coverage`: `quick` (about 150 keywords per seed), `standard` (about 500, the default) or `deep` (about 1,000).
- `maxKeywordsPerSeed` (default 0, no limit): keeps the most popular results first. This is the cost control.
- `enrichVolume` (default false): adds volume, CPC, competition and an opportunity score to every row.
- `generateArtifact` (default true): also writes an FAQ page from the questions. Set it to false when the user only wants the keyword list.

## Output fields

`aitorsm/keyword-volume`, one row per keyword: `keyword`, `search_volume` (average monthly searches), `cpc` (USD), `competition` (`LOW`, `MEDIUM`, `HIGH`), `competition_index` (0 to 100), `low_top_of_page_bid`, `high_top_of_page_bid` (both USD), `monthly_searches[]` (each with `year`, `month`, `monthly_searches`), `close_variants[]`, `spell`.

`aitorsm/keyword-fanout`, one row per keyword: `seed`, `keyword`, `bucket` (`question`, `longtail` and others), `intent` (`informational`, `commercial` and others), `sources[]`, `regions[]`, `best_rank`, `cluster_id`, `is_cluster_representative`. With `enrichVolume` it adds `search_volume`, `cpc`, `competition`, `competition_index` and `opportunity_score`.

To avoid near-duplicate questions in a content plan, keep only rows where `is_cluster_representative` is true.

## Cost

Both Actors charge per row returned, plus a run start fee of $0.00005. There is no subscription and no compute charge.

| Actor | Price per row | Example |
|-------|---------------|---------|
| `aitorsm/keyword-volume` | $0.012 (less on paid Apify plans) | 100 keywords: $1.20 |
| `aitorsm/keyword-fanout` | $0.005 | One seed on `quick`: about 150 rows, $0.75 |
| `aitorsm/keyword-fanout` with `enrichVolume` | $0.012 | 100 rows: $1.20 |

Set `maxIdeas` or `maxKeywordsPerSeed` on every expanding run. More cost traps and error recovery: [references/gotchas.md](references/gotchas.md).

## Run it through the Apify MCP connector

Use this route first when the Apify MCP tools are available, and always when there is no terminal (for example in a chat app). Both Actors are Server Actors: one request returns the rows in the response, with no run to wait for and no dataset to fetch.

With the standard Apify connector (`https://mcp.apify.com`), call the tool `send-server-actor-request`:

- Volume and CPC: `actor: "aitorsm/keyword-volume"`, `method: "POST"`, `path: "/volume"`, `body: {"keywords":[...],"geo":"us","language":"en"}`. Add `"includeTrend": false` when the monthly series is not needed.
- Related keywords: same Actor, `path: "/ideas"`, `body: {"seeds":[...],"maxIdeas":50,"geo":"gb","language":"en"}`.
- Long-tail searches and questions: `actor: "aitorsm/keyword-fanout"`, `method: "POST"`, `path: "/keywords"`, `body: {"seeds":[...],"maxKeywordsPerSeed":100}`, up to 10 seeds.

A connector limited to these two Actors (`https://mcp.apify.com/?tools=aitorsm/keyword-volume,aitorsm/keyword-fanout`) exposes them as the tools `aitorsm--keyword-volume` and `aitorsm--keyword-fanout`, which take the same `method`, `path` and `body`.

The prices are the same on both routes. Use the CLI run for long lists: an MCP tool response has a size limit, a dataset does not.

## Troubleshooting

- A keyword comes back with `search_volume: null`: Google reports no number for terms with negligible volume. Report "no data". Do not retry and do not switch tools.
- Fewer rows than keywords sent: duplicates and close variants are merged. Check `close_variants[]` on the returned rows.
- Numbers look too high for a local business: `geo` was left empty, so the numbers are worldwide. Run again with the country.
- The user calls the numbers "exact": they are Google's own monthly averages, which Google rounds to steps such as 880, 1,000 and 1,300. Say "Google's number", not "exact count".
