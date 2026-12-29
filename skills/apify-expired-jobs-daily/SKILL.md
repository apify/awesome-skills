---
name: apify-expired-jobs-daily
description: "Track jobs that disappeared from company career sites, with dated closure evidence, using the Apify Actor redomic/expired-jobs-daily. Covers eight ATS platforms (Greenhouse, Lever, Ashby, SmartRecruiters, Workable, Teamtailor, Recruitee, Breezy) and returns flat rows with company, title, location, ats, firstSeen, lastSeen, closedOn, absentObservations, postedToCloseDays, standingDays, salary and URL. Modes for search, detail, scheduled monitor (including weekly delta), audit of your own job IDs/URLs, and per-company close-count digest. Use when the user asks for expired jobs, closed jobs, job posting removals, time-to-fill/days-open analysis, stale job cleanup, weekly closed-role reports or a dated closure feed. Pay $0.65 per 1,000 rows/events, no start fee, monitor bills only new/changed closures and quiet days cost nothing."
metadata:
  category: data-extraction
  keywords: "expired jobs, closed jobs, job closures, job removals, time to fill, hiring velocity, stale jobs, job board cleanup, ats jobs, greenhouse closures, lever closures, ashby closures, recruiting analytics"
author: Redomic
author_url: https://apify.com/redomic
---

# Expired jobs and dated closures

Turn "which roles closed / disappeared" into evidence-backed closure rows: company, title, ATS, `firstSeen`/`lastSeen`/`closedOn`, absence count and salary when posted. Closure means **no longer listed**, not proven filled.

Disclosure: the routed Actor, `redomic/expired-jobs-daily`, is built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "Which engineering roles at these companies closed in the last 7 days?"
- "Audit these 100 job URLs and tell me which are no longer listed."
- "Which companies closed the most roles this week, with median days-to-close?"
- "Send me a weekly delta of closed roles that posted over $100k."

Out of scope (the boundary):

- "Claim these roles were filled or cut." The feed observes delistings only (`closureBasis: "no longer listed"`); it does not measure hiring outcomes or headcount.
- "Backfill closures older than the tracked window." This is a rolling ~24-day feed (`historyCeilingDays`), not a full historical archive; older closures cannot be backfilled.
- "Contact details of recruiters or applicants, or ATS platforms outside the eight above." No personal contact data; sources limited to the covered ATS list.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Dated job closures, audit, monitor, weekly digest | `redomic/expired-jobs-daily` | community | Search/monitor closures, audit own IDs/URLs, monthly/daily per-company digest |
| Current open jobs / new roles | `apify-open-jobs-search` or `apify-job-board-changes` | community | Live snapshots, new/open job feeds and company-board change monitors |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Choose mode/output (search, detail, monitor, audit, digest; rows/ids/delta)
- [ ] Step 2: Build filters and decide evidence bar
- [ ] Step 3: Estimate cost and set maxItems
- [ ] Step 4: Run, read STATUS/RECEIPT/SUMMARY/GAPS, fetch dataset
- [ ] Step 5: Report window, closure basis and caveats honestly
```

### Step 1: Choose mode and output

- **Search** (`mode: "search"`, default): closure rows matching filters. `closedWithinDays` defaults to 7; `0` means full tracked history. Use `closedFrom`/`closedTo` inclusive dates to catch up on a skipped day (while still inside the rolling window); use `postedFrom`/`postedTo` to bound when roles were originally posted.
- **Detail** (`mode: "detail"`, `jobIds`): one closure row per supplied job ID or URL.
- **Monitor** (`mode: "monitor"`): stateful diff against the previous run with the same filters; returns `new`/`changed`/`removed` `changeType` rows. Set `output: "delta"` (monitor only) for the week's new/changed closures dated in the 7 days ending at snapshot.
- **Audit** (`mode: "audit"`, `jobIds`): for cleaning your own board; returns one verdict row per ID/URL (`verdict`: `closed` or `no_closure_observed`, `verdictReason`: `confirmed`, `closed_below_evidence_threshold`, `not_observed_in_window`); gaps include `observedClosedOn`. `onlyGaps: true` returns just missed closures below the evidence bar and is free.
- **Digest** (`mode: "digest"`): one row per company with `closedCount`, first/last close dates, median `postedToCloseDays`/`standingDays`, `salaryRows`/`salaryCoverage`, ATS list and window dates. Good for weekly hiring-activity reports; no job titles/URLs.
- **Compact IDs output** (`output: "ids"` in search/monitor): one dataset row with sorted `ids` and parallel `closedOn` array; billed as one event, good for database syncs.

### Step 2: Filters and evidence bar

`company`/`companies` (case-insensitive names or board tokens), `keyword` (title/department), `closedWithinDays` (default 7), `closedFrom`/`closedTo`, `postedFrom`/`postedTo`, `minSalary`/`maxSalary` (yearly; compared in posted currency with no FX conversion), `onlyWithPay`, `remoteOnly`, `location`, `ats` (array of eight platforms), `roleFamilies`, `employmentTypes`, `evergreen` (`include`/`exclude`/`only`; standing ≥180 days before disappearing), `minAbsentObservations` (default 2; set 1 to accept same-day closures), `includeGeneralApplications` (default false — talent-pool ads excluded), `maxItems` (default 500). `jobIds` for detail/audit. `minAbsentObservations` and evidence thresholds decide when a disappearance is called a closure; report them.

### Step 3: Cost and caps

Price is **$0.65 per 1,000 rows/events** ($0.00065 per `result`/`change`), no start fee. A typical 500-row daily run = about **$0.33**; 1,000 rows = $0.65. Monitor mode charges only new/changed closures; an unchanged rerun returns 0 rows and costs **$0**; removed/unchanged rows are free. `output: ids` is one event for the compact row, not one per closure. `digest` bills one result per company row; an unchanged weekly rerun is free. In `audit`, confirmed closures are billed once and then free until their verdict changes; gaps/unchanged verdicts are free. Status, receipt and summary records never enter the dataset and are never charged. Set `maxItems` to cap a single run; start with a small `maxItems`/7-day sample, then scale. For a run estimated above ~$5, state the cap and confirm; above ~$20 get explicit confirmation. Use `maxTotalChargeUsd` via API/MCP where available.

### Step 4: Run and read records

```bash
apify actors info "redomic/expired-jobs-daily" --input --json \
  --user-agent apify-awesome-skills/apify-expired-jobs-daily 2>/dev/null
```

Examples:

```bash
apify actors call "redomic/expired-jobs-daily" \
  -i '{"mode":"search","closedWithinDays":7,"roleFamilies":["Engineering"],"maxItems":50}' \
  --json \
  --user-agent apify-awesome-skills/apify-expired-jobs-daily \
  2>/dev/null

apify actors call "redomic/expired-jobs-daily" \
  -i '{"mode":"audit","jobIds":["a1f46cab-6e47-4203-a8b8-95c2b47d60c6","https://jobs.lever.co/jobgether/f0282756-2a2a-4b9c-ae02-7c5d08c1bd02"],"onlyGaps":true}' \
  --json \
  --user-agent apify-awesome-skills/apify-expired-jobs-daily \
  2>/dev/null

apify actors call "redomic/expired-jobs-daily" \
  -i '{"mode":"digest","closedWithinDays":7,"maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-expired-jobs-daily \
  2>/dev/null
```

Read rows from `defaultDatasetId`:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-expired-jobs-daily 2>/dev/null
```

Also read `STATUS`, `RECEIPT`, `SUMMARY` (and `GAPS` in audit) from the run's key-value store when relevant: they carry `asOf`, `n`, `historyCeilingDays`, `firstSeenEarliest`, `lastSeenLatest`, `absentObservations`, `closureBasis`, `weakFlags` and window dates. A rescheduled monitor with no changes succeeds with zero rows and zero charge.

### Step 5: Deliver

- Always state the snapshot date `asOf` and `historyCeilingDays` (the real reach of the rolling window), plus `closureBasis: "no longer listed"`. Never say "filled" or "cut" — say roles disappeared from the career site.
- Show the evidence for closures when asked: `firstSeen`, `lastSeen`, `closedOn`, `absentObservations`, `daysObserved`, and where useful `postedAt`, `postedToCloseDays`, `standingDays`/`evergreenFlag`. `postedToCloseDays` is empty if no posting date was published.
- Use salary only when posted; `salaryMin`/`salaryMax`/`salaryCurrency`/`salaryPeriod` are in the employer's currency, no FX conversion. `onlyWithPay` or salary floors exclude unpriced roles; say so. `minSalary`/`maxSalary` scale hourly/monthly to yearly but never convert currency.
- In audit mode, distinguish `confirmed` closures from `closed_below_evidence_threshold` (seen in closed store but too few absent observations) and `not_observed_in_window` (ID outside tracked history). `onlyGaps` is free and lists missed closures; rerun with `minAbsentObservations: 1` to confirm same-day ones.
- In digest mode, report per-company counts/median days/window; the sum of `closedCount` equals the matching search rows. If a weekly digest rerun is unchanged it comes back free — do not mistake it for a failed run.
- For weekly delta (`mode: monitor`, `output: delta`) or daily monitor, save as a scheduled task; keep the same input/filters so state matches. The first monitor run is a baseline, later runs only diffs.

## Output fields (verified names)

Closure row: `id`, `jobKey`, `url`, `title`, `company`, `department`, `location`, `ats`, `board`, `workplaceType`, `employmentType`, `roleFamily`, `seniority`, `postedAt`, `firstSeen`, `lastSeen`, `closedOn`, `daysObserved`, `absentObservations`, `timesPosted`, `postedToCloseDays`, `standingDays`, `evergreenFlag`, `closureBasis` (always `"no longer listed"`), `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryPeriod`, `generalApplication`, `asOf`, `historyCeilingDays`, `coverageConfirmed`, `rowHash`; monitor rows add `changeType` (`new`/`changed`/`removed`). `output: ids` returns one row with `ids[]` and `closedOn[]`. Audit rows: `input`, `verdict` (`closed`/`no_closure_observed`), `verdictReason` (`confirmed`, `closed_below_evidence_threshold`, `not_observed_in_window`), `observedClosedOn` (for gaps), `closedOn`/dated fields when confirmed, `asOf`, `historyCeilingDays`. Digest rows: `company`, `board`, `ats`, `closedCount`, `firstClosedOn`, `lastClosedOn`, median `postedToCloseDays`, median `standingDays`, `salaryRows`, `salaryCoverage`, `asOf`, `historyCeilingDays`, `windowStart`, `windowEnd`. Receipts in KV: `asOf`, `n`, `historyCeilingDays`, `absentObservations`, `firstSeenEarliest`, `lastSeenLatest`, `closureBasis`, `windowStart`/`windowEnd`/`windowRows`; summary adds `standingDaysBucket`, `weakFlags`.

## Troubleshooting and honest limits

- **Search matches nothing:** succeeds with 0 rows and an `empty` reason in `STATUS`, $0 charge. Widen `closedWithinDays`, remove salary/role/company filters, or check spelling/tokens; only a broken/unreadable index or drifted feed fails the run.
- **Rolling window, no backfill:** the store holds roughly 24 days (`historyCeilingDays` as of late Nov 2026 reaches back to 31 Oct 2026); older closures age out and pre-tracking closures aren't available. Schedule the Actor and keep your own copy for longer history. Use `closedFrom`/`closedTo` to catch up missed days only inside the window; invalid dates are ignored.
- **Closure vs filled:** `closureBasis` is always "no longer listed"; `standingDays`/`evergreenFlag` describe how long an ad stood, not whether the role was filled. Say this explicitly to avoid overclaiming.
- **General applications/never-listed:** talent-pool/initiative postings (`generalApplication`) are excluded by default because their disappearance isn't a closed job; include only explicitly. Jobs are matched on ATS/board/company/title/location; duplicate closures collapse into one row with `timesPosted`.
- **Missing fields:** when an employer gives no salary/location/posting date, those fields are null/empty rather than guessed; salary rows with missing pay are excluded when a pay filter is set.
- **Monitor/audit reruns:** quiet runs succeed with no rows and no charge; removed rows are free. Monitor state is per input; changing filters starts a new baseline. `output: delta` only works in monitor mode. `onlyGaps` in audit is free and does not mark gaps as confirmed.
- **No contact data:** rows contain public job facts only; no recruiter personal data.
