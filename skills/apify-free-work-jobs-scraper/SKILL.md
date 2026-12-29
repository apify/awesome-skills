---
name: apify-free-work-jobs-scraper
description: "Scrape Free-Work French IT freelance missions and tech jobs with the Apify Actor redomic/free-work-jobs-scraper. Search by keyword or pasted Free-Work search URL, filter by remote mode, contract type, city/region, TJM day rate, published date, experience, skills or annual salary, fetch full mission detail, or run a daily monitor for new, changed and removed missions. Includes day-rate benchmark rows (median/p25/p75 TJM and annual salary by role and region). Returns flat EUR rows with title, company, location/region, remoteMode, contractType, dailyRateMin/Max, annualSalaryMin/Max, skills, postedAt, url, description, changeType and detail fields. Use when the user asks for freelance IT missions in France, TJM benchmarks, dev freelance rates, remote French tech jobs, or new-mission alerts. Pay $1.50 per 1,000 rows ($0.0015/result), monitor bills only new/changed, quiet days free, no start fee."
metadata:
  category: data-extraction
  keywords: "free-work, free work, freelance, freelance informatique, french tech jobs, france it jobs, tjm, day rate, freelance rates, missions, remote france, benchmark, recruiting, tech hiring"
author: Redomic
author_url: https://apify.com/redomic
---

# Free-Work French IT missions and day-rate benchmarks

Turn a French freelance/IT hiring question into structured mission rows with TJM day rates and annual salary, or a region-level benchmark table, and monitor new/changed missions on a schedule.

Disclosure: the routed Actor, `redomic/free-work-jobs-scraper`, is built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "What are senior Python freelance missions in Paris paying at least €500/day?"
- "Compare day rates for Java developers across French regions."
- "Watch new DevOps missions in Lyon and send me a Slack alert."
- "Pull full details for these mission links."

Out of scope (the boundary):

- "Apply to the mission or contact the recruiter." The Actor reads public pages only; no login, applications or personal contact data beyond a public application URL if the advertiser published one.
- "General job boards or non-French tech markets (LinkedIn, Indeed, Spain, Germany)." This skill covers Free-Work's French IT board; use `apify-job-boards`, `apify-open-jobs-search` or `apify-tecnoempleo-jobs` for other sources.
- "Predict a TJM or annual salary when none is published." Pay fields stay null when the advertiser did not publish them.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Free-Work missions, TJM search, detail, benchmark, monitor | `redomic/free-work-jobs-scraper` | community | French IT freelance/permanent mission search, day-rate benchmarks, monitor |
| Other job boards/company ATS | `apify-job-boards` / `apify-open-jobs-search` | community | Non-Free-Work marketplaces and employer career sites |
| Spain IT jobs | `apify-tecnoempleo-jobs` | community | Tecnoempleo |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Choose search/detail/monitor or benchmark
- [ ] Step 2: Build input and filters (TJM/remote/contract/location)
- [ ] Step 3: Estimate cost and set maxItems/maxPages
- [ ] Step 4: Run, read STATUS/SUMMARY, fetch dataset
- [ ] Step 5: Deliver table/benchmark with currency, nulls and coverage notes
```

### Step 1: Choose mode and inputs

- **Search** (`mode: "search"`, default): `query` (keyword; form prefill `developpeur`), `queries` (multiple keywords; each gets its own status line and monitor baseline; missions found twice appear once and keep the first keyword), or `searchUrls` (up to 20 pasted Free-Work jobs-search URLs; keyword/city/filters read from the address). Filters: `remoteMode` (`none`, `partial`, `full`), `contractType` (single) or `contractTypes` (array: `contractor`, `worker`, `permanent`, `fixed-term`), `location` (city/region text), `minDailyRate`/`maxDailyRate` (TJM EUR/day), `publishedWithinDays`, `experienceLevels` (`junior`, `intermediate`, `senior`, `expert`; missions with no stated level are excluded when set), `skills` (matches skills list), `minAnnualSalary`, `includeDescription` (default true; false for smaller rows). `maxItems` default 100, max 1000; `maxPages` default 0 (reads as many as needed up to 40) or set a cap.
- **Benchmark** (`benchmark: true` with search inputs): returns one row for the keyword and one row per region instead of the mission list: median and p25/p75 published day rates and annual salaries, mission/company counts, rated/salaried sample counts, top skills. Percentiles use only missions with published pay; a region with no pay rows leaves pay fields off. Great for "what's the going rate for X in Y?"
- **Detail** (`mode: "detail"`, `urls`): full mission pages from URLs/paths; adds `candidateProfile`, `companyDescription`, `experienceLevel`, `startsAt`, `expiredAt`, `createdAt`, `updatedAt`, `renewable`, `applicationType`, `applicationUrl`, `applicationContact`, `companySize`, `companyActivity`, `companyJobsCount`, `latitude`, `longitude`, `validThrough`. A mission taken down since saving its link returns one row with `url`, slug-based `title`, `expired: true`, `scrapedAt` — not a failed run.
- **Monitor** (`mode: "monitor"`): same inputs as search; state per input/keyword/filter; first run baseline, later runs only `changeType` (`new`/`changed`/`removed`). Changed rows carry `changedFields` and `changedValues` (`{field: {from, to}}`); rows carry `firstSeen`, `lastSeen`, `observedDays`, `republished` (true when a listing was published >30 days before first seen — separates recycled ads from genuinely new work). Unchanged/removed/status/failed inputs are free; quiet run succeeds with 0 rows and $0.

### Step 2: Cost and caps

Price: **$0.0015 per result row** ($1.50 per 1,000 rows) and same $0.0015 per `new`/`changed` row in monitor mode. No start fee. A 500-row search = about **$0.75**; 20 new/changed monitor rows = about **$0.03**; default `maxItems` 100 = at most $0.15. Status rows, failed inputs, unchanged missions, removed rows are free. Benchmark rows are delivered as result rows (keyword + per-region); cap the scope with filters/`maxItems` if needed. Filters run before charging. Start with a 10–20 row sample and show it before scaling. For runs above ~$5, state the estimate/cap; above ~$20 get explicit confirmation. Use `maxTotalChargeUsd` via API/MCP where available.

### Step 3: Run and read results

```bash
apify actors info "redomic/free-work-jobs-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-free-work-jobs-scraper 2>/dev/null
```

Examples:

```bash
apify actors call "redomic/free-work-jobs-scraper" \
  -i '{"mode":"search","query":"python","location":"Paris","experienceLevels":["senior"],"minDailyRate":500,"maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-free-work-jobs-scraper \
  2>/dev/null

apify actors call "redomic/free-work-jobs-scraper" \
  -i '{"query":"developpeur","benchmark":true}' \
  --json \
  --user-agent apify-awesome-skills/apify-free-work-jobs-scraper \
  2>/dev/null

apify actors call "redomic/free-work-jobs-scraper" \
  -i '{"mode":"monitor","query":"devops","location":"Lyon","maxItems":100}' \
  --json \
  --user-agent apify-awesome-skills/apify-free-work-jobs-scraper \
  2>/dev/null
```

Read rows from `defaultDatasetId`:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-free-work-jobs-scraper 2>/dev/null
```

Read `STATUS`/`SUMMARY` in the run's key-value store for per-input `ok`/`empty`/`partial`/`failed` reasons, row counts and caps.

### Step 4: Deliver

- Report currency (`salaryCurrency: "EUR"`) and distinguish **TJM day rate** (`dailyRateMin`/`dailyRateMax`) from **annual salary** (`annualSalaryMin`/`annualSalaryMax`). Missing pay is null/unknown, not zero. `minDailyRate`/`maxDailyRate` filter on TJM only; `minAnnualSalary` requires published annual salary.
- Translate `remoteMode` clearly: `none` = onsite, `partial` = hybrid, `full` = remote (mirrored to unified `remote` field: onsite/hybrid/remote). Don't call `partial` fully remote.
- For benchmark rows, state scope (`scope: all` vs region), mission/company counts, `rateSamples`/`salarySamples` and that percentiles cover only missions that published pay; do not present a small region sample as market-wide proof.
- For detail rows, report `expired: true` transients as taken-down missions, not errors; include `validThrough` and application URL only when published. Don't expose `applicationContact` as personal data beyond what the advertiser published; no recruiter contact data is collected.
- For monitor runs, label first run as baseline and report `changeType`, `changedFields`/`changedValues`, `republished` and seen dates. Quiet run = no rows and $0. Multiple `searchUrls`/keywords each get their own status and monitor baseline; report failed links (e.g. a mission page in `searchUrls` or another site) without stopping other inputs.

## Output fields (verified names)

Mission rows: `id`, `title`, `url`, `company`, `companySlug`, `companyUrl`, `companyLogo`, `location`, `city`, `postalCode`, `region`, `arrondissement`, `countryCode`, `remoteMode`, `contractType`, `contracts`, `durationValue`, `durationPeriod`, `dailyRateMin`, `dailyRateMax`, `annualSalaryMin`, `annualSalaryMax`, `salaryCurrency`, `skills`, `postedAt`, `premium`, `companyName`, `locationLabel`, `datePosted`, `employmentType`, `remote`, `durationMonths`, `salaryMin`, `salaryMax`, `salaryPeriod`, `source`, `sourceId`, `confidentialCompany`, `external`, `description`, `query`, `searchUrl`, `page`, `scrapedAt`, plus unified/derived fields (`companyName`, `locationLabel`, `datePosted`, `employmentType`, `remote`, `durationMonths`, `salaryMin`, `salaryMax`, `salaryPeriod`, `source`, `sourceId`, `confidentialCompany`). Detail adds `candidateProfile`, `companyDescription`, `experienceLevel`, `startsAt`, `expiredAt`, `createdAt`, `updatedAt`, `renewable`, `applicationType`, `applicationUrl`, `applicationContact`, `companySize`, `companyActivity`, `companyJobsCount`, `latitude`, `longitude`, `validThrough`; taken-down links carry `expired: true`. Monitor rows add `changeType` (`new`/`changed`/`removed`), `firstSeen`, `lastSeen`, `observedDays`, `republished`, `changedFields`, `changedValues`. Benchmark rows: `query`, `scope`, `region`, `missions`, `companies`, `rateSamples`, `salarySamples`, `topSkills`, `scrapedAt`, `dailyRateP25`, `dailyRateMedian`, `dailyRateP75`, `annualSalaryP25`, `annualSalaryMedian`, `annualSalaryP75` (pay fields only where published).

## Troubleshooting and honest limits

- **Empty keyword / dead link:** an unmatched keyword still succeeds and gets an `empty` row in `STATUS` (not a failure). In monitor/search, a pasted link to a mission page or another site is reported as a failed input and doesn't stop the other links. In detail, a taken-down mission returns `expired: true` with its URL/slug title; check before treating as an active role.
- **Partial:** if `maxPages` is reached before `maxItems`, `STATUS` reports `partial: stopped at maxPages=N`; raise `maxPages`/`maxItems` or narrow filters to get the rest. `maxItems` is shared across a batch of keywords/URLs and `maxPages` is per keyword.
- **Blocked/failed pages:** check `STATUS` for failed inputs and retry later or adjust proxy/filters. Empty rows aren't charged; no network failure is hidden as a quiet day.
- **Null pay:** TJM or salary fields are null when the advertiser did not publish them; never treat as 0. A benchmark region with no paid missions omits pay fields; sample sizes (`rateSamples`/`salarySamples`) tell you how much evidence backs a percentile.
- **Monitor state:** keyed to exact inputs (keywords, location, filters, experience levels, skills, contract types, URL); changing any starts a fresh baseline for that input, so keep watch inputs stable. Quiet reruns deliver/charge nothing but advance `lastSeen`; removed rows are free. Monitor is public data only; no recruiter contacts; check Free-Work terms for republishing bulk data.
