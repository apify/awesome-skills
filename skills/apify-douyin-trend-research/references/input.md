# Input: batscrape/douyin-scraper

Field names, types, defaults and limits were checked on 2026-12-10 against the Actor's input schema
(build 0.0.17). If a field is rejected, fetch the live schema with
`apify actors info batscrape/douyin-scraper --input --json --user-agent apify-awesome-skills/apify-douyin-trend-research 2>/dev/null`,
or without a token from `https://api.apify.com/v2/actors/batscrape~douyin-scraper/builds/default`
(`data.inputSchema`, a JSON string).

| Field | Type | Applies to | Meaning |
|---|---|---|---|
| `keywords` | string[] | search | Required: at least one. Chinese, English, hashtags (`#美食`), brand names and emoji all work: any string Douyin's own search box accepts. Each keyword is searched on its own. |
| `maxResultsPerQuery` | integer ≥ 0 | each keyword | The cap per keyword. `0` means all available results, capped at 2,000. The form pre-fills 100, but the schema has no default, so always send it. It is a ceiling, not a target. |
| `sort` | string | every keyword | `general` (the default, "Relevance (general)"), `most_liked` ("Most liked") or `latest` ("Latest"). |
| `publishTime` | string | every keyword | `unlimited` (the default), `one_day` ("Past day"), `one_week` ("Past week") or `half_year` ("Past 6 months"). |
| `duration` | string | every keyword | `unlimited` (the default), `under_1m` ("Under 1 minute"), `one_to_five` ("1 to 5 minutes") or `over_5m` ("Over 5 minutes"). |
| `maxItems` | integer ≥ 0 | whole run | The overall cap across all keywords. `0` or empty means unlimited, and each keyword is still capped by `maxResultsPerQuery`. The form pre-fills 1,000, but API calls don't use it, so always set it. |
| `customMapFunction` | string (JavaScript), nullable | every item | An optional synchronous `(object) => object` that adds or reshapes fields. Leave it empty to store items unchanged. See the rules below. |

The schema has no field for custom dates, region, language, accounts or comments.

## How a run works

- Each keyword is searched on its own with the chosen `sort`, `publishTime` and `duration`. It stops
  at `maxResultsPerQuery` or when the keyword runs out of results. Fetching all results (`0`) stops
  at 2,000. Whether a value above 2,000 returns more isn't documented.
- The run stops when it reaches `maxItems` or can't afford another result within the charge budget.
  Every result is checked against the budget before it's stored, so the run stops cleanly instead
  of overspending.
- A post that several keywords find is stored and charged once.
- The sort order and filters cost nothing extra, and every result carries its creator's profile at
  no extra charge.
- Searches run through a backend service, so no Douyin login or cookies are needed.

## customMapFunction rules

The Actor enforces three rules. A violation is logged and the function is ignored, so the items are
stored unchanged and the run doesn't fail.

- **No filtering.** Returning `null`, `{}` or a non-object falls back to the original item. The
  input form also warns that accounts using it for filtering may be banned.
- **No date-based logic.** A function whose source contains `new Date`, `Date.now` or `1970` is
  rejected.
- **Synchronous only.** `async` and generator functions, and returned Promises, are rejected.

Filter the items, by date or anything else, after you fetch them.

## Recipes

A small sample, to inspect the output first:

```json
{ "keywords": ["咖啡"], "maxResultsPerQuery": 10, "maxItems": 10 }
```

The most-liked posts for one keyword (`美食` means food):

```json
{ "keywords": ["美食"], "sort": "most_liked", "maxResultsPerQuery": 100, "maxItems": 100 }
```

A hashtag's newest posts from the past week (`#露营` is camping):

```json
{
  "keywords": ["#露营"],
  "sort": "latest",
  "publishTime": "one_week",
  "maxResultsPerQuery": 100,
  "maxItems": 100
}
```

Several brands in one run, with a brand's Chinese and English names as separate keywords (made-up
brands):

```json
{
  "keywords": ["示例品牌", "example brand", "rival brand"],
  "sort": "latest",
  "maxResultsPerQuery": 200,
  "maxItems": 500
}
```

Long videos, most liked first (`健身` is fitness):

```json
{
  "keywords": ["健身"],
  "duration": "over_5m",
  "sort": "most_liked",
  "maxResultsPerQuery": 50,
  "maxItems": 50
}
```

A flag added to every item, the README's own example:

```json
{
  "keywords": ["美食"],
  "maxResultsPerQuery": 20,
  "maxItems": 20,
  "customMapFunction": "(object) => { return { ...object, isViral: (object.statistics?.diggCount || 0) > 10000 }; }"
}
```

## Turning a request into input

- **"Today", "this week", "lately":** `publishTime` `one_day` or `one_week`, usually with
  `sort: "latest"`. "The past six months" is `half_year`.
- **Any other period ("last month", "1 to 7 December"):** use the smallest window that covers it,
  then filter on `createDate` after fetching. The windows count back from the run, and posts outside
  the period are still charged, so keep the caps modest and say so.
- **"Trending", "viral", "top":** `sort: "most_liked"`, plus a `publishTime` window when the user
  means recent.
- **Brand monitoring:** send the brand's Chinese name, its English name, its product names and their
  hashtag forms as separate keywords.
- **An English topic:** add its Chinese translation as another keyword, and check ambiguous ones
  with the user (`苹果` is both the fruit and Apple).
- **A rare or very specific term:** it may return only a few posts. Add broader or more common
  terms.
- **"Everything a creator has posted", "this creator's profile":** not available, because there is
  no account input. A search for the creator's name or topic returns matching posts, each with its
  creator's profile, but not the creator's full feed.
- **"Short clips" or "long videos":** `duration`.
