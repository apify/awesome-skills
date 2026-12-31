# Gotchas & Cost Guardrails — `apify-korean-game-pulse`

## Live Pricing & Cost Traps

Always check the Actor's **Pricing** tab on Apify Store (<https://apify.com/ydududu/kr-game-community-pulse>) or live metadata via `apify actors info` before quoting exact totals, as tier pricing can change with notice.

- `post-scraped` bills once per deduplicated list or search row saved to the default Dataset.
- `post-detail-fetched` (optional) bills only when `includePostBodyAndComments` is `"hot_only"` or `"all"` and the detail page returns non-empty body, comments, or backfilled counts.
- `apify-actor-start` and Key-Value Store `PULSE_SUMMARY` are unbilled; HTTP 200 soft-deleted threads skip `post-detail-fetched`.
- The main event-count trap is combining `"all"` with multiple presets and `maxPagesPerSource >= 3` (easily exceeding `1,200+` list events plus `1,200+` detail events). Prefer `"hot_only"` with `maxHotDetailPosts: 5–15` for recurring monitoring.

## Async REST Start, Poll & `fetchStats[]` Check

Use REST with `?waitForFinish=60&maxTotalChargeUsd=0.20` for strict spend caps and multi-preset runs that can exceed 60 seconds:

```bash
START=$(curl -sS -X POST \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  "https://api.apify.com/v2/acts/ydududu~kr-game-community-pulse/runs?waitForFinish=60&maxTotalChargeUsd=0.20" \
  -d '{"gamePresets":["lostark"],"includePostBodyAndComments":"hot_only","maxHotDetailPosts":5,"maxPagesPerSource":1,"proxyConfiguration":{"useApifyProxy":false}}')

RUN_ID=$(printf '%s' "$START" | jq -r '.data.id')
STATUS=$(printf '%s' "$START" | jq -r '.data.status')
while [ "$STATUS" = "READY" ] || [ "$STATUS" = "RUNNING" ]; do
  POLL=$(curl -sS -H "Authorization: Bearer $APIFY_TOKEN" \
    "https://api.apify.com/v2/actor-runs/${RUN_ID}?waitForFinish=60")
  STATUS=$(printf '%s' "$POLL" | jq -r '.data.status')
done
```

Once `STATUS == "SUCCEEDED"`, inspect `PULSE_SUMMARY.fetchStats[]` before trusting zero posts. Each entry includes `source`, `boardName`, `lastHttpStatus`, `error`, and `fetchedPosts`. If `totalPosts == 0` and every entry shows `lastHttpStatus >= 400` or a non-null `error`, report an upstream fetch failure rather than community silence.

## Common Pitfalls

### Single-shape Dataset vs `PULSE_SUMMARY`

The default Dataset holds only `"recordType": "post"` items. Keep aggregate spikes separated in Key-Value Store record `PULSE_SUMMARY`.

### Sitewide search vs board-scoped search

Setting `searchKeywords` with no presets or custom boards runs DCInside sitewide search (`search.dcinside.com`). Adding boards or presets scopes the search inside those boards (`search_pos`-aware on DCInside).

### Slang noise and Ruliweb geo-blocking

Simple frequency tokens in `trendingTerms` pick up filler slang (`"님들"`, etc.); trigger alerts from `keywordSpikes` backed by curated `watchKeywords`. Do not set `ruliwebBoards` without a Korean proxy (`apifyProxyCountry: "KR"`), which adds Apify Proxy bandwidth charges.

### Credentials stay out of URLs

Read credentials only from `APIFY_TOKEN` or `apify login`. Never pass `?token=...` in URLs or commit secrets.
