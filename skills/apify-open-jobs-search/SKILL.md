---
name: apify-open-jobs-search
description: "Search open jobs across company career sites and ATS boards (Workday, Greenhouse, Lever, Ashby and more) using two Apify Actors: ATS Jobs Search for filtered searches, free match counts, company lead lists, live descriptions and new-jobs monitors, and Job Postings Dataset for bulk exports, newly seen jobs, closed/reposted jobs and hiring snapshots. Returns flat rows with company, title, location, country codes, workplace type, employment type, salary min/max/annual, days open, first-seen and closed dates, dataAsOf and apply URL. Use when the user asks 'find open jobs at tech companies', 'search Greenhouse/Lever/Ashby/Workday jobs', 'count how many jobs match before paying', 'export all new engineering jobs', 'what jobs closed this week', 'companies hiring in Berlin', or a daily new-jobs feed. Prices: $1.90 per 1,000 jobs (ATS Jobs Search, free countOnly) and $1.70 per 1,000 jobs (Job Postings Dataset). Always report dataAsOf."
metadata:
  category: data-extraction
  keywords: "ats jobs, open jobs, job search, greenhouse jobs, lever jobs, ashby jobs, workday jobs, job postings dataset, hiring data, job market, job monitor, new jobs, closed jobs, salary jobs, recruiting, talent intelligence"
author: Redomic
author_url: https://apify.com/redomic
---

# Open jobs across company boards

Find, count or export open jobs from employers' own career sites without a company list. This skill combines two Actors that share the same kind of ATS data but excel at different jobs:

- **`redomic/ats-jobs-search`** — filtered search, free pre-count, company/lead rollups, live-fetched descriptions/skills/visa signals, and stateful new-jobs monitors.
- **`redomic/job-postings-dataset`** — bulk export and history: large exports, newly first-seen jobs, closed jobs, changes/deltas, reposts and hiring snapshots.

Disclosure: both routed Actors are built and monetised by this skill's author (Redomic).

## Example prompts

Prompts this skill handles:

- "Find remote senior Python jobs in Europe that publish a salary, up to 50 rows."
- "How many data engineer jobs in Berlin were posted in the last 7 days? Count first before spending."
- "Export newly seen engineering jobs from yesterday with company, location, salary and apply URL."
- "Which roles closed in the last week at these companies, and which companies are newly hiring?"
- "Watch these company boards and send me only new roles each morning."

Out of scope (the boundary):

- "Scrape LinkedIn, Indeed or Glassdoor directly." This skill reads employers' ATS boards, not consumer job boards. Use `apify-job-boards` for those boards; use `apify-google-jobs-feed` for Google Jobs.
- "Apply to these jobs for me" or anything needing candidate profiles, recruiter contacts or logged-in content. Public postings only; no personal data of applicants.
- Regional specialist boards (Tecnoempleo, Free-Work) or pure historical closure/time-to-fill data: use `apify-tecnoempleo-jobs`, `apify-free-work-jobs-scraper` or `apify-expired-jobs-daily` when those are the requested sources.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Filtered search, count before paying, company lead lists, live descriptions, monitor | `redomic/ats-jobs-search` | community | Rich filters (`keywords`, `countries`, `locations`, `remoteOnly`, `hasSalary`, `minSalary`, `seniority`, `skills`, `visaSponsorship`), `countOnly` (free), `output: "companies"` / `"hiring_answer"`, `onlyNewSinceLastRun` monitor; $1.90/1,000 rows ($0.0019/job) |
| Bulk export, historical closings, new/closed delta, very large runs | `redomic/job-postings-dataset` | community | `snapshot` / `new` / `changes` modes, large `maxItems` (0 = no cap), `firstSeen`/`closedOn`/`daysOpen`, `newlyHiringCompanies`, `cursor: "auto"`, `output: "events"`; $1.70/1,000 jobs ($0.0017/job) |
| One company or a few named employers, any ATS | `redomic/ats-jobs-search` with `company`/`companies` or `companyDomains` | community | `company` is the one-field front door: name or careers URL; returns jobs or a company hiring answer |
| Wait, I don't know which ATS a company uses and want career-page detection including Workday | see `apify-workday-careers-feed` | community | Career-site detection + Workday; this skill searches the indexed ATS store instead |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Freshness and counts — read `dataAsOf` every time

The store is collected daily around 23:00 UTC, but **actual freshness varies**; do not assume a run is from today. Before delivering anything:

1. Read `dataAsOf` from the dataset rows, run summary/status and `RECEIPT` record (key `RECEIPT` in the run's key-value store).
2. Report the snapshot date to the user, e.g. "snapshot as of 2026-12-11". If it is more than a couple of days old for a date-sensitive request, say so clearly; do not promise "live" or "today's jobs". For truly live checks of a few known employers, use `apify-workday-careers-feed` or the company's careers page.
3. Do not quote hard-coded total job/company counts from documentation; use the live counts from `countOnly` (ATS) or `liveCounts`/summary/`RECEIPT` fields, and label them with `dataAsOf`.
4. `RECEIPT` also carries `coverageByFreshness`, `sourceAtsCount`, `historyCeilingDays`, `weakFlags`, `evergreenShare180dPlus` and `aggregatorShare`. Read `weakFlags` before trusting a trend claim; never claim hiring velocity beyond `historyCeilingDays`.

## Workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Choose Actor by request shape (search/count/monitor vs bulk/history)
- [ ] Step 2: Build input; use countOnly/free preview for a paid search
- [ ] Step 3: Estimate cost and cap maxItems; confirm if significant
- [ ] Step 4: Run, read RECEIPT/summary/status and dataset
- [ ] Step 5: Validate freshness, filters and empty reasons; deliver
```

### Step 1: Pick the Actor

- **Search / filter / count / lead list / live description / monitor** → `redomic/ats-jobs-search`.
- **Bulk export / all matches / new or closed history / delta / hiring brief** → `redomic/job-postings-dataset`.
- If the user only needs a number or wants to avoid paying for zero hits, run `ats-jobs-search` with `countOnly: true` first (free, returns no dataset rows). Then use its matched/scanned counts to set `maxItems` on the paid run.

### Step 2: Build the input

**ATS Jobs Search key inputs** (live schema wins):

- `company` (one-field front door: employer name or careers URL/domain) or `companies` / `companyDomains` arrays.
- `keywords` (title words, `any` by default; `keywordMatch: "all"` for all), `keywordsInDepartment`, `excludeKeywords`, `searchDescription`, `skills`, `benefits`, `minExperienceYears`, `visaSponsorship`.
- `countries` (ISO-2 codes, e.g. `["DE","GB"]`), `locations`, `cities`, `excludeLocations`, `remoteOnly`, `workplaceTypes`, `employmentTypes`, `departments`, `roleFamilies`, `seniority`, `ats`, `companies`, `excludeCompanies`, `includeAggregators` (default false), `includeGeneralApplications` (default false).
- Time: `postedWithinDays` (default **30**; set `0` for any date), `postedAfter`/`postedBefore`, `firstSeenWithinDays` (newly first-seen in the crawl), `excludeEvergreen` (default **true**: drops ads posted >180 days ago that are still open), `includeClosed`/`closedWithinDays`, `asOfDate`, `changedBetween`.
- Pay: `hasSalary`, `salaryCurrency`, `minSalary`, `maxSalary` (top-of-range annualised: hourly ×2080, monthly ×12).
- Outputs: `output` (`jobs` default; `companies` lead list; `hiring_answer`; `company_hiring_snapshot`), `groupSameTitle` (default true; bills once when same title in many locations), `sort`, `page`, `maxPerCompany`, `maxCompanies`, `maxItems` (default 20), `includeDescription` (default false; live-fetches description text/skills/benefits), `countOnly` (free preview with `matched`, `scanned`, `dataAsOf`, `openJobsIndexed`, `closedJobsIndexed`).
- Monitor: `onlyNewSinceLastRun`, `onlyChanged`, `stateKey` (separate baselines for independent watches), `webhookUrl`, `deliveryMode` (`diff`/`full`), `webhookSecret`, `newlyHiringCompanies`, `minCompanyNewRoles7d`.

**Job Postings Dataset key inputs**:

- `mode`: `snapshot` (all open matching), `new` (jobs first seen within `newWithinDays`, default 1), `changes` (new and closed since previous run with same filters).
- Filters: `search` (all words), `companies`, `countries`, `locations`, `postedWithinDays` (default **30**; set `0` for any date), `hasSalary`, `titleContains`/`excludeTitleKeywords`, `roleFamilies`, `seniority`, `employmentTypes`, `remoteOnly`, `excludeCompanies`, `ats`, `includeAggregators` (default false), `includeEvergreen` (default false), `minSalary`/`maxSalary`, `minPostedAgeDays`, `confirmedOpenDays` (freshness band; e.g. 7 keeps only jobs first seen within 7 days of `dataAsOf`).
- Limits/output: `maxItems` (default 100; `0` = no cap — warn the user, can be huge), `newWithinDays`, `newlyHiringCompanies`/`newlyHiringWithinDays`, `cursor: "auto"` (append-only delta for scheduled runs), `output` (`rows` default; `events` daily delta; `brief` produces one State of Hiring summary row with no job rows), `outputFormat: "sheets_flat"` for flat spreadsheet columns.
- Preview: use `output: "brief"` or a tiny `maxItems` for a sample; read `dataAsOf` and the receipt.

### Step 3: Cost and caps

Live prices at the time of writing (confirm with `apify actors info` before a large run; free plan rates):

| Actor | Price | Examples | Free / uncharged |
|---|---|---|---|
| `redomic/ats-jobs-search` | **$1.90 per 1,000 rows** ($0.0019/job; same per company row in lead-list mode) | 50 jobs = $0.095; 1,000 jobs = $1.90 | `countOnly`, status rows, failed/empty searches, and jobs removed by filters are not billed; `groupSameTitle` dedupes and bills once |
| `redomic/job-postings-dataset` | **$1.70 per 1,000 jobs** ($0.0017/job) | 100 jobs = $0.17; 10,000 jobs = $17; full default 30-day export can be tens of thousands of matches (read `dataAsOf`/counts first) | no start fee; `changes` mode quiet day costs $0; status/receipt rows are not jobs |

Always set an explicit `maxItems` for the user's need. For `job-postings-dataset` never set `maxItems: 0` without warning the user that it returns every match. For a first run start at 20–100 rows, show the shape, then scale. If estimated cost exceeds about $5, state the estimate and cap; get confirmation above $20. Through the API/MCP interface you can also set `maxTotalChargeUsd` where supported.

### Step 4: Run and read results

Fetch the live schema when unsure:

```bash
apify actors info "redomic/ats-jobs-search" --input --json \
  --user-agent apify-awesome-skills/apify-open-jobs-search 2>/dev/null

apify actors info "redomic/job-postings-dataset" --input --json \
  --user-agent apify-awesome-skills/apify-open-jobs-search 2>/dev/null
```

Free count before a search:

```bash
apify actors call "redomic/ats-jobs-search" \
  -i '{"keywords":["data engineer"],"locations":["Berlin"],"postedWithinDays":7,"countOnly":true}' \
  --json \
  --user-agent apify-awesome-skills/apify-open-jobs-search \
  2>/dev/null
```

Filtered job search (paid, capped):

```bash
apify actors call "redomic/ats-jobs-search" \
  -i '{"keywords":["python","backend"],"countries":["DE","NL"],"remoteOnly":true,"hasSalary":true,"keywordsInDepartment":false,"excludeEvergreen":true,"maxItems":50,"sort":"newest"}' \
  --json \
  --user-agent apify-awesome-skills/apify-open-jobs-search \
  2>/dev/null
```

Bulk/new/closed export:

```bash
apify actors call "redomic/job-postings-dataset" \
  -i '{"mode":"new","newWithinDays":1,"countries":["Germany"],"roleFamilies":["Engineering"],"hasSalary":true,"maxItems":100}' \
  --json \
  --user-agent apify-awesome-skills/apify-open-jobs-search \
  2>/dev/null

apify actors call "redomic/job-postings-dataset" \
  -i '{"mode":"changes","companies":["spotify"],"maxItems":50}' \
  --json \
  --user-agent apify-awesome-skills/apify-open-jobs-search \
  2>/dev/null
```

Read rows from the returned `defaultDatasetId`:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-open-jobs-search 2>/dev/null
```

Read the run's key-value store (`RECEIPT`, `STATUS`, `SUMMARY`) for `dataAsOf`, counts, `weakFlags` and reasons before delivering.

### Step 5: Validate and deliver

- Report the count, `dataAsOf`, the filters used and the dataset link. If the user asked for "new"/"today", confirm `dataAsOf` and `firstSeen`/`mode: "new"` align rather than relabeling old rows.
- Never invent salaries: leave missing `salaryMin`/`salaryMax` blank and report how many rows have pay. Annual fields (`salaryAnnualMin`/`salaryAnnualMax`) use 2080 hours / 12 months; don't compare raw hourly and yearly values without converting.
- Dedupe carefully: `groupSameTitle: true` (ATS default) groups same title across locations and adds `locationCount`/`otherLocations`; Job Postings Dataset removes duplicate postings across boards by company+title+location. Report that grouping occurred.
- Excluded categories matter: aggregators and evergreen ads are off by default; say when they were excluded (summary/status has counts). If the user wants them, turn on `includeAggregators: true` / `includeEvergreen: true` explicitly.
- For monitor runs: first run is a baseline; later quiet days return 0 rows and cost nothing. Keep `stateKey`/filters consistent so the comparison stays valid. Report quiet days as "no new jobs", not as a failed run.

## Output fields (verified names)

**ATS Jobs Search job row:** `company`, `ats`, `board`, `id`, `title`, `department`, `roleFamily`, `seniority`, `location`, `city`, `otherLocations`, `countryCodes`, `workplaceType`, `remote`, `employmentType`, `postedAt`, `postedDaysAgo`, `firstSeen`, `daysOpen`, `closedOn`, `evergreen`, `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryPeriod`, `salaryAnnualMin`, `salaryAnnualMax`, `companyOpenRoles`, `companyNewRoles7d`, `matchScore`, `matchedIn`, `url`, `companyBoardUrl`, `dataAsOf`; with descriptions: `descriptionText`, `descriptionSnippet`, `descriptionHtml`, `descriptionMarkdown`, `yearsExperienceMin`, `visaSponsorship`, `skills`, `benefits`; with `onlyChanged`: `changeStatus` (`new`, `updated`, `closed`).

**ATS Jobs Search company row (`output: "companies"`):** `company`, `ats`, `board`, `boardUrl`, `matchingJobs`, `newMatchingJobs7d`, `companyOpenRoles`, `remoteShare`, `salaryAnnualMinUsd`, `salaryAnnualMaxUsd`, `topDepartments`, `sampleTitles`, `closedJobs30d`, `medianDaysOpenClosed30d`, `latestPostedAt`, `dataAsOf`.

**ATS run receipt / summary:** `dataAsOf`, `n`, `coverageByFreshness`, `sourceAtsCount`, `historyCeilingDays`, `weakFlags`, `evergreenShare180dPlus`, `aggregatorShare`, `evergreenExcluded`, `aggregatorsExcluded`, `stateKey`, `page`, `matched`, `returned`, and for a search `resolutionReceipt` (canonical matches/typos for companies, roles, locations).

**Job Postings Dataset row (`output: "rows"`):** `changeType` (`open`, `new`, `closed`), `id`, `company`, `ats`, `board`, `title`, `department`, `location`, `countryCode`, `workplaceType`, `employmentType`, `postedAt`, `postedAgeDays`, `url`, `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryPeriod`, `salaryText`, `roleFamily`, `seniority`, `firstSeen`, `trackedSince`, `generalApplication`, `evergreen`, `closedOn`, `daysOpen`, `dataAsOf`. With `output: "events"` (daily delta) there are new/changed/closed events with `asOf`, source board and salary/location diffs.

## Troubleshooting and honest limits

- **An empty result from the default filters is usually not a bug.** Both Actors default to `postedWithinDays: 30` and exclude evergreen ads. The status/summary carries `olderMatches` / a reason and tells you the exact input to bring them back: set `postedWithinDays: 0` and `includeEvergreen: true` (Job Postings Dataset) or `excludeEvergreen: false` / `postedWithinDays: 0` (ATS). Read `STATUS` before concluding the store has no jobs.
- **Before paying for a search that might match nothing:** use ATS `countOnly: true` (free). It returns matched/scanned counts, `openJobsIndexed`, `closedJobsIndexed`, `trackingCoverage` and `dataAsOf`.
- **Unknown or misspelled company/location:** ATS `resolutionReceipt` names the canonical match, whether it was a typo, and lists real values from the store. For single-company lookups, `company` resolves a name, website or careers URL (`stripe.com`, `https://boards.greenhouse.io/stripe`). If resolution fails, ask for the careers URL or use `apify-workday-careers-feed`.
- **Empty snapshot while the index lists open jobs:** Job Postings Dataset ends `FAILED` and records the reason in `STATUS` instead of shipping an empty file. Report the run as failed and retry later; do not present an empty dataset as "no jobs".
- **Stale `dataAsOf`:** the daily crawl can lag or be skipped. Always include `dataAsOf` in the answer; if the user needs today's live openings, tell them the snapshot date and, for a few known employers, offer a live careers-page check via `apify-workday-careers-feed`.
- **A job's pay is empty:** employer did not publish a range (or it is written only in the description). Turn on `includeDescription`/`searchDescription` (ATS) when needed; the Actor never estimates a missing salary. ATS min/max salary filters compare the annualised top of range; jobs with no pay are excluded by `hasSalary`.
- **Titles repeated in many cities:** ATS `groupSameTitle` (default true) returns one row with `locationCount`/`otherLocations` and bills once. Set false if the user wants one row per location.
- **Monitor mode:** first run saves the baseline; later runs return only new/changed/closed rows. Use a distinct `stateKey` per independent client/watch. A quiet day has 0 rows and costs nothing. For enrichments like `includeDescription`/`skills`/`benefits`, ATS reads descriptions for the newest 500 candidates and live-fetches from company boards; this can be slower than a metadata-only search.
- **Large exports:** `maxItems: 0` on Job Postings Dataset can return every match and can be very large/slow; set an explicit cap and state the estimated cost. Use `cursor: "auto"` or `mode: "changes"` for incremental scheduled syncs instead of re-exporting everything.
