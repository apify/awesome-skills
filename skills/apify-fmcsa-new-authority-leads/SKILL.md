---
name: apify-fmcsa-new-authority-leads
description: "Get newly granted FMCSA trucking authorities as CRM-ready leads. Filter by state, fleet size, cargo, and authority type. Monitor mode reports new, changed, and removed carriers since the last run. Uses the Apify Actor redomic/fmcsa-new-authority-leads. Use when the user asks to 'fmcsa new authority', 'new trucking authority leads', 'fmcsa carrier leads', or wants FMCSA New Authority Leads results as structured JSON or CSV."
metadata:
  category: data-extraction
  keywords: "fmcsa new authority, new trucking authority leads, fmcsa carrier leads, fmcsa new authority leads"
author: Redomic
author_url: https://apify.com/redomic
---

# FMCSA New Authority Leads

Get newly granted FMCSA trucking authorities as CRM-ready leads. Filter by state, fleet size, cargo, and authority type. Monitor mode reports new, changed, and removed carriers since the last run.

Disclosure: the routed Actor, `redomic/fmcsa-new-authority-leads`, is built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "Get FMCSA New Authority Leads results for mode search; state TX; daysBack 7; maxItems 10"
- "Get FMCSA New Authority Leads results for mode search; state CA; daysBack 7; maxItems 10"
- "Get FMCSA New Authority Leads results for mode search; state FL; daysBack 7; maxItems 10"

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

- `mode` (string): search returns newly granted authorities, detail looks up USDOT or MC numbers you provide, monitor reports new, changed and removed authorities since the last run.
- `daysBack` (integer): Include carriers whose operating authority was granted in the last N days. Default 7 gives a weekly lead list. Used in search and monitor modes.
- `sinceDate` (string): Optional ISO date (YYYY-MM-DD). When set, only authorities granted on or after this date are returned. Overrides daysBack when provided.
- `state` (string): Two-letter US state code to filter by physical state, for example TX or CA. Leave empty for all states.
- `query` (string): For detail mode: one or more USDOT or MC/MX/FF numbers separated by commas or spaces. In search mode, leave empty to use the new-authority feed.
- `authorityType` (string): Filter by operating authority type. Any returns all types.
- `minPowerUnits` (integer): Keep carriers with at least this many power units. 0 means no minimum.
- `maxPowerUnits` (integer): Keep carriers with no more than this many power units. 0 means no maximum.
- `cargo` (string): Filter by cargo type from the FMCSA census. Blank means any cargo.
- `maxItems` (integer): Maximum number of lead rows to return. You are charged per delivered lead row.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| FMCSA New Authority Leads | `redomic/fmcsa-new-authority-leads` | community | fmcsa new authority |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Calling the Actor

    apify actors call "redomic/fmcsa-new-authority-leads" \
      -i '{"mode": "search", "daysBack": 7, "authorityType": "any", "minPowerUnits": 0, "maxPowerUnits": 0, "maxItems": 100}' \
      --json \
      --user-agent apify-awesome-skills/apify-fmcsa-new-authority-leads \
      2>/dev/null

    apify actors info "redomic/fmcsa-new-authority-leads" --input --json \
      --user-agent apify-awesome-skills/apify-fmcsa-new-authority-leads 2>/dev/null

    apify datasets get-items "DATASET_ID" --format json \
      --user-agent apify-awesome-skills/apify-fmcsa-new-authority-leads 2>/dev/null
