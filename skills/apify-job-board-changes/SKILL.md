---
name: apify-job-board-changes
description: "Track what changed on companies' job boards: new roles, edited postings and removed jobs across Lever, Greenhouse and Ashby. Routes each company to the right Apify Actor, runs monitor mode on a schedule, and returns flat rows with changeType (new, changed, removed), title, company, team, location, workplace, salary min/max/currency/period, posting date, apply URL and full description when requested. Use when the user asks 'what changed on these companies' job boards', 'new jobs at Ripple/OpenAI/Stripe since yesterday', 'watch competitor hiring', 'monitor Lever/Greenhouse/Ashby careers pages', 'alert me when roles are added or removed', or wants a weekly changelog of a company's open roles. Pay per new or changed job, no start fee, quiet days cost nothing."
metadata:
  category: data-extraction
  keywords: "job board monitor, hiring monitor, job changes, new jobs, removed jobs, lever jobs, greenhouse jobs, ashby jobs, careers page monitor, competitor hiring, recruiting alerts, talent intelligence"
author: Redomic
author_url: https://apify.com/redomic
---

# What changed on companies' job boards

Turn "tell me what changed at these companies" into a scheduled monitor across Lever, Greenhouse and Ashby boards. Each Actor returns flat job rows; in `monitor` mode the first run records a baseline and later runs return only jobs that are `new`, `changed` (title, team, location, workplace or pay) or `removed` since the previous run.

Disclosure: the three routed Actors (`redomic/lever-jobs-monitor`, `redomic/greenhouse-jobs-monitor`, `redomic/ashby-jobs-monitor`) are built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "Watch OpenAI, Ramp and Palantir's job boards and tell me every new or removed role each morning."
- "What engineering roles did Stripe add or close on its careers page this week?"
- "Compare the last two runs of these three companies' job boards and give me the changed pay ranges."

Out of scope (the boundary):

- "Find every 'data analyst' job in Berlin across all employers." That is a cross-board search, not a company watchlist. Use `apify-open-jobs-search` or `apify-job-boards` instead.
- Workday-only or mixed-ATS career pages where you do not know the ATS: use `apify-workday-careers-feed`, which detects Workday and other systems and returns one unified careers-page table. This skill covers the three boards it names below.
- Applicant, recruiter or hiring-manager contact details: none of these Actors return personal contact information.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Company uses Lever | `redomic/lever-jobs-monitor` | community | `jobs.lever.co` boards; $0.0015 per job; monitor mode |
| Company uses Greenhouse | `redomic/greenhouse-jobs-monitor` | community | `boards.greenhouse.io` boards; $0.0015 per job; monitor mode |
| Company uses Ashby | `redomic/ashby-jobs-monitor` | community | `jobs.ashbyhq.com` boards; $0.001 per job; monitor mode is the default |
| Not sure which ATS a company uses, or Workday is on the list | see `apify-workday-careers-feed` | community | Career-site detection and Workday; use that skill instead |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party). Ask for the company's careers URL when you cannot tell which ATS hosts it: `jobs.lever.co/<token>`, `boards.greenhouse.io/<token>` or `jobs.ashbyhq.com/<token>`. All three Actors also accept the full board URL or posting URL and keep the board token.

## Workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Collect companies, board tokens/URLs and the ATS for each
- [ ] Step 2: Set monitor mode, filters and per-board caps
- [ ] Step 3: Estimate the cost and confirm if significant
- [ ] Step 4: Run each Actor for its board group; save the input as a scheduled task
- [ ] Step 5: Read baseline vs change rows and report new/changed/removed
```

### Step 1: Group companies by ATS

- Lever: `jobs.lever.co/<company>` → pass `companies: ["<company>"]`. EU boards (`jobs.eu.lever.co`) work too.
- Greenhouse: `boards.greenhouse.io/<board>` → pass `boards: ["<board>"]`.
- Ashby: `jobs.ashbyhq.com/<board>` → pass `boards: ["<board>"]`.
- One run per ATS is enough; each Actor accepts several companies/boards in a single call. Split a mixed list into one call per ATS.

### Step 2: Configure monitor mode and filters

**Set `mode: "monitor"` explicitly for Lever and Greenhouse** — their default is `jobs` (a one-time listing). Ashby defaults to `monitor`, but setting it explicitly makes the intent clear. In monitor mode:

- The **first run is the baseline** and returns all matching jobs; later runs with the same input and filters return only new, changed and removed jobs.
- Keep the same input and filters every run. Changing the watched companies, search or filters starts a new comparison baseline (for stateful monitors, scoped by input).
- Add filters to the watch: `search` (keyword), `locations`/`locationSearch`, `workplaceTypes`, `employmentTypes`, `departments`, `seniority`, `postedWithinDays` / `postedSinceDays`, `minSalary`, `skills` (Lever). Filtered-out jobs are not delivered and are not billed.
- Set a per-company cap: Lever `maxItems` default 100 (max 1000 per company); Greenhouse `maxItems` default 100 (max 1000 per board); Ashby `maxItems` default 50 (max 1000 per board). Lower it for a first baseline if the user only wants a sample.
- Keep `includeDescription: false` (default) for cheaper, smaller rows unless the user needs the full text; descriptions are needed only for analysis, not for change alerts.

### Step 3: Estimate the cost

Read the live schema/price before a large batch; prices at the time of writing are per **delivered job row**, in monitor mode billed only for new and changed jobs, with no start fee:

| Actor | Price | Example |
|---|---|---|
| `redomic/lever-jobs-monitor` | $1.50 per 1,000 jobs ($0.0015/job) | 300 jobs = $0.45; quiet monitor run = $0 |
| `redomic/greenhouse-jobs-monitor` | $1.50 per 1,000 jobs ($0.0015/job) | Airbnb's 202 open jobs = $0.30; quiet run = $0 |
| `redomic/ashby-jobs-monitor` | $1.00 per 1,000 jobs ($0.001/job) | 300 jobs = $0.30; quiet run = $0 |

The first monitor run pays for the baseline rows; later runs pay only for changes. State the per-board cap and likely baseline cost before running a large list. For a hard ceiling use `maxTotalChargeUsd` through the API/MCP interface and confirm before batches above a few dollars.

### Step 4: Run and read rows

Check the live input schema first if a field is unfamiliar:

```bash
apify actors info "redomic/lever-jobs-monitor" --input --json \
  --user-agent apify-awesome-skills/apify-job-board-changes 2>/dev/null

apify actors info "redomic/greenhouse-jobs-monitor" --input --json \
  --user-agent apify-awesome-skills/apify-job-board-changes 2>/dev/null

apify actors info "redomic/ashby-jobs-monitor" --input --json \
  --user-agent apify-awesome-skills/apify-job-board-changes 2>/dev/null
```

Lever monitor run (mode must be set):

```bash
apify actors call "redomic/lever-jobs-monitor" \
  -i '{"companies":["palantir"],"mode":"monitor","search":"engineer","maxItems":100}' \
  --json \
  --user-agent apify-awesome-skills/apify-job-board-changes \
  2>/dev/null
```

Greenhouse monitor run (mode must be set):

```bash
apify actors call "redomic/greenhouse-jobs-monitor" \
  -i '{"boards":["stripe","airbnb"],"mode":"monitor","postedSinceDays":7,"maxItems":100}' \
  --json \
  --user-agent apify-awesome-skills/apify-job-board-changes \
  2>/dev/null
```

Ashby monitor run:

```bash
apify actors call "redomic/ashby-jobs-monitor" \
  -i '{"boards":["openai","ramp"],"mode":"monitor","workplaceType":"any","maxItems":50}' \
  --json \
  --user-agent apify-awesome-skills/apify-job-board-changes \
  2>/dev/null
```

Read the dataset rows from the returned `defaultDatasetId`:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-job-board-changes 2>/dev/null
```

Per-board outcomes and run totals are in the run's key-value store as `STATUS`, `STATUS-<company>` and `SUMMARY` (Lever); check them when a board returns zero rows or looks incomplete. **Save each working input as an Apify task and schedule it** (daily or weekly) so the baseline state persists and each run returns only the delta.

### Step 5: Deliver the changelog

Filter and group rows by `changeType` (`new`, `changed`, `removed`) and by company. Report counts per company and change type, then a short table with the fields the user needs:

- Common fields: `company`, `title`, `location`, `workplaceType`, `employmentType`, `postedAt` (or Ashby `publishedAt`), `url`, `applyUrl`, `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryPeriod`, `changeType`.
- Lever also has `team`, `department`, `commitment`, `seniority`, `skills`/`responsibilities`/`descriptionText` when requested, and `closedOn` on removed jobs.
- Greenhouse also has `department`/`departments`, `offices`, `benefits` when `includeDescription` is on, `internalJobId`, `updatedAt`.
- Ashby also has `team`, `department`, `publishedAt`, `offersEquity`, `offersBonus`, `offersCommission`, `salaryBasis`, `oteMin`/`oteMax`, `isRemote`, `secondaryLocations`.

Always label the first run as a baseline, not a "change" report. On a later schedule a run with zero rows is a healthy quiet day (not an error). Report boards that returned not-found or failed statuses so no company silently drops out.

## Output fields (verified names)

**Lever:** `id`, `company`, `title`, `team`, `department`, `location`, `allLocations`, `country`, `workplaceType`, `commitment`, `employmentType`, `seniority`, `minExperienceYears`, `workAuthorization`, `postedAt`, `postedDaysAgo`, `firstSeen`, `daysOpen`, `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryPeriod`, `salaryText`, `salaryRanges`, `url`, `applyUrl`, `scrapedAt`, `changeType`, plus `closedOn` on removed monitor rows. With `includeDescription`: `descriptionText`, `descriptionHtml`. With `includeSkills`: `skills`; `includeResponsibilities`: `responsibilities`; `includeEmails`: `contactEmails`.

**Greenhouse:** `id`, `internalJobId`, `board`, `company`, `title`, `location`, `workplaceType`, `employmentType`, `seniority`, `postedAt`, `updatedAt`, `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryPeriod`, `salaryText`, `salaryRanges`, `language`, `url`, `applyUrl`, `scrapedAt`, `changeType`. With `includeDescription`: `descriptionText`, `descriptionHtml`, `department`, `departments`, `offices`, `benefits`.

**Ashby:** `id`, `board`, `title`, `department`, `team`, `location`, `city`, `region`, `country`, `secondaryLocations`, `isRemote`, `workplaceType`, `employmentType`, `seniority`, `publishedAt`, `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryPeriod`, `salaryBasis`, `salaryText`, `salaryRanges`, `compensationSummary`, `oteMin`, `oteMax`, `offersEquity`, `offersBonus`, `offersCommission`, `url`, `applyUrl`, `scrapedAt`, `changeType`.

## Troubleshooting and honest limits

- **First run says every job is `new`:** that is the monitor baseline. Keep the same input; the next run reports only actual changes. If you change the filters or watched boards, expect a new baseline.
- **A board returns 0 rows or a not-found status:** check the token against the careers URL (`jobs.lever.co/<token>`, `boards.greenhouse.io/<board>`, `jobs.ashbyhq.com/<board>`). The run keeps going for the other boards; report the failed/missing board by name. A board that is genuinely empty is a valid empty result, not a crash.
- **A job was removed before your first run:** monitor state starts at baseline; a removal can only be reported for a job seen in an earlier run, so pre-baseline removals are not backfilled. If a Lever live site is empty, its Actor may serve the last daily snapshot (up to three days old) with a status record saying so.
- **Salary is empty:** the company did not publish a range on the board. The Actors do not estimate pay; turn on `includeDescription` only where the pay is written in the posting text and you need that text.
- **A quiet run returns no rows and costs nothing:** this is expected on a scheduled watch. Do not rerun repeatedly on the same day.
- **Monitor row shape:** removed rows keep the job identity fields and change metadata; other fields may be missing. Use `id`/`url` as the stable key when merging runs.
- **Ordering/dedup:** a job can be `new` on a later run if it was re-posted with a new ID; report exactly what `changeType` says and use `url` to cross-check duplicates in your report.
