# Input: batscrape/threads-scraper

Checked against the Actor's input schema (build 0.0.15) on 2026-12-10. If a field is rejected,
fetch the live schema with
`apify actors info batscrape/threads-scraper --input --json --user-agent apify-awesome-skills/apify-threads-brand-monitor 2>/dev/null`.

| Field | Type | Applies to | Meaning |
|---|---|---|---|
| `keywords` | string[] | search | Search terms, one per entry. Use plain terms, without `#`. A run needs at least one keyword or username. |
| `usernames` | string[] | accounts | Public handles, with or without `@`, or profile URLs. Each one returns its latest public posts, usually 15–30. |
| `maxItemsPerQuery` | integer ≥ 0 | search | The cap per keyword. Empty means 100; `0` removes it, up to 5,000. It is a ceiling, not a target. |
| `startDate`, `endDate` | `YYYY-MM-DD` | search | An inclusive date window. An empty end date means today. An empty start date reaches back up to one year before the end date. |
| `maxItems` | integer ≥ 0 | whole run | The overall cap across all keywords and accounts. `0` or empty means unlimited, so always set it. |
| `customMapFunction` | string (JavaScript) | every item | An optional `(object) => object` that reshapes each item. It must return an object for every item. Never use it to filter: the input form warns that accounts doing so may be banned. |

## How a run works

- Keyword search collects the top matches first. Then it walks back day by day inside the date
  window. It stops at its caps, at the start date, at the budget, or when new results dry up.
- An account input fetches that account's latest public posts once. It does not page further back.
- A post found by several keywords or accounts is stored and charged once. It is credited to the
  first source that found it.

## Recipes

A small keyword sample, to inspect the output first:

```json
{ "keywords": ["coffee"], "maxItemsPerQuery": 10, "maxItems": 10 }
```

The latest posts of a few accounts:

```json
{ "usernames": ["example_brand", "@rival_brand"], "maxItems": 60 }
```

One week of posts for several terms:

```json
{
  "keywords": ["coffee", "espresso"],
  "startDate": "2026-10-01",
  "endDate": "2026-10-07",
  "maxItemsPerQuery": 100,
  "maxItems": 150
}
```

Accounts and brand terms in one run:

```json
{
  "keywords": ["example brand", "example coffee"],
  "usernames": ["example_brand", "rival_brand"],
  "maxItemsPerQuery": 50,
  "maxItems": 150
}
```

A label added to every item:

```json
{ "keywords": ["coffee"], "maxItems": 20, "customMapFunction": "(object) => ({ ...object, source: \"threads\" })" }
```

## Turning a request into input

- **"This week", "last month":** compute `startDate` and `endDate` from today's date. Dates filter
  keyword search only.
- **Brand monitoring:** send the brand name, its product names and their common misspellings as
  separate keywords.
- **A long phrase:** it rarely matches. Split it into terms of two or three words.
- **"Everything an account has posted":** this is not available. Offer the latest posts now, plus a
  schedule that keeps collecting new ones.
