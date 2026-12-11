# Input: batscrape/followscores-scraper

Field names, types, defaults and limits were checked on 2026-12-10 against the input schema of the
Actor's default build, 0.0.26. If a field is rejected, fetch the live schema with
`apify actors info batscrape/followscores-scraper --input --json --user-agent apify-awesome-skills/apify-football-scores-and-fixtures 2>/dev/null`.

| Field | Type | Applies to | Meaning |
|---|---|---|---|
| `option` | string | every run | The mode: `todayMatches` (the default), `dateRange` or `teamInfo`. Only the chosen mode's fields are used; the others are ignored, so stale values in them are harmless. |
| `todayLeagues` | string[] of league IDs | `todayMatches` | An optional league filter. Empty means every league. |
| `dateRangeFrom`, `dateRangeTo` | string, `YYYY-MM-DD` | `dateRange` | The first and the last day. Both are required in this mode. A range covers at most 31 days per run. |
| `dateRangeLeagues` | string[] of league IDs | `dateRange` | An optional league filter. Empty means every league. |
| `dateRangeTeams` | string[] of team IDs | `dateRange` | An optional team filter: only matches involving these teams. Empty means every team. |
| `teams` | string[] of team IDs | `teamInfo` | At least one team, required in this mode. Each returns its summary, squad, past results and upcoming fixtures. |
| `maxItems` | integer ≥ 0 | whole run | The cap on stored items across the run. `0` or empty means unlimited. The form pre-fills 1,000, but that isn't a default, so always send it. |
| `customMapFunction` | string (JavaScript) | every item | An optional `(object) => object` that reshapes each item. It must not be used for filtering. Leave it empty to store items unchanged. |

The schema marks no field as required, so check the per-mode requirements yourself before a run.

## How a run works

- `todayMatches` runs one list query for today across all 11 competitions, then stores one item per
  match. `todayLeagues` filters what is stored.
- `dateRange` runs one list query per day from `dateRangeFrom` to `dateRangeTo`, then stores one
  item per match. `dateRangeLeagues` and `dateRangeTeams` filter after the fetch, so they cut the
  items stored but not the queries.
- `teamInfo` runs four queries per team: a single-item query for the summary, and list queries for
  the squad, the past results and the upcoming fixtures. A view that comes back empty is stored as a
  `noResults` item.
- The run stops at `maxItems` or at its charge budget, whichever comes first.

## Recipes

Each recipe gives its worst case at the prices checked on 2026-12-10.

Today's matches in every league, for a scoreboard (worst case about $0.72):

```json
{ "option": "todayMatches", "maxItems": 100 }
```

Today's matches in the Premier League and LaLiga (about $0.23):

```json
{ "option": "todayMatches", "todayLeagues": ["17", "8"], "maxItems": 30 }
```

Two days of results in one league (about $0.25):

```json
{
  "option": "dateRange",
  "dateRangeFrom": "2026-12-05",
  "dateRangeTo": "2026-12-06",
  "dateRangeLeagues": ["17"],
  "maxItems": 30
}
```

One team's matches over a month, which is 30 list queries (about $0.63):

```json
{
  "option": "dateRange",
  "dateRangeFrom": "2026-11-01",
  "dateRangeTo": "2026-11-30",
  "dateRangeTeams": ["3061"],
  "maxItems": 20
}
```

One team's profile: summary, squad, past results and upcoming fixtures (about $0.81):

```json
{ "option": "teamInfo", "teams": ["2829"], "maxItems": 100 }
```

Several teams in one run, with one start charge instead of several (about $2.40):

```json
{ "option": "teamInfo", "teams": ["42", "44", "39"], "maxItems": 300 }
```

A label added to every item (about $0.16):

```json
{ "option": "todayMatches", "todayLeagues": ["52"], "maxItems": 20, "customMapFunction": "(object) => ({ ...object, source: \"followscores\" })" }
```

## Turning a request into input

- **"Today", "now", "live scores":** `todayMatches`, with `todayLeagues` when the user names
  competitions. Statuses and scores are as of the run.
- **"This weekend", "last week", "in November":** compute `dateRangeFrom` and `dateRangeTo` from
  today's date, and count the days for the estimate. Split anything over 31 days into several runs.
- **"When does Arsenal play next", "Real Madrid squad", "Galatasaray's recent results":** `teamInfo`
  with that team. All four views are fetched and charged, whichever one the user asked for.
- **One team between two dates:** `dateRange` with `dateRangeTeams`. Every day in the range is
  still a query, even with the team filter.
- **A competition's coming fixtures:** whether `dateRange` returns future days isn't documented.
  Test one future day with a small `maxItems` first, or use `teamInfo` for the teams that matter.
- **A competition or club that isn't listed below:** it isn't covered, so say so.

## Competitions

The league fields, `todayLeagues` and `dateRangeLeagues`, take these IDs. The last column counts the
teams the form lists under each competition.

| ID | Competition | Country | Teams |
|---|---|---|---|
| `52` | Süper Lig | Turkey | 18 |
| `98` | 1. Lig | Turkey | 20 |
| `17` | Premier League | England | 20 |
| `18` | Championship | England | 24 |
| `8` | LaLiga | Spain | 20 |
| `23` | Serie A | Italy | 20 |
| `35` | Bundesliga | Germany | 18 |
| `34` | Ligue 1 | France | 18 |
| `37` | Eredivisie | Netherlands | 18 |
| `238` | Liga Portugal | Portugal | 18 |
| `679` | UEFA Europa League | Europe | 20 |

## Teams

The team fields, `teams` and `dateRangeTeams`, share one list of 214 teams. The form labels each one
"Competition — Team", which gives the groups below; each team is followed by its ID. These IDs are a
separate list from the league IDs, and five numbers appear in both: `8`, `17`, `34`, `35` and `37`.

**Süper Lig** (league `52`): Alanyaspor `6362`, Amedspor `225940`, Basaksehir `3086`,
Besiktas `3050`, Corum `77629`, Erzurumspor `55603`, Eyupspor `7040`, Fenerbahce `3052`,
Galatasaray `3061`, Gaziantep `5138`, Genclerbirligi `7802`, Goztepe `3054`, Kasimpasa `6063`,
Kocaelispor `3065`, Konyaspor `3085`, Rizespor `3064`, Samsunspor `3053`, Trabzonspor `3051`.

**1. Lig** (league `98`): Antalyaspor `3056`, Bandirmaspor `44320`, Batman Petrolspor `3099`,
Bodrum `216876`, Boluspor `6414`, Bursaspor `3055`, Erokspor `365676`, Igdir `3088`,
Istanbulspor `3066`, Karagumruk `4954`, Kayserispor `3072`, Keçiörengücü `6366`, Manisa FK `216878`,
Mardin 1969 Spor `497134`, Muglaspor `7034`, Pendikspor `7032`, Sariyer `4952`, Sivasspor `3076`,
Umraniyespor `55625`, Vanspor FK `24750`.

**Premier League** (league `17`): Arsenal `42`, Aston Villa `40`, Bournemouth `60`, Brentford `50`,
Brighton `30`, Chelsea `38`, Coventry `11`, Crystal Palace `7`, Everton `48`, Fulham `43`,
Hull `96`, Ipswich `32`, Leeds `34`, Liverpool `44`, Man City `17`, Man United `35`, Newcastle `39`,
Nottingham Forest `14`, Sunderland `41`, Tottenham `33`.

**Championship** (league `18`): Birmingham `9`, Blackburn `46`, Bolton `5`, Bristol City `58`,
Burnley `6`, Cardiff `61`, Charlton `47`, Derby `27`, Lincoln City `92`, Middlesbrough `36`,
Millwall `25`, Norwich `263`, Portsmouth `2`, Preston `21`, QPR `1`, Sheff Utd `15`,
Southampton `45`, Stoke City `29`, Swansea `74`, Watford `24`, West Brom `8`, West Ham `37`,
Wolves `3`, Wrexham `64`.

**LaLiga** (league `8`): Alaves `2885`, Athletic Bilbao `2825`, Atletico Madrid `2836`,
Barcelona `2817`, Celta Vigo `2821`, Deportivo `2832`, Elche `2846`, Espanyol `2814`, Getafe `2859`,
Levante `2849`, Malaga `2830`, Osasuna `2820`, Racing Santander `2835`, Rayo Vallecano `2818`,
Real Betis `2816`, Real Madrid `2829`, Real Sociedad `2824`, Sevilla `2833`, Valencia `2828`,
Villarreal `2819`.

**Serie A** (league `23`): AC Milan `2692`, Atalanta `2686`, Bologna `2685`, Cagliari `2719`,
Como `2704`, Fiorentina `2693`, Frosinone `2801`, Genoa `2713`, Inter `2697`, Juventus `2687`,
Lazio `2699`, Lecce `2689`, Monza `2729`, Napoli `2714`, Parma `2690`, Roma `2702`, Sassuolo `2793`,
Torino `2696`, Udinese `2695`, Venezia `2688`.

**Bundesliga** (league `35`): Augsburg `2600`, Bayern Munich `2672`, Borussia Dortmund `2673`,
Elversberg `2598`, FC Koln `2671`, Frankfurt `2674`, Freiburg `2538`, HSV `2676`, Hoffenheim `2569`,
Leipzig `36360`, Leverkusen `2681`, M'gladbach `2527`, Mainz `2556`, Paderborn 07 `2561`,
Schalke `2530`, Stuttgart `2677`, Union Berlin `2547`, Werder Bremen `2534`.

**Ligue 1** (league `34`): Angers `1684`, Auxerre `1646`, Brest `1715`, Le Havre `1662`,
Le Mans `1672`, Lens `1648`, Lille `1643`, Lorient `1656`, Lyon `1649`, Marseille `1641`,
Monaco `1653`, Nice `1661`, PSG `1644`, Paris `6070`, Rennes `1658`, Strasbourg `1659`,
Toulouse `1681`, Troyes `1652`.

**Eredivisie** (league `37`): ADO `2966`, AZ Alkmaar `2950`, Ajax `2953`, Cambuur `2970`,
Excelsior `2967`, Feyenoord `2959`, Fortuna Sittard `2957`, GA Eagles `2979`, Groningen `2951`,
Heerenveen `2964`, NEC Nijmegen `2962`, PSV `2952`, Sparta Rotterdam `2960`, Telstar `2972`,
Twente `2955`, Utrecht `2948`, Willem II `2961`, Zwolle `2971`.

**Liga Portugal** (league `238`): Academico Viseu `3022`, Alverca `3012`, Arouca `25777`,
Benfica `3006`, Braga `2999`, Casa Pia `36365`, Estoril `4500`, Estrela `744135`, Famalicao `49531`,
Gil Vicente `3010`, Maritimo `3007`, Moreirense `3014`, Nacional `3013`, Porto `3002`,
Rio Ave `3036`, Santa Clara `3011`, Sporting CP `3001`, Vitoria SC `3009`.

**UEFA Europa League** (league `679`): Anderlecht `2900`, Ararat-Armenia `364472`, Celje `2413`,
Celtic `2352`, Dinamo Zagreb `2032`, Ferencvarosi `1925`, H. Be'er Sheva `5202`,
Jagiellonia Bialystok `7691`, Lech Poznan `3121`, Levski Sofia `3273`, Lillestrom `664`, OFI `3241`,
Olympiacos `3245`, Omonia `3395`, Salzburg `2046`, Sparta Praha `2218`, Sturm Graz `2051`,
Torreense `25787`, USG `4860`, Viktoria Plzen `4502`.
