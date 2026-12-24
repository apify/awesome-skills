# Gotchas — apify-doesaiknow-seo-suite

Cost guardrails, plan limits and failure modes per Actor. Read when you build inputs or when a
run returns something unexpected. Read `statusMessage` on every run: several Actors end
`SUCCEEDED` with an explanation instead of `FAILED`.

## Cost guardrails

All six Actors are `PAY_PER_EVENT`. Prices sit in the last entry of `pricingInfos` in the
Actor details fetched in "Steps for every chain" (SKILL.md), per plan tier (`FREE`, `BRONZE`, `SILVER`, `GOLD` …). Most events
have tiered prices under `eventTieredPricingUsd`; an event without tiers has `eventPriceUsd`.

| Actor | Estimate | Trap |
|---|---|---|
| Keyword Metrics Pro | `actor-start` + `google-batch` + `bing-batch` × ceil(n / 200), the Bing term an upper bound | The Bing term is zero in `ideas` mode, on a free plan, with `includeBing` false, and outside Bing locales (countries `us`, `ca`, `au`, `de`, `fr`, `gb` with languages `en`, `de`, `fr`). Otherwise chunks multiply on long lists |
| AI Keyword Clustering | `batch_1k_keywords` × 1 per run | 10 keywords cost the same as 1,000. Cluster once with the full list, not in small runs |
| Competitor Keyword Research | `keyword` × delivered rows (≤ targets × `maxKeywords`) | Gap rows with `gap_type` `stronger` or `tied` are billed but rarely used. `positionTo: 20` and `minVolume` cut them before billing |
| Backlink Checker | `actor-start` + one report event × domains with data | `limit` does not change the price: ask for the rows you need up to 1,000 |
| AI Brand Visibility Tracker | `query` × queries (+ `perception` × 1) | The largest per-run cost in this suite. Confirm the question list before the run; never pad it |
| Amazon Keyword Research | per run `actor-start` + mode event; `search_volume` adds `search-volume-keyword` × keywords | `reverse_asin` takes one ASIN per run, so N ASINs = N × `actor-start` |

- Above $5: warn. Above $20: the user must confirm the amount. Call every figure an estimate.
- A chain estimate is the sum of its steps. Show each step on its own line so the user can
  drop a step.
- Cheapest useful run per chain: A — skip Keyword Metrics Pro (clustering returns Google
  volume); B — 1 competitor, `maxKeywords` 100, `minVolume` 100, skip step 3; C — 3 queries,
  default engines, no `perception`; D — 1-2 ASINs, then one volume run.

## Free Apify plan

- Keyword Metrics Pro: 200 keywords per scan, 5 live scans per day, Google only. Over-limit
  runs end `SUCCEEDED` with 0 rows and nothing charged. Status examples: "Free Apify plan:
  limited to 200 keywords per scan (you submitted N)…", "Free Apify plan: daily limit of 5
  live scans reached. Nothing was charged for this run; the limit resets at midnight UTC…".
- AI Keyword Clustering: 200 input keywords per run. Status: "Nothing was charged: the free
  plan supports up to 200 keywords per run (you sent N). Upgrade your Apify plan or shorten the list."
- Competitor Keyword Research: only the first domain in `targets` and at most 100 rows. The
  status ends with "Free Apify plan preview: 1 domain, up to 100 keywords per run…". Run one
  call per competitor and call the result a preview.
- Backlink Checker: `check` keeps 3 domains; every other mode becomes `summary` of 1 domain.
  A free user who asks for `competitor_gap` gets a summary row with an `_upgrade` teaser.
  Say this before the run.
- Amazon Keyword Research: 10 keywords per `search_volume` scan. Status: "Free Apify plan:
  limited to 10 keywords per scan (you submitted N)…". `reverse_asin` and `related_keywords`
  rows are capped lower than on paid plans.

## Empty and failed runs per Actor

### Keyword Metrics Pro

- Empty: `SUCCEEDED`, "Completed, but 0 of N keywords returned volume data on either engine.
  The keywords may be misspelled, too niche, or not real search phrases…". Fix: check the
  keywords; an identical retry returns the same result. Do not send them to clustering.
- Failed: `FAILED`, "The Google Ads data call failed upstream (…). 0 keyword rows were
  produced; only the actor-start event was charged…". Fix: retry once with the same input,
  then wait a few minutes. Also `FAILED`: "Too many keywords after splitting: N (max 1000 per
  run)… Nothing was charged." Fix: split the list into runs of 1,000.
- `ideas` mode empty: `FAILED`, "The keyword ideas source returned no ideas for N seed
  keyword(s). Only the actor-start event was charged…". Fix: one broader commercial seed.
- Partial: status ends "Note: Bing metrics are missing for X of Y chunk(s)…". Google data is
  complete; affected rows carry `bing_status` `failed`.

### AI Keyword Clustering

- Empty: `SUCCEEDED`, 0 items, "Nothing was charged: this run cannot bill one keyword batch
  within its maximum charge limit…". Fix: raise the run's maximum total charge to at least one
  batch price, or run without a limit. Same pattern for the free-plan cap above, and for
  "Nothing was charged: the billing check is unavailable right now…" (retry in a minute).
- Failed: `FAILED`, "Clustering run failed: Timed out after 780s waiting for clustering to
  finish", or "Clustering run failed: Clustering failed: …". Fix: retry with fewer keywords and
  `enableSerpValidation` / `enableSplitCheck` off. Nothing was charged.

### Competitor Keyword Research

- Empty: `SUCCEEDED`, "Delivered 0 keyword(s) for 1 of 1 domain(s)…". Cause: filters too
  strict, or no rankings in that market. Fix: lower `minVolume`, widen `positionTo`, check
  `location`. Also `SUCCEEDED` with nothing done: "Gap mode needs `compareToDomain` (your
  domain) — set it or switch mode to `ranked`." and "Nothing to do — add at least one
  competitor domain in `targets`."
- Failed: `FAILED`, "Competitor-keywords run failed: all N domain(s) failed — …", for example
  "Timed out after 420s waiting for the job". Fix: retry each domain alone with a lower
  `maxKeywords`. Nothing was charged. When only some domains fail, the run succeeds and the
  status says "Failed: <domains> — retry those separately."

### Backlink Checker

- Empty: `SUCCEEDED`, a row with null metrics (`summary`), `count` 0 (`referring_domains`),
  `gap_count` 0 (`competitor_gap`) or `found` false (`check`); the paid status reads
  "<mode>: N row(s) for N domain(s); 0× <event> charged." Fix: check the domain spelling and
  `includeSubdomains`; for a gap, add a competitor with a bigger link profile.
- Failed: this Actor ends `SUCCEEDED` even on errors. Statuses: "Backlink data API access
  error (…) — please retry shortly… actor-start was charged; no data fees applied." and "The
  backlink run hit an unexpected error and stopped early. actor-start may have been charged; no
  per-domain data fees were applied…". Fix: check `chargedEventCounts`, then retry once later;
  if it repeats, stop and report.
- Rejected input, no data fee: "competitor_gap mode requires at least one entry in
  `competitors`. No charge applied.", "Invalid mode …", "None of the N submitted value(s) look
  like a domain…".
- Partial: status ends "(stopped early at your Apify plan charge budget — partial results)".
  Fix: raise the run's maximum charge or send fewer domains.

### AI Brand Visibility Tracker

- Empty: `SUCCEEDED`, "Scan delivered: 0/5 engines, not charged (no engine delivered)." Fix:
  retry later. If only `meta_ai` fails, drop it (it declines some English "best X" questions).
- Wrong data, not empty: a `demo_notice` in the item and status means `tier` `demo` with a
  non-showcase brand, so the data is the HubSpot sample. Fix: rerun with `tier` `pro_auditor`.
- Partial: `partial` true with `tasks_completed` / `tasks_total`; `billing.undelivered_platforms`
  lists engines that were not charged. Report the coverage next to the numbers.
- Failed: `FAILED`, "Actor failed: Submit failed 422: …" (bad input, e.g. fewer than 3
  queries), "Actor failed: Scan failed: …", or "Actor failed: Timed out after 1800s". Fix the
  input; for timeouts use fewer queries and never set the run timeout below 1800 seconds.
  Failed and timed-out runs charge nothing.

### Amazon Keyword Research

- Empty: status "<mode>: returned 0 rows." Fix: check that the ASIN is a live US listing, or
  use a broader seed. Read `chargedEventCounts` before a retry to see what the empty run cost.
- Failed: status "Upstream <mode> call failed (error code …). The actor-start event was
  charged before the failure; no per-mode fee was applied. Please retry." Fix: retry once;
  every retry charges `actor-start` again.
- Rejected input, no charge: "Invalid ASIN. Provide a 10-character Amazon ASIN…", "No seed
  keyword provided…", "No keywords provided…", "Unknown mode …".

## Common errors (all Actors)

| Error | Cause | Fix |
|---|---|---|
| 402 | No credit left | Stop; offer the cheaper variant |
| 403 `public-actor-disabled` | The account cannot run public Actors | Stop; the user must change account settings |
| `actors call` returns before the run ends | Long run (clustering, AI visibility) | Wait with the full `runs wait` command in SKILL.md Chain C, then read the dataset |
| Input field rejected | Schema moved | Re-fetch the input schema and rebuild the input |
| `location` / `country` rejected | Formats differ | Competitor Keyword Research takes full names (`"Germany"`); the others take ISO codes (`de`) |

## Data quirks

- `keyword_difficulty` (Competitor Keyword Research) is sparse outside major English markets
  and comes back as `0`. Treat 0 as unknown, not easy.
- Keyword Metrics Pro and AI Keyword Clustering both return Google volume. Within one answer,
  use one source for every number you compare.
- Same keyword from several competitors: one row per competitor. Deduplicate before the next
  step and keep the list of competitors that rank.
- Amazon search volume is an estimate; reverse-ASIN `rank` is observed. Say which is which.
- AI visibility `cited_pages` and `is_brand_owned` match the lowercased brand name inside a
  domain segment; `brandUrl` is not used there. A look-alike domain can count as owned, and a
  multi-word name ("Acme CRM") does not match `acme-crm.com`. Check URLs by hand.
- AI visibility numbers come from a fixed set of questions on one day. Call them a snapshot,
  not a trend. For trends, hand over to `apify-ai-search-visibility-tracker`.
