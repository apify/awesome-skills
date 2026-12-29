# Input: batscrape/tiktok-scraper

These fields match the Actor's input schema (build 0.0.8), checked on 2026-12-10. If a field is
rejected, fetch the live schema with
`apify actors info batscrape/tiktok-scraper --input --json --user-agent apify-awesome-skills/apify-tiktok-trend-research 2>/dev/null`,
or, without a token, read the `data.inputSchema` string from
`curl -s -H "User-Agent: apify-awesome-skills/apify-tiktok-trend-research" https://api.apify.com/v2/actors/batscrape~tiktok-scraper/builds/default`.

| Field | Type | Default | Meaning |
|---|---|---|---|
| `keywords` | string[], required | none | Search terms, one per entry, without `#`. English words, brand names, product terms and emoji all work. Each is searched on its own. Send at least one. |
| `maxItems` | integer, 1–10,000 | 100 | The cap on unique videos across all keywords combined. It is a ceiling, not a target. There is no per-keyword cap and no unlimited setting. |
| `sortType` | `RELEVANCE` or `MOST_LIKED` | `RELEVANCE` | The result order, shown in the form as "Relevance" or "Most Liked". There is no newest-first option. |
| `publishTime` | `ALL`, `ONE_DAY`, `ONE_WEEK`, `ONE_MONTH`, `THREE_MONTHS` or `HALF_YEAR` | `ALL` | The publish window, shown in the form as "All time", "Last 24 hours", "Last week", "Last month", "Last 3 months" or "Last 6 months". |
| `region` | string | `US` | An ISO 3166-1 alpha-2 country code that scopes the search, such as `GB`, `DE` or `JP`. It is free text: the schema lists no supported countries. |
| `customMapFunction` | string (JavaScript), nullable | none | An optional synchronous `(object) => object` that adds or reshapes fields on every item. Never use it to filter. |

In Apify Console, the form pre-fills `keywords` with `travel`, `maxItems` with 100, `region` with
`US` and `customMapFunction` with `(object) => { return {...object} }`. An API call gets only the
defaults in the table, so a call without `region` searches `US`.

## How a run works

- Each keyword is searched on its own. A video that several keywords find is stored and charged
  once, and its `searchKeyword` names one of them.
- `sortType`, `publishTime` and `region` narrow the results at no extra cost.
- Every result carries its creator's profile, so no separate profile lookup is needed.
- The run stops when it reaches `maxItems`, when the searches run out of results, or when it can't
  afford another video within the charge budget. It checks every video against the budget before
  saving it.
- How `maxItems` is shared between keywords isn't documented. Count the items per `searchKeyword`
  after a run.

## Custom map function

Use `customMapFunction` only to add or reshape fields. The Actor enforces three rules. A violation is
logged and the function is ignored, so items are stored unchanged; the run doesn't crash.

- **No filtering.** Returning `null`, `{}` or a non-object falls back to the original item.
- **No date-based logic.** A function whose source contains `new Date`, `Date.now` or `1970` is
  rejected.
- **Synchronous only.** `async` and generator functions, and returned Promises, are rejected.

The input form adds that accounts using it for filtering may be banned. Filter after you fetch.

## Recipes

A small sample, to inspect the output first:

```json
{ "keywords": ["coffee"], "maxItems": 10 }
```

The most-liked videos for a term:

```json
{ "keywords": ["travel"], "sortType": "MOST_LIKED", "maxItems": 100 }
```

A trend or campaign term over the last week:

```json
{ "keywords": ["summer fashion"], "sortType": "RELEVANCE", "publishTime": "ONE_WEEK", "maxItems": 50 }
```

Several brands in one run (made-up names):

```json
{
  "keywords": ["example sneakers", "rival sneakers", "other sneakers"],
  "sortType": "MOST_LIKED",
  "publishTime": "ONE_MONTH",
  "region": "US",
  "maxItems": 500
}
```

One country's videos:

```json
{ "keywords": ["street food"], "region": "GB", "publishTime": "ONE_MONTH", "maxItems": 100 }
```

A flag added to every item, after the README's example:

```json
{
  "keywords": ["coffee"],
  "maxItems": 20,
  "customMapFunction": "(object) => ({ ...object, isViral: (object.statistics?.likeCount || 0) > 50000 })"
}
```

## Turning a request into input

- **"Today", "this week", "this month":** use the smallest `publishTime` window that covers it. For
  exact dates, take the covering window and filter on `createDate` after you fetch; the videos
  outside your dates are still charged.
- **"Trending", "viral", "top":** `sortType: "MOST_LIKED"`, usually with a window.
- **"Newest", "latest":** there is no newest-first sort. Use the tightest window that fits and sort
  by `createTime` after you fetch.
- **Brand monitoring:** send the brand name, its product names and their common misspellings as
  separate keywords.
- **A hashtag:** send the tag's word without `#`, and check `hashtags` on each result.
- **"In the UK", "in Germany":** set `region` to `GB` or `DE`. For several countries, run once per
  code. Deduplication works within one run only, so a video found by two runs is charged twice.
- **"Everything @creator posted":** not available, because there is no account input. Offer a
  keyword search on the creator's name or niche, filtered by `authorMeta.name` afterwards, and say
  that it won't be complete.
- **A long, specific phrase:** it may return few videos. Add shorter, broader variants as extra
  keywords.
- **More than 10,000 videos:** split the work into several runs by keyword, window or region, and
  estimate each run separately.
