---
name: apify-internet-archive-wayback
description: "Search archive.org and the Wayback Machine for OSINT, journalism, and research with one Apify Actor (bakos_bence/internet-archive). Route plain-language asks into library search, item metadata, per-file download lists, CDX snapshot history, or closest-snapshot lookups — including collection: filters, mediaType, date windows, matchType, and snapshotOf:url@YYYYMMDD. Use when the user says Wayback Machine, Internet Archive, archive.org, find a historical snapshot of this URL, what did this page look like in 2015, OSINT robots.txt history, CDX for a domain, list files in an archive.org item, search NASA collection on archive.org, get the closest archived copy, or scrape Wayback captures. Official public Archive/Wayback APIs, no login. The routed Actor is built by this skill's author (see Disclosure)."
author: Bakos Bence
author_url: https://github.com/BenceBakos
license: Apache-2.0
metadata:
  category: data-extraction
  keywords: "internet-archive, archive.org, wayback-machine, wayback, cdx, osint, journalism, historical-snapshot, snapshot-history, robots.txt, collection-search, metadata, file-list, closest-snapshot, web-archive, research"
---

# Internet Archive and Wayback Machine

Turn a plain-language archive or Wayback request into one run of `bakos_bence/internet-archive`. One Actor covers library search, item metadata, file lists, CDX snapshot history, and closest-snapshot lookups. Routing is about picking the right **query shape** and **mode**, not picking among several Actors.

**Disclosure:** the routed Actor (`bakos_bence/internet-archive`) is built and published by the author of this skill. No affiliate or referral parameters are used on any link in this skill. Carry this disclosure into anything the skill generates, for example a report or a scheduled task that runs this Actor.

## Example prompts

Prompts this skill handles:

- "What did https://www.bbc.co.uk/ look like closest to 1 June 2015?"
- "List Wayback captures of google.com/robots.txt from 2010 to 2015, status 200 only."
- "Search the NASA collection on archive.org and give me 20 movie items sorted by downloads."
- "Pull metadata and downloadable file URLs for https://archive.org/details/the-sketch-show-s1-e3."
- "Find archive.org books about 'machine learning' in English, newest first."

Out of scope (the boundary):

- Saving a **new** live page into the Wayback Machine, or requesting a fresh crawl. This Actor only reads public Archive/Wayback APIs.
- Downloading multi‑GB media binaries into the agent workspace. Prefer dataset `downloadUrl` / `snapshotUrl` links; do not stream huge files through the agent.
- Semantic “find pages about X on the old web.” Library search and CDX are literal (keywords, Lucene, URL match types) — not topic embeddings.
- Private / dark-web / login-walled material. Public Archive APIs only.
- A competitive-intel battlecard that only needs one old homepage capture. That job can use another Wayback Actor; this skill is archive.org library search plus CDX history and closest-snapshot lookups.

## Prerequisites

- Apify account ([sign up](https://apify.com)). The free plan includes monthly platform usage; a 1-row smoke is typically under **$0.01** at Free-plan list prices.
- Authentication via `apify login`, or an `APIFY_TOKEN` environment variable (Apify Console → Settings → Integrations). Pass the token as a header or environment variable, **never** inside a URL query string.

## How to choose the query and mode

Leave `mode` at `"auto"` unless every line must force the same handler. Auto classifies each `queries[]` line:

| User need | Put in `queries` | Auto routes to | Dataset `kind` |
|-----------|------------------|----------------|----------------|
| Closest archived copy of a URL on/near a date | `snapshotOf:https://example.com/@20150601` | availability | `availability` |
| Snapshot **history** (CDX) for a URL or domain | bare URL, host, or `web.archive.org/web/...` URL | snapshots | `snapshot` |
| Known archive.org item | `https://archive.org/details/<id>` or `item:<id>` | item metadata | `item` (+ optional `file`) |
| Library keyword / Lucene search | plain words, or `collection:nasa`, or `title:…`. English books: `mediaType: "texts"`, `language: "eng"` | search | `item` |
| Force one handler for mixed lines | any of the above | set `mode` explicitly | see below |

Force modes when auto would mis-route:

| `mode` | Use when |
|--------|----------|
| `auto` | Default. Mixed query list; one classification per line. |
| `search` | Every line is a library search string (even if it looks like a host). |
| `metadata` | Every line is an item id / details URL; emit item rows. |
| `files` | Every line is an item; emit **file** rows (and skip the summary item row). |
| `snapshots` | Every line is a Wayback/CDX target (force even for odd strings). |
| `available` | Every line is a closest-snapshot lookup (same as `snapshotOf:` without the prefix). |

English library asks use `language: "eng"` (the Archive code), not the word `English`. Newest first is `sort: "publicdate desc"`. Books use `mediaType: "texts"`.

Cost traps before you run:

1. **`maxItems` caps billed rows** across all queries. Prefer `1`–`5` for a first pass.
2. **`includeFiles: true`** can multiply rows (one item → many `file` rows). Same for search + `includeFiles` / `enrichMetadata` (extra metadata fetch per hit).
3. **`matchType: "domain"`** on a busy site can produce huge CDX sets — keep `maxItems` low and prefer `filterStatus: "200"` + date window.
4. **CDX captures come oldest first.** A small `maxItems` on a multi-year window stays at the start of `dateFrom`. For `https://www.google.com/robots.txt` from 2010 to 2015, five rows were all from the first five hours of 1 January 2010. With `collapseSnapshots: true` the same five rows reached March 2010. To see how a page changed over the years, run once per year with a small `maxItems`.
5. Proxy UI is ignored. The Actor forces Apify datacenter proxy and does not use Residential.

Free-plan list prices at skill authoring time (confirm live before a large batch): **Actor start $0.005** + **$0.00149 per dataset row**. Worked smoke: 1 item row ≈ **$0.0065**. 50 CDX rows ≈ **$0.08**. Silver/Gold Store discounts reduce the result event; always re-check with `actors info` below.

## Run it with the Apify CLI

Closest snapshot near a date (`availability` row with `snapshotUrl` when found):

```bash
apify actors call "bakos_bence/internet-archive" -i '{"queries":["snapshotOf:https://www.bbc.co.uk/@20150601"],"mode":"auto","maxItems":1}' \
  --json \
  --user-agent apify-awesome-skills/apify-internet-archive-wayback \
  2>/dev/null
```

Wayback CDX history for a path, status 200, capped:

```bash
apify actors call "bakos_bence/internet-archive" -i '{"queries":["https://www.google.com/robots.txt"],"mode":"snapshots","maxItems":10,"dateFrom":"2010-01-01","dateTo":"2015-12-31","filterStatus":"200","matchType":"exact"}' \
  --json \
  --user-agent apify-awesome-skills/apify-internet-archive-wayback \
  2>/dev/null
```

Library search inside a collection, movies only, sorted by downloads:

```bash
apify actors call "bakos_bence/internet-archive" -i '{"queries":["collection:nasa"],"mode":"search","mediaType":"movies","sort":"downloads desc","maxItems":20,"includeFiles":false,"enrichMetadata":false}' \
  --json \
  --user-agent apify-awesome-skills/apify-internet-archive-wayback \
  2>/dev/null
```

Item metadata plus file rows:

```bash
apify actors call "bakos_bence/internet-archive" -i '{"queries":["https://archive.org/details/the-sketch-show-s1-e3"],"mode":"auto","maxItems":20,"includeFiles":true,"enrichMetadata":false}' \
  --json \
  --user-agent apify-awesome-skills/apify-internet-archive-wayback \
  2>/dev/null
```

Default Store smoke (one metadata row):

```bash
apify actors call "bakos_bence/internet-archive" -i '{"queries":["https://archive.org/details/the-sketch-show-s1-e3"],"mode":"auto","maxItems":1,"includeFiles":false,"enrichMetadata":false}' \
  --json \
  --user-agent apify-awesome-skills/apify-internet-archive-wayback \
  2>/dev/null
```

Fetch the live input schema before building an input that is not shown here:

```bash
apify actors info "bakos_bence/internet-archive" --input \
  --user-agent apify-awesome-skills/apify-internet-archive-wayback \
  2>/dev/null
```

Do not add `--json` to that schema fetch: on the current CLI it returns the Actor object and buries the schema under `taggedBuilds.latest.build.inputSchema`.

Confirm live prices:

```bash
apify actors info "bakos_bence/internet-archive" --json \
  --user-agent apify-awesome-skills/apify-internet-archive-wayback \
  2>/dev/null
```

Read rows from a finished run (`storage.defaultDatasetId` from the `--json` call output):

```bash
apify datasets get-items <DATASET_ID> --format json \
  --user-agent apify-awesome-skills/apify-internet-archive-wayback \
  2>/dev/null
```

Every call carries `--user-agent apify-awesome-skills/apify-internet-archive-wayback` and `2>/dev/null`. Actor calls and price checks also use `--json` (dataset reads use `--format json`). The `--input` schema fetch omits `--json` so the CLI prints the schema itself.

## Run it from Claude or another AI agent (MCP)

If the Apify MCP server is connected (`https://mcp.apify.com`), use `fetch-actor-details` for the live schema, `call-actor` with Actor id `bakos_bence/internet-archive` and the same JSON input shapes as above, then `get-dataset-items` with the run’s dataset id. `call-actor` returns storage ids, not the rows. Do not put `APIFY_TOKEN` into a URL. Prefer MCP when the CLI is unavailable; keep the routing table and cost rules from this skill either way.

## Deliver results

1. Report row count, each distinct `kind` (`item` / `file` / `snapshot` / `availability`), and whether `maxItems` truncated the set.
2. For availability: say whether a snapshot was found (`available`) and quote `snapshotUrl` / `timestamp`. Compare that capture date with `targetTimestamp` (the date the user asked for) and say how far apart they are (hours or days). A closest copy from 29 May 2015 is not the same as 1 June 2015.
3. For CDX: summarize the date range **actually returned** and point at `snapshotUrl` / `originalUrl` / `timestamp`. If the user named a window, say how many captures landed inside it. If those timestamps sit at the start of the window, say so — `maxItems` kept the oldest captures, not a sample across the years.
4. For library items: title, `identifier`, `archiveUrl`; for files: `fileName`, `downloadUrl`, and `fileSizeBytes` — do not download bulk binaries unless the user asks.
5. Link the Console dataset/run when ids are available.
6. If zero rows: follow [references/gotchas.md](references/gotchas.md) before retrying with a wider `matchType` or different mode.

## Actor routing

| User need | Actor ID | Tier | Notes |
|-----------|----------|------|-------|
| Archive.org library + Wayback CDX / closest snapshot | `bakos_bence/internet-archive` | community | Single Actor; see table above for query/mode routing. PPE start + per row. |

Full field notes: [references/actor-index.md](references/actor-index.md). Cost and recovery: [references/gotchas.md](references/gotchas.md).

## Troubleshooting

- Empty CDX → URL never archived, or `matchType`/`filterStatus`/`dateFrom`–`dateTo` too tight — see gotchas.
- `Unknown identifier` → bad details id; search first, then open `archive.org/details/<identifier>`.
- Huge bill risk → `includeFiles` or `matchType: domain` without a low `maxItems`.
- HTTP 503, timeout, or a short Archive.org outage → wait a few minutes and run the **same** input once more. The closest-snapshot route can fail while archive.org is briefly down and succeed on the retry. Do not treat the first 503 as “no snapshot exists.”
- For detailed recovery, see [references/gotchas.md](references/gotchas.md).
