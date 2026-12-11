# Output: one item per match, or a team's summary, squad, results and upcoming fixtures

Field names come from the Actor's dataset schema and README in its default build, 0.0.26, checked
on 2026-12-10. Every item carries `queryType` and `inputSource`. Everything else is the source data,
unchanged, so the fields differ by query.

| Field | Meaning |
|---|---|
| `queryType` | The query behind the item: `todayMatches`, `dateRangeResults`, `team:summary`, `team:squad`, `team:results` or `team:upcoming`. |
| `inputSource` | The date (for match items) or the team ID (for team items) that was queried. |
| `noResults` | `true` when the query came back empty. The item then carries only `queryType` and `inputSource`. |
| `fixtureID`, `seasonID` | The match and season IDs, on match items. |
| `competitionID`, `competitionName`, `countryName` | The league's ID, name and country. |
| `homeTeamID`, `homeTeamName`, `awayTeamID`, `awayTeamName` | Both teams' IDs and names. |
| `status` | `not_started`, in progress or `ended`. The value for a match in progress isn't documented. |
| `startTime` | The kickoff time, in ISO 8601. |
| Score fields | Present once a match has kicked off. Their keys aren't documented, so read them off the items. |
| `teamID`, `teamFullName`, `teamName`, `countryName` | On `team:summary` items: the team's ID, full name, short name and country. |
| Other team views | `team:squad`, `team:results` and `team:upcoming` items carry fields that vary by view and aren't documented. Inspect the first items. |

In the README's samples, the league and team IDs on match and summary items are the same IDs the
inputs take, so you can join items to the lists in [input.md](input.md).

The README doesn't settle how many items one team produces, so don't promise a count. Size
`maxItems` from a first run with one team.

## Example: today's match (made-up values)

```json
{
  "fixtureID": "10000001",
  "competitionID": "17",
  "competitionName": "Premier League",
  "countryName": "England",
  "seasonID": "100001",
  "homeTeamID": "1001",
  "homeTeamName": "Example Home FC",
  "awayTeamID": "1002",
  "awayTeamName": "Example Away FC",
  "status": "not_started",
  "startTime": "2026-10-03T14:00:00Z",
  "queryType": "todayMatches",
  "inputSource": "2026-10-03"
}
```

## Example: date-range result (made-up values, score fields left out)

```json
{
  "fixtureID": "10000002",
  "competitionID": "8",
  "competitionName": "LaLiga",
  "countryName": "Spain",
  "seasonID": "100002",
  "homeTeamID": "1003",
  "homeTeamName": "Example United",
  "awayTeamID": "1004",
  "awayTeamName": "Example Athletic",
  "status": "ended",
  "startTime": "2026-12-05T20:00:00Z",
  "queryType": "dateRangeResults",
  "inputSource": "2026-12-05"
}
```

## Example: team summary (made-up values)

```json
{
  "teamID": "1001",
  "teamFullName": "Example Home Football Club",
  "teamName": "Example Home FC",
  "countryName": "England",
  "queryType": "team:summary",
  "inputSource": "1001"
}
```

## Example: an empty view

```json
{ "noResults": true, "queryType": "team:results", "inputSource": "1001" }
```

## Numbers worth deriving

- **Scoreboard:** matches per `competitionName` and per `status`, and the kickoffs still to come.
- **Results digest:** matches per day (`inputSource`) and per competition. Check the score keys on
  the first items before you summarise scores.
- **A team's next match:** the earliest kickoff among its `team:upcoming` items. Check which field
  holds the kickoff first.
- **Coverage check:** the `noResults` items, which show the days or views that came back empty.
