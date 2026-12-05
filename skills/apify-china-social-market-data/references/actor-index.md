# Actor index — China social and market data

All four Actors are published by `alexsyin` (the skill author), use pay-per-event pricing, and read public pages or official feeds only. Prices below were taken from the Actors' READMEs on 2026-12-05; check the Store page for the live value before quoting a number.

| Platform | User intent | Actor ID | Tier | Notes |
|----------|-------------|----------|------|-------|
| Weibo, Baidu, Douyin, Zhihu, Bilibili, Toutiao | Hot-search boards, daily briefing, new-entry alerts | `alexsyin/china-trending-topics` | community | $0.001 per topic + $0.00005 start. `onlyNew` skips are free. |
| Sina Weibo | Posts by keyword/hashtag, user timeline, post URL, comments | `alexsyin/weibo-scraper` | community | $0.004 per post, $0.003 per comment. Already-seen (`onlyNew`) and failed items are free. |
| Apple App Store CN, TapTap, Xiaomi GetApps | Chart positions, new entries, rank movement | `alexsyin/china-app-rankings` | community | $0.001 per row + $0.00005 start. Failed or empty charts are free. |
| Eastmoney Guba (股吧), official A-share announcements | Retail-investor posts, filings with PDF links | `alexsyin/guba-scraper` | community | $0.003 per post, $0.001 per announcement + $0.00005 start. Duplicates and failures are free. |

Store pages: <https://apify.com/alexsyin/china-trending-topics>, <https://apify.com/alexsyin/weibo-scraper>, <https://apify.com/alexsyin/china-app-rankings>, <https://apify.com/alexsyin/guba-scraper>.

## Input fields that matter

### `alexsyin/china-trending-topics`

- `platforms`: any of `weibo`, `baidu`, `douyin`, `zhihu`, `bilibili`, `toutiao`; empty means all six.
- `maxPerPlatform` (1–100, default 50). Bilibili's public list has about 10 items.
- `onlyNew` + `memoryName` + `rememberHours` (default 24): for scheduled runs, pay only for topics that newly entered a board. Use one `memoryName` per monitor.

### `alexsyin/weibo-scraper`

- One of `searchQueries` (keywords or `#hashtag#`), `userIds` (UID, profile URL or `@name`), `postUrls`.
- `maxPosts` per query (default 50), `maxPostsPerUser` (default 20).
- `includeComments`, `maxCommentsPerPost`, `commentsSort` (`hot` or `latest`).
- `dateFrom` / `dateTo` (`YYYY-MM-DD` in China time, ISO, or "7 days").
- `onlyNew` keeps state in the account's named key-value store `weibo-scraper-state`.
- `fetchFullText` (default true) makes one extra request per long post (Weibo truncates long posts in feeds).
- `cookie`: optional, for deeper pagination. Needs the user's own logged-in cookie; do not ask for or handle it unless the user brings it up.

### `alexsyin/guba-scraper`

- `stockCodes` (required): `600519`, `SH600519`, `600519.SH`, `000001`, `BJ830799` all work.
- `mode`: `posts`, `announcements` or `both` (default).
- `maxItems` (1–400, default 30) applies per ticker and per type.
- `includeFullText` (default true), `keyword` (title filter), `dateFrom` / `dateTo` (Beijing date), `onlyNew` + `memoryName` + `rememberHours` (default 720).

### `alexsyin/china-app-rankings`

- `sources`: `apple`, `taptap`, `xiaomi`; empty means all three.
- `appleCharts` (`free`, `paid`, `grossing`), `appleCategories` (genre name or id, e.g. `6014` Games), `taptapCharts` (`hot`, `new`, `reserve`, plus `sell`, `pop`, `exclusive`), `xiaomiCategories` (`overall`, a name or id).
- `maxPerChart` (1–200, default 50): rows per store/chart/category combination.
- `enrichDetails` + `enrichLimit`: fills rating, version, size and description with extra requests; off by default.
- `trackRankChange` (default true) + `memoryName`: adds `rankDelta`, `previousRank`, `isNewEntry`.
- `useProxy`: `auto`, `never`, `always`. Public charts normally work with `never`.

## Rough cost examples

| Request | Approx. cost |
|---|---|
| 6 boards × 20 topics (about 120 rows) | about $0.12 |
| 1 Weibo keyword, 20 posts, no comments | about $0.08 |
| 1 Weibo keyword, 20 posts, 10 comments each | up to about $0.68 |
| 1 ticker, `both`, 10 per type | up to about $0.04 |
| Apple + TapTap + Xiaomi, 10 per chart (about 70 rows) | about $0.07 |
