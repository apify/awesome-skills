# Gotchas: apify-keyword-research

Cost guardrails, error recovery and common pitfalls. Read this when building inputs or when a run returns something unexpected.

## Cost guardrails

Both Actors are pay per event: the bill is rows returned times the row price. Check live prices before a large run:

    apify actors info "aitorsm/keyword-volume" --json \
      --user-agent apify-awesome-skills/apify-keyword-research 2>/dev/null

| Run | What drives the cost | Control |
|-----|----------------------|---------|
| `aitorsm/keyword-volume`, mode `metrics` | Number of keywords sent | Count the list before running |
| `aitorsm/keyword-volume`, mode `ideas` | Rows returned. A few seeds can expand into thousands of ideas | `maxIdeas` (default 100) |
| `aitorsm/keyword-fanout` | `coverage` times seeds times countries times sources | `maxKeywordsPerSeed`, and start with `coverage: "quick"` |
| `aitorsm/keyword-fanout` with `enrichVolume` | Every row costs $0.012 instead of $0.005 | Expand first without it, then send only the shortlist to `aitorsm/keyword-volume` |

### Confirmation thresholds

- Estimated cost above $5: tell the user the estimate and ask before running.
- Estimated cost above $20: require explicit confirmation and offer a smaller first run.
- Always present cost as a rough estimate ("around $X").

### The cheapest way to build a content plan

1. Run `aitorsm/keyword-fanout` on `quick` without `enrichVolume`.
2. Keep rows where `is_cluster_representative` is true and drop the ones that are off topic.
3. Send only that shortlist to `aitorsm/keyword-volume` in `metrics` mode.

This pays $0.012 only for keywords worth measuring.

## Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| `search_volume` is `null` | Google reports nothing for negligible-volume terms | Report "no data". A different tool will not fill it |
| Fewer rows than keywords sent | Duplicates and close variants are merged | Read `close_variants[]`; tell the user which inputs were merged |
| Volumes far higher than expected | `geo` empty, so the result is worldwide | Set `geo` and `language` |
| Fan-out returns far more rows than wanted | `coverage` left on `standard` with several seeds, countries or sources | Set `maxKeywordsPerSeed` |

## Actor-specific notes

### `aitorsm/keyword-volume`

- One number per keyword, not a range, and no Google Ads account is needed.
- The numbers are Google's monthly averages, rounded by Google to fixed steps. Do not present them as exact counts.
- `historyMonths` accepts 12 to 48. Use 24 or more to show seasonality.
- `competition` describes advertiser competition in Google Ads. It is not SEO difficulty.

### `aitorsm/keyword-fanout`

- `countries` takes codes from a fixed list. Fetch the input schema to see it.
- `generateArtifact` is on by default and also produces an FAQ page from the questions at no extra cost. Turn it off when only the list is needed.
- `bucket` separates questions from other long-tail phrasing. Filter on it to build an FAQ.
