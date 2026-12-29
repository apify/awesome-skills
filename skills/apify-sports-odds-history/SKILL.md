---
name: apify-sports-odds-history
description: Get sports results with bookmaker odds - closing odds per bookmaker, opening odds (not for tennis), implied probabilities, scores - for football (soccer), tennis, basketball, American football, baseball, ice hockey and handball, through Aurelix Apify Actors. Use when the user wants historical odds or closing lines for backtesting a betting model, past seasons of a league with odds, finished matches with scores and odds, or upcoming fixtures with current odds, as CSV or JSON.
author: Aurelix
author_url: https://apify.com/aurelix
metadata:
  category: data-extraction
  keywords: "sports-odds, betting-odds, closing-odds, opening-odds, odds-history, backtesting, soccer, football, tennis, basketball, nfl, baseball, hockey, handball, bookmaker-odds, implied-probability"
---

# Sports odds history

Routed Actors are built and maintained by the author (Aurelix); they are paid per result. The same skill, with three more, is at https://github.com/Aurelix-Solutions-Hub/aurelix-skills.

Pulls finished matches (or upcoming fixtures) with scores and bookmaker odds, one row per match, ready for a backtest.

## Example prompts

- "Get the last 5 Premier League seasons with closing odds per bookmaker."
- "ATP and WTA results from the past week with closing odds per bookmaker."
- "NBA results this season with moneyline odds, as a CSV."
- Out of scope: live in-play scores and placing bets.

## Pick the Actor

| Sport | Actor | Charged per | `leagues` example |
|---|---|---|---|
| Football (soccer) | `aurelix/soccer-odds-scraper` | match | `["england/premier-league"]` |
| Tennis | `aurelix/tennis-odds-scraper` | match | no leagues; filter with `categories`, `tournaments`, `players` |
| Basketball | `aurelix/basketball-odds-scraper` | match | `["usa/nba"]` |
| American football | `aurelix/american-football-odds-scraper` | game | `["nfl"]` or `["ncaa"]` |
| Baseball | `aurelix/baseball-odds-scraper` | match | `["usa/mlb"]` |
| Ice hockey | `aurelix/hockey-odds-scraper` | match | `["usa/nhl"]` |
| Handball | `aurelix/handball-odds-scraper` | match | `["germany/bundesliga"]` |

For soccer, basketball, baseball, hockey and handball, `leagues` are `country/league` paths as they appear on betexplorer.com, or full links to a league page.

## How to call it

**Apify MCP server** (`https://mcp.apify.com`): `fetch-actor-details` (input schema and live price), then `call-actor` with the input, then `get-dataset-items` with the run's `datasetId`. Long history pulls can outlast the call wait; poll with `get-actor-run`.

**Apify CLI** (recommended; `apify login` or `APIFY_TOKEN` set):

```bash
apify actors info aurelix/soccer-odds-scraper --input --json --user-agent apify-awesome-skills/apify-sports-odds-history 2>/dev/null
apify actors call aurelix/soccer-odds-scraper --input-file input.json --json --user-agent apify-awesome-skills/apify-sports-odds-history 2>/dev/null
apify datasets get-items DATASET_ID --format json --user-agent apify-awesome-skills/apify-sports-odds-history 2>/dev/null
```

## Input: soccer, basketball, baseball, hockey, handball

| Field | Type | Notes |
|---|---|---|
| `mode` | string | `results` (current season, finished), `upcoming` (fixtures, latest odds), `history` (past seasons) |
| `leagues` | string[] | League paths, see the table above |
| `seasonsBack` | integer | History mode: the N most recent finished seasons per league (1-20) |
| `teams` | string[] | Keep matches where a team name contains any of these words |
| `onlyWithOdds` | boolean | Skip matches without odds |
| `bookmakerOdds` | boolean | Closing odds of every listed bookmaker (default true) |
| `openingOdds` | boolean | Add each bookmaker's opening price (slower) |
| `oddsHistory` | boolean | Add every price change per bookmaker (paid add-on) |
| `markets` | string[] | Extra markets per bookmaker, e.g. `["ou"]` over/under, `["ah"]` handicap; options differ per sport |
| `maxResults` | integer | Stop after this many matches (default 20) |
| `incremental` | boolean | Return only matches an earlier run with the same input did not return; those are not charged |

```json
{ "mode": "history", "leagues": ["england/premier-league"], "seasonsBack": 5, "maxResults": 2000 }
```

## Input: tennis

| Field | Type | Notes |
|---|---|---|
| `mode` | string | `results`, `upcoming` or `history` (BetExplorer season pages in `seasons`) |
| `daysBack` | integer | Results mode: today and the N days before (0-92) |
| `dateFrom`, `dateTo` | string | Results mode: a range, `YYYY-MM-DD`, up to 366 days per run |
| `daysAhead` | integer | Upcoming mode: today and the next N days (0-7) |
| `categories` | string[] | `atp`, `wta`, `challenger`, `itf-men`, `itf-women`, `utr`, `other` |
| `matchType` | string | `all`, `singles`, `doubles` |
| `tournaments`, `players` | string[] | Name filters |
| `bookmakerOdds` | boolean | Closing odds of every listed bookmaker with its time, full names and set scores (default true) |
| `markets` | string[] | `ou`, `ah` (paid add-on) |
| `maxResults` | integer | Stop after this many matches (default 20) |

```json
{ "mode": "results", "daysBack": 7, "categories": ["atp", "wta"], "matchType": "singles", "maxResults": 500 }
```

Tennis reads BetExplorer: closing odds (latest odds for upcoming matches). Opening odds, odds movement, correct score, seeds and rankings are not available and stay empty.

## Input: American football

`mode` (`results` = latest finished games, about 50 per league; `upcoming`; `last_season` = the last 50 games of the previous NFL season), `leagues` (`nfl`, `ncaa`), `teams`, `onlyWithOdds`, `espnLines` (adds point spread, total and moneyline from ESPN's public scoreboard), `maxResults` (up to 300).

## Cost

Listed prices on the Apify free plan (confirm with `fetch-actor-details` before a large run):

- $0.003 per match or game returned ($3 per 1,000)
- $0.001 per match for `oddsHistory`, where offered
- tennis `markets`: read its current price before turning it on
- a small start charge per run

A full soccer league season is about 380 matches, so 5 seasons of one league is about $5.70. Tell the user the estimate when it is over a few dollars, and set `maxResults` to cap it.

## Output fields

Soccer and the other league sports: `match_id`, `league`, `season`, `date`, `start_time`, `home_team`, `away_team`, `home_score`, `away_score`, `period_scores`, `winner`, `odds_home`, `odds_draw` (soccer, hockey, handball), `odds_away`, `implied_prob_home`, `implied_prob_away`, `overround`, `opening_avg_*`, `closing_avg_*`, `closing_best_*`, `bookmakers_count`, `bookmaker_odds`, `markets`, `odds_history`, `match_url`.

Tennis: `match_id`, `date`, `tournament`, `category`, `round`, `surface`, `player1`, `player2`, `winner_name`, `score`, `set_scores`, `odds_p1`, `odds_p2`, `implied_prob_p1`, `implied_prob_p2`, `closing_avg_p1`, `closing_best_p1` (and `_p2`), `bookmaker_odds`, `markets`, `odds_history`.

American football: `game_id`, `league`, `season`, `kickoff`, `home_team`, `away_team`, `home_score`, `away_score`, `winner`, `moneyline_avg_home`, `moneyline_avg_away`, `implied_prob_home`, `spread_home`, `total_points`, `espn_moneyline_home`.

## Tips

- `bookmaker_odds` is a nested list per bookmaker; flatten it for CSV.
- Odds are decimal. `implied_prob_*` has the bookmaker margin removed; `overround` is that margin.
