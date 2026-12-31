# Gotchas: apify-bluesky-monitoring

Prices live in one place, Step 3 of [SKILL.md](../SKILL.md). The Actor's Pricing tab is the
authority if they differ.

## Hard cost cap

`apify actors call` has no cost-cap flag. The Run API does; `apify api` reaches it with the login
you already have:

```bash
apify api POST "acts/blueskyscraper~bluesky-posts-scraper/runs" \
  -p '{"maxTotalChargeUsd":0.15}' \
  -d '{"mode":"search","keywords":["bluesky"],"sort":"latest","maxResultsPerInput":100}' \
  --user-agent apify-awesome-skills/apify-bluesky-monitoring 2>/dev/null
```

It returns at once with the run's `id` and `defaultDatasetId`. When the cap is reached the run
stops and keeps the rows already delivered. Set the cap to the estimate plus about 20%.

## Cost traps

- **`repliesPerPost`** saves replies under every post found, each billed as a post. 100 posts with
  20 replies each is up to 2,100 rows. For a few interesting posts, collect their links and call
  the comments Actor.
- **`includeProfileDetails: true`** on the followers Actor bills each person at the profile price.
  Follower counts, bio, e-mails and links are already in the plain account row.
- **Followers of a large account** run to millions of rows. Always set `maxResultsPerInput`, and
  tell the user it is a sample.
- **`addAuthorStats` and `addSentiment`** carry no extra charge.

## Search

- Do not wrap a phrase in quote marks. `containsKeyword` then compares the marks as text and turns
  `false`, and `strictKeywordMatch` drops the row. Send `proton mail` and use strict matching.
- `"*"` with `domain` cannot be paged by date: expect at most one page of about 100 posts.
- `#tag` as a keyword searches the hashtag. Without `#` it searches the text.
- `minLikes` with `sort: "latest"` and a short window drops most posts, because fresh posts have
  few likes. Use `top` for reach and `latest` for completeness.
- The same post can match two keywords. It is delivered once.
- `languages` uses the tag the author's app set. People forget to change it, so a strict language
  filter loses some posts.

## Sentiment

`addSentiment: true` adds `sentiment` and `sentimentScore`. It is tuned for English and misses
irony. Use it to sort a large set, then read the posts before stating a conclusion.

## Monitoring

- The name in `monitoringStoreName` is the memory. A new name starts again and delivers everything
  once more; two watches must not share a name.
- Keep `maxResultsPerInput` above the number of posts expected between two runs. If a run returns
  exactly the limit, some new posts were probably missed: raise it or run more often.

## People

- `emails`, `links` and `phones` come from the public bio. They are personal data; collect them only
  for a purpose the user has a lawful reason for.
- `acceptsDMs` says who may message the account. It is not permission to contact anyone in bulk.
- A starter pack or list link goes into `startUrls` with `mode: "list"`.
