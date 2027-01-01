# Actor index — apify-doesaiknow-seo-suite

All six Actors are public in the Apify Store, pay-per-event, and built by the skill author.
The live input schema (fetched in "Steps for every chain", SKILL.md) wins over anything below.

| Short name | Actor ID | Chains | Billing events |
|---|---|---|---|
| Keyword Metrics Pro | `doesaiknow/doesaiknow-keyword-metrics-apify` | A, B | `actor-start`, `google-batch`, `bing-batch` |
| AI Keyword Clustering | `doesaiknow/ai-keyword-clustering-tool-topical-clustering-bulk-serp` | A | `batch_1k_keywords` |
| Competitor Keyword Research | `doesaiknow/doesaiknow-competitor-keywords-apify` | B | `keyword` |
| Backlink Checker | `doesaiknow/backlink-checker-api-referring-domains-competitor-gap` | B, C | `actor-start`, `domain-summary`, `referring-domains-report`, `competitor-gap-report`, `domain-check`, `monitor-changes` |
| AI Brand Visibility Tracker | `doesaiknow/ai-brand-visibility-tracker-chatgpt-perplexity-gemini` | C | `query`, `perception` |
| Amazon Keyword Research | `doesaiknow/amazon-keyword-research-tool-volume-reverse-asin` | D | `actor-start`, `search-volume-keyword`, `related-keywords`, `reverse-asin` |

## Order of size (USD, read 2026-12-24)

Use this table to choose a chain. Read `pricingInfos` before every estimate: live prices win.
The free plan pays the highest price. Paid plans pay less.

| Actor | Event | Free plan | Paid plans |
|---|---|---|---|
| Keyword Metrics Pro | `actor-start` | 0.20 | 0.05 |
| Keyword Metrics Pro | `google-batch` (one per run) | 0.50 | 0.225-0.25 |
| Keyword Metrics Pro | `bing-batch` (per 200 keywords) | not run | 0.20-0.25 |
| AI Keyword Clustering | `batch_1k_keywords` | 3.95 | 0.99-1.75 |
| Competitor Keyword Research | `keyword` (per row) | 0.004 | 0.0017-0.002 |
| Backlink Checker | `actor-start` | 0.005 | 0.005 |
| Backlink Checker | `domain-summary` | 0.15 | 0.105-0.135 |
| Backlink Checker | `referring-domains-report` | 0.20 | 0.14-0.18 |
| Backlink Checker | `competitor-gap-report` | 0.25 | 0.175-0.225 |
| AI Brand Visibility Tracker | `query` (per question) | 0.30 | 0.18-0.27 |
| AI Brand Visibility Tracker | `perception` | 0.15 | 0.09-0.13 |
| Amazon Keyword Research | `actor-start` | 0.25 | 0.05 |
| Amazon Keyword Research | `search-volume-keyword` (per keyword) | 0.00099 | 0.00075-0.00095 |
| Amazon Keyword Research | `related-keywords` | 0.20 | 0.15-0.19 |
| Amazon Keyword Research | `reverse-asin` | 0.30 | 0.20-0.28 |

Typical totals on the free plan: Chain A with 200 keywords is about 4.65; Chain C with 10
questions is about 3; Chain B with 100 gap keywords, one domain summary and a volume check is
about 1.3.

## Keyword Metrics Pro

Input:

| Field | Type | Notes |
|---|---|---|
| `keywords` | string[] (required) | `metrics`: up to 1,000. `ideas`: 1-20 seeds; more fails before any charge. Lowercased and deduplicated |
| `mode` | `"metrics"` \| `"ideas"` | Default `metrics`. `ideas` discovers new related keywords |
| `maxIdeas` | int 1-1000 (default 100) | `ideas` only |
| `country` | ISO code enum | `us`, `gb`, `ca`, `au`, `de`, `fr`, `es`, `it`, `pl`, `nl`, `br`, `jp`, `in`, `mx`. Unknown codes fall back to `us` |
| `language` | ISO code enum | `en`, `de`, `fr`, `es`, `it`, `pl`, `nl`, `pt`, `ja` |
| `includeBing` | bool (default true) | Paid plans only. `false` skips the Bing fee |
| `classifyIntent` | bool (default false) | Off by default. When on, adds `intent` columns at no charge and sends each keyword with its country and language to an external classification service. Off = nothing is sent |
| `bypassRunCache` | bool (default false) | Paid plans only. Forces a live call and its fees |

Output (one row per keyword): `keyword`, `country`, `language`, `google_search_volume`,
`google_cpc`, `google_competition`, `google_competition_index`, `google_low_top_of_page_bid`,
`google_high_top_of_page_bid`, `google_monthly_searches`, `bing_search_volume`, `bing_cpc`,
`bing_competition`, `bing_low_top_of_page_bid`, `bing_high_top_of_page_bid`,
`bing_monthly_searches`, `bing_status`, `trend`, `mom_change_pct`, `source`; `seed` in `ideas` mode.

`bing_status` values: `ok`, `failed`, `skipped`, `no_data`, `unsupported_locale`,
`free_tier_skipped`, `user_disabled`, `ideas_mode_skipped`. Bing runs only for countries
`us`, `ca`, `au`, `de`, `fr`, `gb` with languages `en`, `de`, `fr`.

Events: `actor-start` once per run, charged after the input checks and free-plan checks pass
(an input that fails those checks costs nothing). `google-batch` once per successful call (up
to 1,000 keywords). `bing-batch` once per Bing chunk of up to 200 keywords. Run-cache hits
charge `actor-start` only.

## AI Keyword Clustering

Input:

| Field | Type | Notes |
|---|---|---|
| `keywords` | string[] 1-1000 (required) | Case-insensitive duplicates removed. Under 200 keywords the Actor adds related keywords |
| `businessContext` | string (required) | 1-3 sentences: what the business sells, to whom. Drives CORE/OUTER |
| `country` | ISO code enum (53) | `us`, `gb`, `de`, `pl` … Unknown codes fall back to US |
| `language` | ISO code enum | Optional; defaults to the country's language |
| `enableSerpValidation` | bool (default false) | MERGE advice from live SERP overlap; longer run, no extra fee |
| `enableSplitCheck` | bool (default false) | SPLIT advice for clusters over 10 members; no extra fee |
| `minClusterSize` | int 1-10 (default 2) | Below it a keyword becomes an outlier (`cluster_id` -1) |
| `maxClusters` | int 5-200 | Optional hard cap |

Output (one dataset item per run):

- `summary`: `input_keywords`, `expanded_keywords`, `total_clusters`, `outliers`,
  `total_search_volume`, `core_topics`, `outer_topics`, `split_recommendations`, `merge_recommendations`.
- `keywords[]`: `keyword`, `google_search_volume`, `google_cpc_usd`, `google_competition`,
  `monthly_history[]`, `trend_mom_pct`, `cluster_id`.
- `clusters[]`: `id`, `canonical_query`, `central_entity`, `cluster_label`, `intent`,
  `recommended_format`, `classification` (`CORE` | `OUTER`), `members[]`, `members_count`,
  `total_volume`, `avg_cpc_usd`, `serp_top10[]` (when SERP validation ran).
- `validation`: `splits[]`, `merges[]`. `topical_map`: `core[]` (pillar pages), `outer[]` (supporting pages).

Events: `batch_1k_keywords` × ceil(input keywords / 1,000), charged only after the result is
delivered. One run takes at most 1,000 keywords, so a run costs one batch whether it has 10 or 1,000.

## Competitor Keyword Research

Input:

| Field | Type | Notes |
|---|---|---|
| `targets` | string[] (max 20) | Competitor domains; scheme and path are stripped. Use this, not legacy `target` |
| `mode` | `"ranked"` \| `"gap"` | Default `ranked` |
| `compareToDomain` | string | The user's domain. Required in `gap` mode |
| `maxKeywords` | int 1-5000 (default 1000) | Rows per domain; the main cost lever |
| `location` | full-name enum | `"United States"`, `"United Kingdom"`, `"Canada"`, `"Australia"`, `"Germany"`, `"France"`, `"Spain"`, `"Italy"`, `"Poland"`, `"Netherlands"`, `"Brazil"`, `"India"`, `"Mexico"`, `"Japan"`, `"Sweden"` |
| `language` | full-name enum | `"English"`, `"German"`, `"French"`, `"Spanish"`, `"Italian"`, `"Polish"`, `"Dutch"`, `"Portuguese"`, `"Swedish"`, `"Japanese"` |
| `minVolume` | int (default 0) | Filters before billing |
| `maxKeywordDifficulty` | int 0-100 (default 100) | Filters before billing |
| `intentFilter` | string[] | `informational`, `commercial`, `transactional`, `navigational`; empty = all |
| `positionFrom` / `positionTo` | int (1 / 100) | Competitor rank window |

Output (one row per keyword per competitor): `keyword`, `search_volume`, `cpc`,
`competition_level`, `keyword_difficulty`, `search_intent`, `competitor_domain`,
`competitor_rank`, `competitor_url`, `estimated_traffic_value`, `is_featured_snippet`,
`location`, `language`, `content_hash`. Gap mode adds `your_domain`, `your_rank` (null = not
ranking), `your_url`, `gap_type` (`missing` | `weaker` | `stronger` | `tied`).

Events: `keyword` × delivered rows, per domain, charged only after the rows are delivered. A
domain with 0 rows costs nothing.

## Backlink Checker

Input:

| Field | Type | Notes |
|---|---|---|
| `domains` | string[] 1-100 (required) | Normalized and deduplicated. One row per domain (`monitor`: one row per change) |
| `mode` | enum | `summary` (default), `check`, `referring_domains`, `competitor_gap`, `monitor` |
| `competitors` | string[] max 10 | `competitor_gap` only; required there |
| `limit` | int 1-1000 (default 100) | Rows for `referring_domains`, `competitor_gap`, `monitor`. Flat price per domain |
| `includeSubdomains` | bool (default true) | Counts subdomains toward the domain |
| `monitorLabel` | string | `monitor` only; names the watchlist |

Output by `mode`:

- `summary`: `target`, `rank`, `backlinks`, `referring_domains`, `referring_main_domains`,
  `referring_domains_nofollow`, `broken_backlinks`, `backlinks_spam_score`, `first_seen`.
- `check`: `target`, `found`, `domain_rank`, `total_backlinks`, `referring_domains`,
  `referring_main_domains`, `referring_domains_nofollow`, `spam_score`, `broken_backlinks`, `first_seen`.
- `referring_domains`: `target`, `count`, `referring_domains_list[]` (`domain`, `rank`,
  `backlinks`, `backlinks_spam_score`, `first_seen`).
- `competitor_gap`: `target`, `competitors`, `gap_count`, `gap[]` (`domain`, `rank`, `links_to[]`).

Events: `actor-start` once per run after input checks. Then one event per domain that returned
data: `domain-summary`, `referring-domains-report` or `competitor-gap-report`. `check` charges
`domain-check` per domain with `found` true. `monitor` charges `monitor-changes` per domain
whose profile changed. A domain with no data gets a row and no data fee.

## AI Brand Visibility Tracker

Input:

| Field | Type | Notes |
|---|---|---|
| `brand` | string (required) | Unicode allowed |
| `queries` | string[] 3-15 | Required for paid tiers; max 200 characters each. Each runs as ~4 variants on every engine |
| `competitors` | string[] max 5 | Empty = the system picks from AI answers |
| `language` | ISO country code enum (53) | `us` default. Unknown codes fall back to US/English |
| `brandUrl` | string | Set when another company shares the brand name |
| `platforms` | string[] | Default `chatgpt`, `gemini`, `ai_overview`, `ai_mode`, `bing_ai_mode`; optional `meta_ai`. `perplexity` → `ai_mode`, `copilot` → `bing_ai_mode`, `grok` dropped |
| `category` | string | Optional; paid scans use the queries verbatim |
| `includePerception` | bool (default false) | Adds the `perception` section and event |
| `tier` | enum | `pro_auditor` (default), `quick_tester` (3-5 queries), `agency_scale`, `demo` (showcase brands only) |

Output (one dataset item per run): `brand`, `category`, `language`, `tier`, `summary` (`ais`,
`mention_rate`, `share_of_voice`, `consistency_score`, `avg_position`, `top3_rate_pct`,
`sentiment_positive_pct`, `sentiment_negative_pct`, `dominant_framing`, `owned_citation_pct`,
`earned_citation_pct`, `aggregate_strengths`, `aggregate_weaknesses`), `competitors[]`,
`per_platform[]`, `per_platform_per_brand[]`, `per_query[]` (`query`, `platform`, `framing`,
`sentiment`, `position`, `gap_class`, `opportunity_type`, `citations[]` with `url`, `domain`,
`title`, `position`, `domain_type`, `citation_role`, `cites_target_brand`, `cites_any_competitor`),
`top_cited_domains[]` (`domain`, `cited_count`, `avg_position`, `engines`, `domain_type`,
`cites_target_brand_count`, `cites_any_competitor_count`, `is_brand_owned`, `sample_url`,
`sample_title`), `cited_pages[]` (`url`, `per_engine`, `avg_position`, `first_position_seen`,
`distinct_queries`, `recommendation`: `double_down` | `maintain` | `low`) (ownership is matched on the brand name, not on `brandUrl`, so check each `url`), `perception`
(opt-in), `billing` (`ordered_platforms`, `delivered_platforms`, `undelivered_platforms`,
`chargeable_queries`), `partial`, `tasks_completed`, `tasks_total`, `engine_notices`,
`demo_notice` (demo only).

Events: `query` × `billing.chargeable_queries` = queries × delivered engines / ordered engines,
rounded half up. An engine counts as delivered at 80% of its responses. `perception` once per
run, only when the report exists and at least one query was charged. `demo` never charges. A
run that fails or times out charges nothing.

## Amazon Keyword Research

Input:

| Field | Type | Notes |
|---|---|---|
| `mode` | enum (required) | `search_volume` (default), `related_keywords`, `reverse_asin` |
| `keywords` | string[] max 1000 | `search_volume` only. Normalized and deduplicated |
| `keyword` | string | `related_keywords` only: one seed |
| `asin` | string | `reverse_asin` only: one 10-character ASIN |
| `country` | enum `us` | US marketplace only. Unknown codes fall back to `us` |
| `maxKeywords` | int 1-1000 (default 100) | Caps `related_keywords` and `reverse_asin` rows |
| `bypassRunCache` | bool (default false) | Forces a live call and its fee |

Output (one row per keyword): `search_volume` → `keyword`, `amazon_search_volume`, `country`,
`source` (`estimated`). `related_keywords` → `seed_keyword`, `keyword`, `amazon_search_volume`,
`country`, `source`. `reverse_asin` → `asin`, `keyword`, `rank`, `amazon_search_volume`,
`country`, `source` (`factual`). Reverse-ASIN volume is often 0; use `rank` there.

Events: `actor-start` once per run. `search-volume-keyword` per keyword checked.
`related-keywords` once per successful seed call. `reverse-asin` once per successful ASIN call.

## Plan limits

| Actor | Free Apify plan | Paid plans |
|---|---|---|
| Keyword Metrics Pro | 200 keywords per scan, 5 live scans per day (reset midnight UTC), Google only, `ideas` capped at 200 ideas; over-limit runs end without a charge | 1,000 keywords per run, Google + Bing |
| AI Keyword Clustering | 200 input keywords per run; more → 0 items, nothing charged | 1,000 keywords per run |
| Competitor Keyword Research | 1 domain and 100 keywords per run; extra domains and rows are cut without an error | 20 domains × 5,000 keywords per run |
| Backlink Checker | 3 domains in `check`; every other mode is forced to `summary` of 1 domain | 100 domains, all modes |
| AI Brand Visibility Tracker | No separate cap found; same query limits (3-15) | 3-15 queries per run |
| Amazon Keyword Research | 10 keywords per `search_volume` scan (more → early exit); tighter `maxKeywords` cap in the other modes | 1,000 keywords per run |
