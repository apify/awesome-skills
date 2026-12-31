# Output: one item per match, or a team's summary, squad, results and upcoming fixtures

Field names come from the Actor's dataset schema and README in its default build, 0.0.26, checked
on 2026-12-10. The score, red card, clock and TV fields were read off a date-range run of build
0.0.27 on 2026-12-31. Every item carries `queryType` and `inputSource`. Everything else is the source data,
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
| `homeScore`, `awayScore` | The goals of each side, as numbers. Read them together with `status`. |
| `homeRedCards`, `awayRedCards` | The red cards of each side, as numbers. |
| `displayClock` | The match clock flag. It was `false` on every ended match we read, so don't report it as a minute. |
| `tvSchedules` | The TV channels per country: a `country` code and `tvChannels`, each with an `id` and a `name`. |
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

## Example: date-range result (made-up values, trimmed)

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
  "homeScore": 2,
  "awayScore": 1,
  "homeRedCards": 0,
  "awayRedCards": 0,
  "displayClock": false,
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
- **Results digest:** matches per day (`inputSource`) and per competition. Take the
  scores from `homeScore` and `awayScore`.
- **A team's next match:** the earliest kickoff among its `team:upcoming` items. Check which field
  holds the kickoff first.
- **Coverage check:** the `noResults` items, which show the days or views that came back empty.
