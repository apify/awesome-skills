# Cost and recovery — YouTube comment inbox

## Cost guardrails

- Maximum rows = number of videos × `maxCommentsPerVideo`. Replies count toward that per-video limit.
- Each channel, playlist or search query contributes up to `maxVideosPerChannelOrSearch` videos (default 5). If `maxCommentsPerVideo` is omitted, the default is 100.
- Expensive settings: many search queries or channels, both videos and Shorts, high per-video limits, and a new `feedName`. A new feed name starts a fresh baseline and can return and charge for comments collected by another feed.
- The first run is usually the most expensive because it collects the baseline. Later runs with nothing new charge $0.
- Set a hard cap with the helper's `--max-cost`, the API query parameter `maxTotalChargeUsd`, or the task's run options. A cap applies to one run; multiply by the number of scheduled runs to estimate monthly exposure.
- Monitor state is consumed when rows are delivered. Save each digest. Rereading the completed run's dataset does not start a new Actor run.

## Recovery

| Situation | Action |
|---|---|
| The connection drops after starting | Find the run in Apify Console or use the run ID printed by the helper. Recover that run instead of starting another. The helper never retries starting a run automatically. |
| HTTP 401 or 403 from Apify | Ask the user to check their own Apify credentials. Do not print the token. |
| HTTP 402 or insufficient credit | Tell the user; do not retry until they resolve it. |
| Run `FAILED`, `TIMED-OUT` or `ABORTED` | Retrieve any rows already written and inspect `OUTPUT_SUMMARY` in the run's `defaultKeyValueStoreId`. Retry only after reducing the number of sources or fixing the reported problem, keeping the same feed name. |
| YouTube blocks a request | The Forge Data Actor automatically switches to an Apify datacenter proxy at the same price. Check `autoProxyUsed`, `errors` and `warnings` in `OUTPUT_SUMMARY`. If the video still fails, report it and try later. |
| Empty result without filters | Could be no new comments, no comments at all, disabled comments, or an unavailable video. Read `videoBreakdown`, `errors` and the run's `statusMessage`. |
| Scan stops early | Filtered and incremental runs check up to `20 × maxCommentsPerVideo` comments per video, with a minimum of 2,000. Videos listed in `videosStoppedAtScanLimit` may have more matches. |
| Older replies missing | By default the monitor revisits up to 50 tracked threads per video (`replyWatchlistMaxThreads`) for 14 days (`replyWatchlistMaxAgeDays`). `deferredThreads` reports threads not rechecked. |

## Privacy

Only public comments are collected. Anonymizing replaces author handles and removes author channel IDs in author fields, but comment text itself can contain @mentions. Remove such mentions before sharing a report if the user requested anonymity. Do not send the digest to Slack, email or another service unless the user asks.
