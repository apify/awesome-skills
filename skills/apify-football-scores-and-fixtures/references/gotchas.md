# Gotchas: football-scores-and-fixtures

Cost guardrails, limits and fixes. Read this when estimating a run or when a result looks wrong.

## Cost guardrails

`batscrape/followscores-scraper` is pay per event. Prices checked on 2026-12-10:

| Event | Price | Charged for |
|---|---|---|
| Actor start | $0.0075 per run | Each run: one event per GB of memory, minimum one. The default memory gives one. |
| List query | $0.016 each | Today's matches (one per run), each day of a date range, and each team's squad, results and upcoming fixtures. |
| Single-item query | $0.05 each | Each team's summary. |
| Dataset item | $0.007 each ($7 per 1,000) | Every item stored, including `noResults` items. |

The live price list names the two query events but doesn't say what triggers them. The mapping
above comes from the Actor's README in its default build (0.0.26) and from BatScrape's site, which
agree.

- **Confirm the current prices:** `curl -s -A apify-awesome-skills/apify-football-scores-and-fixtures https://api.apify.com/v2/actors/batscrape~followscores-scraper`
  returns them in the last entry of `data.pricingInfos`. No token is needed. After the first run, compare the cost settled in Console with
  your estimate.
- **The README's cost examples are out of date.** They use $0.0007 per item, and one line says
  $0.0004. The live price is $0.007, ten times higher, so the items usually cost the most. Recompute
  any README example with the live prices.
- **The cost ceiling is `$0.0075 + list queries × $0.016 + single-item queries × $0.05 + maxItems × $0.007`.**
  `todayMatches` is one list query. `dateRange` is one per day, counting both end dates. `teamInfo`
  is three list queries and one single-item query per team.
- **`maxItems` caps only the item charges.** League and team filters cut the stored items, not the
  queries. Only fewer days or fewer teams lower the query charges: 31 days cost $0.496 in queries,
  and all 214 teams cost $20.97.
- **Plan for every query to be charged.** The README says each query is charged up front. It
  doesn't say whether queries are skipped once `maxItems` stops the run, so count them all.
- **REST API:** also pass `maxTotalChargeUsd` as a hard stop. The README says the Actor checks every
  query and item against the run's charge budget before spending it, and stops cleanly. Set it at
  least as high as the ceiling above: queries are charged before items are stored, so a tight cap can
  be spent on queries alone and leave 0 items with the status `SUCCEEDED`.
- **Apify CLI:** it has no charge-limit flag, so the days or teams in the input and `maxItems` are
  your caps.
- **Memory:** leave it at the default, because the start event is charged per GB.
- **Schedules:** every scheduled run is charged in full, start and queries included.

## The traps

1. **No `option` means today's matches.** The field defaults to `todayMatches`, and the fields of
   the other modes are ignored without an error.
2. **League and team IDs overlap.** `17` is the Premier League in `todayLeagues` and
   `dateRangeLeagues`, but Man City in `teams` and `dateRangeTeams`. The same goes for `8` (LaLiga,
   West Brom), `34` (Ligue 1, Leeds), `35` (Bundesliga, Man United) and `37` (Eredivisie, West Ham).
   Take each ID from the right list in [input.md](input.md).
3. **IDs, not names.** Through the API, leagues and teams go in as ID strings, such as `"42"` for
   Arsenal.
4. **The form's 1,000 is a pre-fill, not a default.** An API run without `maxItems` stores without
   limit.
5. **Team info always runs four queries per team,** even when the user wants one view, and even when
   a view comes back empty.
6. **Items per team aren't settled.** The README doesn't give one consistent count, so don't promise
   one. Run one team first and size `maxItems` from what it stores.
7. **An empty query is stored, not raised.** It becomes `{ "noResults": true, ... }` with only
   `queryType` and `inputSource`, and it is a dataset item like any other.
8. **31 days per run.** What the Actor does with a longer range isn't documented, so split it into
   several runs.
9. **Future days in `dateRange` aren't documented.** The mode is described as results. For a team's
   next matches, use `teamInfo`. For a competition's coming fixtures, test one future day with a
   small `maxItems` first.
10. **Both date-range filters at once.** How `dateRangeLeagues` and `dateRangeTeams` combine isn't
    documented. Use one of them, or check the result.
11. **A run is a snapshot.** Live statuses and scores are as of the run. Run it again, or schedule
    it, to refresh them.
12. **Undocumented keys.** The in-progress `status` value and the fields of the squad, results and
    upcoming views aren't named in the README or the dataset schema. Read them off the first items.
    The score keys are in [output-fields.md](output-fields.md).
13. **Time zones.** `startTime` is ISO 8601, and UTC in the samples. Which calendar day "today"
    means for `todayMatches` isn't documented; `inputSource` shows the date that was queried.
14. **`customMapFunction` must not filter.** Filter the items after you fetch them.

## Symptoms and fixes

| Symptom | Likely cause | Fix |
|---|---|---|
| Today's matches instead of the mode you wanted | `option` is missing or misspelt | Set `option` to `dateRange` or `teamInfo`. |
| Few or no matches | No games that day in those leagues, filters that exclude everything, or a missing `dateRangeFrom` or `dateRangeTo` | Check the dates, both date fields and the IDs. |
| Nothing from `teamInfo` | `teams` is empty | Pick at least one team. |
| `noResults` items for a team view | No current squad data, no past results yet this season, or no fixtures scheduled | Report the gap as missing data, not as a failure. |
| The wrong club or league | A league ID in a team field, or the reverse | Look the ID up in [input.md](input.md). |
| The input is rejected | A name or a number where a field takes an ID string | Send IDs as strings, from the lists. |
| Item count equals `maxItems` | The cap cut the run short | Raise it with the user's consent, or narrow the input. |
| HTTP 401 or 403 | The token is missing or wrong | Run `apify login`, or export `APIFY_TOKEN`. |
| HTTP 408 from run-sync | The run took longer than 300 seconds | Run it asynchronously and poll. |
| Run status `TIMED-OUT` | The Actor's default run timeout is 300 seconds (checked on 2026-12-10) | Split the days or teams over several runs, or pass a longer `timeout` to the REST call. |
| 0 items, status SUCCEEDED, queries charged | `maxTotalChargeUsd` was below the cost ceiling | Raise it to at least the ceiling, with the user's consent. |
| Run ended at the budget | It reached `maxTotalChargeUsd` | Raise the limit with the user's consent, or narrow the input. |
