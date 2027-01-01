# Gotchas: apify-threads-conversations

Prices live in one place, Step 2 of [SKILL.md](../SKILL.md). The Actor's Pricing tab is the
authority if they differ.

## Hard cost cap

`apify actors call` has no cost-cap flag. The Run API does; `apify api` reaches it with the login
you already have:

```bash
apify api POST "acts/lergassy~threads-replies-scraper/runs" \
  -p '{"maxTotalChargeUsd":0.30}' \
  -d '{"mode":"thread","postUrls":["https://www.threads.net/@mkbhd/post/DdFHeWKimvY"],"maxRepliesPerPost":100}' \
  --user-agent apify-awesome-skills/apify-threads-conversations 2>/dev/null
```

It returns at once with the run's `id` and `defaultDatasetId`. When the cap is reached the run
stops and keeps the rows already delivered. Set the cap to the estimate plus about 20%.

## Cost traps

- **Limits are per input.** `maxRepliesPerPost` applies to each post and `maxPosts` to each
  account or keyword. Ten posts at 100 replies is 1,000 rows. `maxItems` limits the whole run.
- **`includeProfile: true`** adds one profile row per account at the profile price. For a few
  people from a long thread, shortlist first and call the profile Actor.
- **Monitoring is billed per run.** An hourly watch is about $3.60 a month before any rows. Daily
  is enough for most brands.
- **`includeViews`** is free but opens every post page. Set it to `false` when nobody needs views;
  the run finishes sooner.

## Reading a conversation

- **A post link, not a profile link.** `threads.net/@user/post/CODE`, `threads.com/@user/post/CODE`
  and share links work. A profile link in `postUrls` does not.
- **The count on the post is higher than the rows.** Threads counts hidden, deleted and restricted
  replies. The gap is normal; report both numbers.
- **The author's own continuation** of a post has `source: "thread"` and does not count toward
  `maxRepliesPerPost`. The author's answers to commenters are ordinary replies: check `username`
  when the question is what the audience said.
- **`filterKeywords` and `postedAfter` drop rows before billing.** They match each row's own text
  and date, not the post it answers. In `mode: "replies"` this removes most context posts, so use
  `parentPostText` on the rows that stay.
- **Reply language** varies inside one thread. Quote the original and add a translation.

## Monitoring

- `strictKeywordMatch` keeps posts that contain all the words, in any order and close forms ("ai
  agent" for "ai agents"). For an exact phrase, check `text` yourself.
- The name in `monitoringStoreName` is the memory. A new name starts again and delivers everything
  once more; two watches must not share a name.
- Search on Threads returns a limited page per keyword to logged-out visitors, so a watch catches
  what surfaced between runs, not every post ever written. Say "new posts found", not "all posts".
- For a named account use `"mode":"posts"` with `usernames`. That feed pages back to `postedAfter`
  (roughly the latest 1,500 posts, 1,000 on the free plan).

## Profiles

- Handles on Threads usually match Instagram but not always. An `error` row is free; ask rather
  than guess another spelling.
- `emails` and `phones` come from the public bio text. Empty means the bio has none, not that the
  Actor failed.
- `followerCount` is the number shown at the time of the run. Store `scrapedAt` with it when
  comparing over time.
