# Gotchas: apify-influencer-discovery

Cost guardrails, error recovery and pitfalls for the three routed Actors. Read this when building inputs, or when a run comes back with fewer or stranger rows than expected.

## Cost guardrails

All three Actors are `PAY_PER_EVENT`: one small start event per run, plus one event per creator returned (search, lookalikes) or per report delivered. Check the live prices before a large run:

```bash
apify actors info "influencer-data/influencer-audience-report" --json \
  --user-agent apify-awesome-skills/apify-influencer-discovery 2>/dev/null
```

Read `pricingInfos` (the last entry is current). Prices are tiered by the user's Apify plan (`FREE`, `BRONZE`, `SILVER`, `GOLD` and up).

### Confirmation thresholds

- Estimated cost **over $5**: tell the user before running.
- Estimated cost **over $20**: run only after an explicit yes.
- Present cost as a ceiling ("at most about $3"): unanalysable creators and empty searches cost nothing, so the real charge is often lower.

### Where the money goes

| Pattern | Rough cost (free plan) | Cheaper way |
|---|---|---|
| Search 500 creators "to have options" | $2.50 | Search 50, vet the best 10, search again with what you learned. |
| Full reports on a whole search result | $0.29 each | Report only the shortlist; the search rows already carry followers, engagement and `audienceMatch`. |
| Re-running reports on the same creators | Free within 30 days for the same user | Nothing to do; say it's free. |
| Lookalikes of 10 seeds × 100 each | $4.00 | 3–5 seeds × 20, then lookalikes of the best new finds. |

## Common errors

| Symptom | Cause | Fix |
|---|---|---|
| 0 rows from search | Filters too narrow, or English keywords in a non-English market | Drop audience shares first, then widen followers, then translate the keywords. |
| `Invalid input (Creator based in): No location matches "…"` | A region or a misspelt place | Use one of the places the message suggests, or a country name. |
| Follower bounds come back changed in the status message | The index only supports steps (1,000s below 5,000, then 5,000s) | Nothing to fix: the bounds were rounded to the nearest step. |
| Report row `status: too_small` | Below the size the data source analyses (about 1,000 subscribers on YouTube, a few hundred followers on Instagram) | Not charged. Judge that creator from the search row. |
| Report row `status: private` or `not_found` | Private account, renamed or deleted handle | Not charged. Check the handle; a profile link avoids typos. |
| Report row `status: collecting` | First analysis of this creator is still running | Not charged. Run that creator again in a few minutes. |
| Report rows mix up platforms | `usernames` holds links from another platform than `platform` | One platform per run: split the list. |
| Fewer rows than `maxResults` on a free Apify plan | The per-run or daily free-plan cap | The run's status message names the cap; paid plans remove it. |
| `.defaultDatasetId` is missing from the `actors call` output | CLI 1.15 nests it | Read `.storage.defaultDatasetId`; check `.run.status` is `SUCCEEDED` first. |

## Actor notes

### `influencer-data/influencer-search`

- Keywords match post captions (YouTube: titles, descriptions, transcripts), not a creator's niche. A creator who mentioned "artificial intelligence" once matches. `sortBy: best_match` keeps the most on-topic creators first. Sorting by `followers` with keywords puts large general pages (news, memes, celebrities) on top.
- `bio` is the precise filter for professions and identities ("dentist", "mum of 3", "UGC creator").
- `engagementRatePercent` is per follower on Instagram and per view on TikTok and YouTube. Never compare it across platforms.
- `audienceMatch` holds only the audience filters that were set. It's empty when no audience filter was used.
- A row's location, language, gender and email aren't included, even when you filter on them: every row matches the filter. Use the audience report for the creator's own country and language.

### `influencer-data/similar-influencers-finder`

- `similarBy: audience` finds creators whose followers look alike (all platforms). `similarBy: content` finds creators who post alike (Instagram and YouTube).
- Results come back close to the seed's size. Mega-creator seeds return mega-creators unless `followersMax` is set.
- Brand pages as seeds return other brands. Seed with creators.

### `influencer-data/influencer-audience-report`

- `usernames` takes handles, profile links or post links; a post link is read as its author.
- `includeFullReport`, `includePosts` and `includeSimilar` default to `true`. Turning them off keeps rows small when only the vetting numbers are needed.
- `audienceCredibilityPercent` counts mass followers (accounts following thousands) as credible. Read `realFollowersPercent` next to it for reach.
- Price estimates are a model's range for negotiating, not a creator's quote.
