---
name: apify-google-jobs-feed
description: "Pull job postings from Google Jobs (the jobs panel in Google Search) as flat, structured rows with the Google Jobs Scraper Actor (redomic/google-jobs): title, company, location, posting date and age, salary range parsed into min/max/period and yearly equivalents, job type, benefits, full description, and every apply link (Indeed, LinkedIn, company careers sites and more) in one row per job. Takes a plain search query plus optional location, country edition, date-posted window and job type. Covers the US, UK, Canada, India, Singapore, Brazil, Mexico, Germany, Austria, France, Spain, Portugal, Italy and other Google Jobs editions. Use when the user asks to scrape Google Jobs, search jobs across job boards at once, collect job postings with salaries, build a jobs feed or hiring-signal list for a role and city, track new postings since yesterday, compare salaries for a role across cities or countries, or export job listings to CSV/JSON. Billed per job row delivered; status and empty rows are never charged."
metadata:
  category: data-extraction
  keywords: "google jobs, google jobs api, job postings, job scraper, jobs feed, salary data, hiring signals, job board aggregator, recruiting data, labor market"
author: Redomic
author_url: https://apify.com/redomic
---

# Google Jobs feed

Turn a job search ("data engineer", "Berlin") into structured job rows from Google Jobs, which aggregates postings from Indeed, LinkedIn, Glassdoor, ZipRecruiter, company career sites and many smaller boards.

Disclosure: the routed Actor, `redomic/google-jobs`, is built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "Get the 50 newest software engineer jobs in New York with salaries"
- "Which companies posted data analyst roles in London since yesterday? Give me a CSV"
- "Compare nurse salaries in Toronto and Vancouver from current job postings"

Out of scope (the boundary):

- "Scrape LinkedIn profiles of the recruiters" — no personal profiles or contact data; recruiter names are off by default.
- Searches for EU/EEA countries outside Germany, Austria, France, Spain, Portugal and Italy, or for Australia and Japan: Google has turned its dedicated jobs view off there, so the Actor cannot return those results. Other EU/EEA locations stop at once, uncharged, with the reason in `STATUS`. Use a board-specific Actor instead.
- "Predict the salary when the posting states no pay" — the Actor never estimates missing salaries. Report how many rows have pay instead.

## When to use this skill instead of `apify-job-boards`

Both skills find jobs for a role and place, but they read different sources:

- Use **this skill** when the user asks for Google Jobs, wants postings aggregated across job boards from Google's jobs index, needs Google's `jobId` for deduplication or rechecking, or wants the parsed salary and apply links that Google shows. `apify-job-boards` documents its `google` site as blocked at the source and tells callers to leave it out; this Actor is the Google Jobs route.
- Use **`apify-job-boards`** when the request names LinkedIn, Indeed, Glassdoor or a remote job board directly, or when watching named companies' Greenhouse/Lever/Ashby careers pages is the core task. It does not cover Google Jobs; this skill does not scrape those boards directly.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

Never paste a token into a URL or into a file inside this skill; pass it as `Authorization: Bearer` (the CLI does this for you).

## Workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Turn the request into queries, place and filters
- [ ] Step 2: Fetch the live schema and check the cost cap
- [ ] Step 3: Run the Actor
- [ ] Step 4: Read rows and status records
- [ ] Step 5: Deliver the requested table (and handle salary comparisons)
```

### Step 1: Build the search

- Put each role in `query` or `queries` (up to 10 searches in one run; `queries` replaces `query`). Add `location` (city, region or `remote`) and optionally `locations` for the same role in several cities.
- Set `country` to a two-letter preset (default `US`). For supported EU presets, a location in Germany, Austria, France, Spain, Portugal or Italy automatically selects that country's Google edition and language (Berlin on `google.de`, Paris on `google.fr`, Madrid on `google.es`, Lisbon on `google.pt`, Rome on `google.it`). For an unsupported edition, try `googleDomain` (for example `google.co.jp`) — some editions serve the jobs pack on plain results even without the dedicated jobs view; unsupported ones return a status naming the edition and no rows.
- Use `datePosted` (`today`, `3days`, `week`, `month`) or `postedWithinHours` for "new since" requests instead of filtering `ageDays` downstream, so you are not charged for rows you discard.
- Add pre-billing filters where they match the request: `jobType` / `employmentTypes`, `workplaceTypes` or `remoteOnly`, `company`, `excludeCompanies`, `excludeKeywords`, `salaryOnly`, `minYearlySalary` / `maxYearlySalary`, `directApplyOnly`, `sourceBoards` / `excludeSourceBoards`, `requiredBenefits`, `noDegreeOnly`.
- Set `maxJobs` to what the user needs (default 50, maximum 200). `maxJobs` is a per-search cap and also the main spending cap.

### Step 2: Fetch the live schema and check the cost cap

```bash
apify actors info "redomic/google-jobs" --input --json \
  --user-agent apify-awesome-skills/apify-google-jobs-feed 2>/dev/null
```

The price is **$0.002 per delivered job row** until 13 January 2027, then **$0.0055 per delivered job row** (no start fee). Searches, retries, duplicates, status rows and empty runs cost nothing. Examples at the new price: 50 jobs cost about $0.275; the 200-job maximum costs about **$1.10** (currently $0.10 and $0.40). If the user wants more than 200 jobs or multiple searches, state the total possible cost and the cap before running. `maxJobs` is per search, so `queries` with several searches can multiply the cap.

### Step 3: Run the Actor

```bash
apify actors call "redomic/google-jobs" \
  -i '{"query": "data engineer", "location": "Austin", "country": "US", "datePosted": "week", "maxJobs": 50}' \
  --json \
  --user-agent apify-awesome-skills/apify-google-jobs-feed \
  2>/dev/null
```

The JSON result contains `run.id`, `run.status` and `storage.defaultDatasetId`. Read the dataset rows:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-google-jobs-feed 2>/dev/null
```

Also read the `STATUS` and `SUMMARY` key-value records when a run is `partial` or empty (see Troubleshooting): the CLI returns the run's key-value store id in the run metadata. Use `maxTotalChargeUsd` from the API/MCP interface or `maxJobs` here as a hard ceiling.

### Step 4: Check status rows and data quality

Rows with a `_status` field are per-query status records (`ok`, `partial`, `empty` with a reason), not jobs. Filter them out before analysis; they are never charged. Check `STATUS`/`SUMMARY` `billing.rowsCharged` and `chargeUsd` against the dataset size.

### Step 5: Deliver

Give the count, a short table of `title`, `company`, `location`, `salaryText` (or `salaryMin`/`salaryMax`/`salaryCurrency`/`salaryPeriod`), `postedAt`/`postedText`, `via`, and `applyUrl`; then link the dataset or export CSV/JSON. Report `partial`/`empty` searches explicitly rather than presenting an incomplete result as complete.

**Salary comparison requests** (for example "compare nurse salaries in Toronto and Vancouver"): run one query with `locations: ["Toronto", "Vancouver"]` and `country: "CA"`, or two runs with the same filters. Before comparing:

1. Keep only rows that state pay; report how many have pay and how many have none. Never fill missing pay with an estimate.
2. Prefer `salaryYearlyMin` / `salaryYearlyMax` (the Actor converts hourly, daily, weekly and monthly figures at 2,080 hours / 260 days / 52 weeks / 12 months per year) and compare within the same `salaryCurrency`. The example in the Actor's README shows hourly and yearly CAD rows side by side in Toronto, so raw `salaryMin` values are not directly comparable.
3. If most rows lack pay or a period, say the comparison is not reliable and widen the query/role instead of drawing a conclusion from a handful of rows.
4. For cross-country comparisons, convert currencies explicitly or report the original currency and the conversion date; never mix USD and CAD as if they were one unit.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Job postings across boards for a role and place, with parsed salary and apply links | `redomic/google-jobs` | community | Google Jobs index: many boards in one search, salary fields, direct apply links, job IDs |
| Board-specific or named-company careers-page jobs | see `apify-job-boards` | community | LinkedIn, Indeed, Glassdoor, remote boards, and Greenhouse/Lever/Ashby company boards |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Common inputs

- `query` / `queries`: one job search or up to 10 searches. `queries` replaces `query`.
- `location` / `locations`: city, region or `remote`; `locations` runs the same query in up to 10 places and deduplicates jobs across places.
- `country`: two-letter preset (`US`, `GB`, `CA`, `DE`, `AT`, `FR`, `ES`, `PT`, `IT`, and others listed in the Actor README), or use `googleDomain` for another edition.
- `maxJobs`: rows per search, default 50, max 200. `maxTotalChargeUsd` is supported through the API/MCP.
- Time and content filters: `datePosted`, `postedWithinHours`, `jobType`, `employmentTypes`, `workplaceTypes`, `remoteOnly`, `salaryOnly`, `minYearlySalary`/`maxYearlySalary`, `includeKeywords`, `excludeKeywords`, `company`, `excludeCompanies`, `excludeCompaniesRegex`, `excludeLocations`, `sourceBoards`, `excludeSourceBoards`, `directApplyOnly`, `requiredBenefits`, `noDegreeOnly`, `seniorityLevel`, `includeUnfilteredResults`.
- Monitoring and detail: `jobIds` (lookup saved jobs), `jobStatusMode`, `excludeJobIds`, `onlyNewJobs`, `firstSeenWithinDays`, `answerMode` (fast compact answer record), `timeBudgetSecs` (default 120), `emptySearchFallback` (default true), `includeDescription` (default true; set false for lean rows), `outputFileName`, `csvFile`, `jsonFile`, `excelFile`.

## Output fields (one row per job)

Verified field names from the Actor's dataset: `jobId`, `title`, `company`, `companyWebsite`, `location`, `workplaceType`, `workFromHome`, `via`, `postedText`, `postedAt`, `postedAtIso`, `ageDays`, `ageHours`, `salaryText`, `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryPeriod`, `salaryYearlyMin`, `salaryYearlyMax`, `salarySource`, `jobType`, `employmentType`, `jobTypes`, `seniority`, `qualification`, `benefits`, `description`, `descriptionHtml`, `highlights`, `jobHighlights`, `applyUrl`, `applySource`, `sourceDomain`, `applyLinks`, `otherApplyLinks`, `sourceSites`, `googleUrl`, `jobId`, `query`, `searchLocation`, `country`, `googleDomain`, `language`, `languageResolved`, `firstSeenAt`, `daysTracked`, `charged`, `scrapedAt`.

See [references/gotchas.md](references/gotchas.md) for cost guardrails, failure modes and edge cases.
