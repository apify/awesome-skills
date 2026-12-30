# Actor index — apify-internet-archive-wayback

One community Actor covers every route in this skill.

| Platform | User intent | Actor ID | Tier | Notes |
|----------|-------------|----------|------|-------|
| archive.org / Wayback | Library search, item metadata, file lists, CDX snapshots, closest snapshot | `bakos_bence/internet-archive` | community | PPE: Free-plan list ~`$0.005` start + ~`$0.00149` / row (confirm live). Apify datacenter proxy forced; proxy UI ignored; no Residential. |

## Input fields that matter

| Field | Role |
|-------|------|
| `queries` | One lookup per line (string array). Primary input. |
| `mode` | `auto` \| `search` \| `metadata` \| `files` \| `snapshots` \| `available`. Default `auto`. |
| `mediaType` | Library search filter only (`all`, `texts`, `movies`, `audio`, …). Ignored for item/Wayback lines. |
| `collection` / `creator` / `language` | Extra Lucene filters for search (same idea as typing `collection:nasa` in a query line). |
| `dateFrom` / `dateTo` | Item date filter on search; capture timestamp filter on CDX (`YYYY-MM-DD` or compact `YYYYMMDD`). |
| `sort` | Library search sort only (e.g. `downloads desc`, `publicdate desc`). Ignored by Wayback. |
| `maxItems` | Hard cap on **billed** dataset rows across all queries (alias: `maxResults`). |
| `includeFiles` | Emit `kind: file` rows (download URL, format, size). Multiplies row count. |
| `enrichMetadata` | For search hits, fetch full item metadata (extra Archive request per hit). |
| `matchType` | CDX match: `exact`, `prefix`, `host`, `domain`. |
| `collapseSnapshots` | Collapse consecutive CDX captures with the same digest. |
| `filterStatus` | Keep CDX rows with this HTTP status (e.g. `"200"`). |
| `proxyConfiguration` | Ignored at runtime — leave default. |

## Auto classification (per query line)

Implemented by the Actor (`classify_query`):

1. `snapshotOf:<url>[@YYYYMMDD]` → `available`
2. `item:<id>` or `archive.org/details|download/<id>` → `item`
3. `web.archive.org/web/...` embed → `snapshots`
4. `http(s)://...` URL → `snapshots`
5. Host/path looking like a domain (no spaces) → `snapshots`
6. Lucene-ish (`:`, `AND`/`OR`, `*`, quoted phrases) → `search`
7. Else → `search`

## Output `kind` values

| `kind` | Typical fields |
|--------|----------------|
| `item` | `identifier`, `title`, `mediaType`, `archiveUrl`, `downloadUrl`, `downloads`, … |
| `file` | `fileName`, `fileFormat`, `fileSizeBytes`, `downloadUrl`, parent `identifier` |
| `snapshot` | `timestamp`, `originalUrl`, `snapshotUrl`, `statusCode`, `mimeType`, `digest` |
| `availability` | `available`, `timestamp`, `targetTimestamp`, `snapshotUrl`, `statusCode` |

## How to extend

1. Confirm the Actor is still public: `apify actors info "bakos_bence/internet-archive" --json --user-agent apify-awesome-skills/apify-internet-archive-wayback 2>/dev/null`
2. Refresh the input schema: `apify actors info "bakos_bence/internet-archive" --input --user-agent apify-awesome-skills/apify-internet-archive-wayback 2>/dev/null`
3. Do not route other Store Wayback Actors from this skill unless this one is deprecated — keep one clear default for agents.
