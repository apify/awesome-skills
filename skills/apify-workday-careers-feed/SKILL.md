---
name: apify-workday-careers-feed
description: "Pull live open jobs from companies' own careers pages, including Workday sites (myworkdayjobs.com, myworkdaysite.com), and keep a daily feed of only new postings. Takes company names, websites or careers URLs, finds the right Workday site or Greenhouse, Lever, Ashby, Workable, SmartRecruiters or Recruitee board, and returns one row per job with title, department, locations, remote flag, posting date, apply link, salary when published, seniority (intern, entry and up) and the full description. Routes Workday companies to heyitsgautham/workday-jobs-scraper, Personio, Teamtailor, Breezy and Oracle boards and watch lists with a free first run to isissa01/career-page-jobs-api, and the rest to heyitsgautham/career-site-jobs-scraper. Use when the user asks for jobs at named employers, a company's Workday careers page, internships or new grad roles at large companies, jobs with a stated salary, or a daily alert of new roles at a watch list of companies. Pay per job, and companies with no jobs cost nothing."
author: Gautham Krishna (heyitsgautham), with the watch-list and extra-systems route by Issa (isissa01)
author_url: https://github.com/heyitsgautham
metadata:
  category: data-extraction
  keywords: "workday, workday-jobs, myworkdayjobs, careers-page, company-jobs, greenhouse, lever, ashby, workable, personio, teamtailor, breezy, oracle-recruiting, watch-list, internships, new-grad, salary, job-alerts, ats, recruiting, apify"
---

# Jobs from company careers pages, Workday included

Disclosure: the author of this skill built and owns `heyitsgautham/workday-jobs-scraper` and `heyitsgautham/career-site-jobs-scraper`.
The route to `isissa01/career-page-jobs-api` was contributed by Issa, who built and owns that Actor.
All three are pay-per-result Actors on Apify Store.
No referral or tracking parameters are used in this skill.

Most large employers post jobs on Workday, and each company's Workday site is its own tenant, so a user cannot search them all at once.
This skill turns a list of employers into one table of their open jobs, picks the right Actor per company, and sets up a daily feed of new postings.

## Example prompts

Prompts this skill handles:

- "Get every open software engineering job at NVIDIA, Salesforce and Boeing, with salary where they list it."
- "Find internships and new grad roles posted in the last 30 days at these 20 companies." (a pasted list of names or websites)
- "Watch Stripe, Snap and Nike's careers pages and tell me only about new roles each morning."
- "Alert me about new jobs at these companies from now on. I don't need the ones already open, and tell me how many roles closed."

When to use this skill instead of `apify-job-boards`, which also watches named companies:

- Use this one when any company on the list is on Workday or SmartRecruiters, or when the user gives a mixed list and does not know which system each company uses.
- Use `apify-job-boards` when every company is on Greenhouse, Lever, Ashby, Recruitee, BambooHR or Workable, or when the search is by role and place across job boards.
  Send the BambooHR companies on a mixed list there too, because no Actor here reads BambooHR.

Out of scope (the boundary):

- "Search all jobs on LinkedIn or Indeed for 'data analyst in Berlin'." That is a job-board search across employers, not a careers-page read. Use the `apify-job-boards` skill.
- Recruiter or hiring-manager contact details. No Actor here has contact fields.

## Prerequisites

- Apify account ([sign up](https://apify.com)).
- Authentication through `apify login`, or an `APIFY_TOKEN` environment variable (Apify Console, Settings, Integrations).

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Companies on Workday, or any `myworkdayjobs.com` / `myworkdaysite.com` link | `heyitsgautham/workday-jobs-scraper` | community | Large employers. Finds the Workday site from a company name or website |
| Companies on Greenhouse, Lever, Ashby, Workable, SmartRecruiters or Recruitee | `heyitsgautham/career-site-jobs-scraper` | community | Startups and mid-size companies. Finds the board from a name or website |
| Not sure which system a company uses | Start with `heyitsgautham/career-site-jobs-scraper` | community | It answers with a free `unsupported_ats` row naming `workday` when the company uses Workday. Send that row's `input` to the Workday Actor |
| Companies on Personio, Teamtailor, Breezy or Oracle Recruiting Cloud | `isissa01/career-page-jobs-api` | community | The systems the other two do not read. The career-site Actor names them in a free `unsupported_ats` row |
| Alerts "from now on", several separate watch lists, or a count of closed jobs | `isissa01/career-page-jobs-api` | community | The first run can record today's jobs without returning or charging for them. Also reads Workday, Greenhouse, Lever, Ashby, Workable, SmartRecruiters and Recruitee, so one run covers a mixed list |

The two `heyitsgautham` Actors return the same fields per job, so their rows go in one table.
The Workday Actor adds `requisitionId`.
`isissa01/career-page-jobs-api` has its own field names, mapped under "What you get per job".

## Workflow

1. Collect the companies as names (`Boeing`), websites (`crowdstrike.com`) or careers URLs.
   Ask for filters the user cares about: keywords, locations, remote only, posted within N days, seniority, minimum salary.
2. If the user names companies you know are on Workday, or gives Workday links, call the Workday Actor with them.
   Otherwise call the career-site Actor first.
3. Read the rows by `status`.
   `ok` rows are jobs.
   On career-site output, two kinds of row go on to the Workday Actor, all in one second call with the same filters:
   - `unsupported_ats` with `ats: "workday"`: the company uses Workday.
   - `no_jobs` with `resolvedBy: "board_name"`: the board matched by name only and may belong to another company.
     `Salesforce` matches an empty Workable board this way, and its real jobs are on Workday.

   Pass each row's `input`, the name or website the user gave, and not its `boardUrl`.
   The `boardUrl` is often a bare tenant link such as `https://boeing.wd1.myworkdayjobs.com`, which can come back as `not_found` when Workday throttles the lookup.
   A name or website can also be found through the company's careers page.
   The other rows cost nothing:
   - `ambiguous`: several boards match the name. Pick the company's own from `candidates`, asking the user if unsure, and rerun with that board's URL.
   - `ats_not_detected` or `not_found`: the company was not found on that system.
   - `unsupported_ats` with `ats` of `personio`, `teamtailor`, `breezy` or `oracle`: send the row's `input` to `isissa01/career-page-jobs-api`, in one call for all of them.
     Pass the `input` here too, because the `boardUrl` can lack the company, as in `https://app.teamtailor.com`.
     If the `input` was a company name and it is not found, use the company's website.
   - `unsupported_ats` with `rippling`: the same Actor reads it, but Rippling often blocks the request. If the company is in `ERRORS`, run it again later.
   - `unsupported_ats` with any other `ats`, such as iCIMS: no Actor here reads it. Give the user the `boardUrl`.
   - `error`: the site kept failing after retries. Run that company again later.
4. Merge the job rows from all calls into one table, deduplicated on `url` (`applyUrl` on `isissa01/career-page-jobs-api` rows).
   Count each company once, by its result from the last Actor it was sent to.
   Report how many companies returned jobs, how many had none (`no_jobs`) and which were not found, unsupported or failed, so no company on the list goes missing.
5. For a feed, run the same input with `onlyNewSinceLastRun: true` on a daily Apify schedule (Console, Schedules, or the [schedules API](https://docs.apify.com/api/v2/schedules)).
   The first run returns everything and remembers it.
   Later runs return only jobs not returned before for the same site and filters, and a site with nothing new is a free `no_jobs` row.
   If the user wants alerts from now on, separate lists or closed jobs, use the watch list below instead.

## Watch lists with a free first run

Use `isissa01/career-page-jobs-api` with `onlyNewJobs: true`:

- `skipExistingOnFirstRun: true` records the jobs open today as the starting point, returns none and charges for none.
  Leave it off when the user also wants today's full list, which is then charged once.
- `monitoringId` names the watch list, and each name has its own memory.
  Reuse it on every run of the same list.
  Use a different one for each list and each `searchText`, or two lists that share a company take each other's new jobs.
  Runs of a saved task use the task ID when it is not set.
- `maxJobsPerCompany` (default 500, up to 5,000) must stay above each company's number of open jobs.
  With a lower cap, old jobs that the cap hid can come back later as new, and closed jobs are not counted.

After each run, read two records from the run's key-value store before reporting:

- `RUN_SUMMARY` has one entry per company that was read: `jobsFound`, `jobsMatched`, `jobsPushed` (the jobs charged), `firstRun` and `jobsClosed` (jobs recorded earlier that are no longer listed).
- `ERRORS` lists each company that could not be read, with the reason. It is absent when there were none.
  Name these companies to the user as not covered.
  A company whose board is empty is not an error: it is in `RUN_SUMMARY` with `jobsFound: 0`.

An empty dataset on a later run means no new jobs, as long as `ERRORS` is absent.

## Run it with the Apify CLI

Check the live input schema and price before a big batch:

```bash
apify actors info "heyitsgautham/workday-jobs-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-workday-careers-feed \
  2>/dev/null
```

Engineering jobs in the US at three Workday employers, from names, URLs and a website:

```bash
apify actors call "heyitsgautham/workday-jobs-scraper" -i '{"companies":["https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite","Boeing","crowdstrike.com"],"keywords":["engineer"],"locations":["US"],"maxJobsPerCompany":200}' \
  --json \
  --user-agent apify-awesome-skills/apify-workday-careers-feed \
  2>/dev/null
```

Internships and entry-level roles posted in the last 30 days:

```bash
apify actors call "heyitsgautham/workday-jobs-scraper" -i '{"companies":["Boeing","Salesforce","Capital One"],"seniority":["intern","entry"],"postedWithinDays":30,"keywords":["software","data"]}' \
  --json \
  --user-agent apify-awesome-skills/apify-workday-careers-feed \
  2>/dev/null
```

Jobs whose description states at least $150,000 a year:

```bash
apify actors call "heyitsgautham/workday-jobs-scraper" -i '{"companies":["nvidia.wd5.myworkdayjobs.com"],"minSalary":150000,"salaryCurrency":"USD","salaryPeriod":"YEAR"}' \
  --json \
  --user-agent apify-awesome-skills/apify-workday-careers-feed \
  2>/dev/null
```

Startups on other systems, from websites and names:

```bash
apify actors call "heyitsgautham/career-site-jobs-scraper" -i '{"companies":["stripe.com","Scale AI","https://jobs.lever.co/outreach"],"remoteOnly":true}' \
  --json \
  --user-agent apify-awesome-skills/apify-workday-careers-feed \
  2>/dev/null
```

The handoff, for companies the career-site Actor reported as `workday` or as `no_jobs` matched by name only:

```bash
apify actors call "heyitsgautham/workday-jobs-scraper" -i '{"companies":["Boeing","crowdstrike.com","Salesforce"],"maxJobsPerCompany":50}' \
  --json \
  --user-agent apify-awesome-skills/apify-workday-careers-feed \
  2>/dev/null
```

The daily feed shape, to save as a task and schedule:

```bash
apify actors call "heyitsgautham/workday-jobs-scraper" -i '{"companies":["Snap","Nike","Boeing"],"onlyNewSinceLastRun":true}' \
  --json \
  --user-agent apify-awesome-skills/apify-workday-careers-feed \
  2>/dev/null
```

Companies the career-site Actor reported as `personio`, `teamtailor`, `breezy` or `oracle`:

```bash
apify actors call "isissa01/career-page-jobs-api" -i '{"sources":["https://solactive.jobs.personio.de","polestar.com","jpmorganchase.com"],"maxJobsPerCompany":10,"includeDescriptions":false}' \
  --json \
  --user-agent apify-awesome-skills/apify-workday-careers-feed \
  2>/dev/null
```

A watch list that starts from now. Run the same input again for each check, or save it as a task and schedule it:

```bash
apify actors call "isissa01/career-page-jobs-api" -i '{"sources":["stripe.com","polestar.com","https://solactive.jobs.personio.de"],"onlyNewJobs":true,"skipExistingOnFirstRun":true,"monitoringId":"my-watch-list","maxJobsPerCompany":2000,"includeDescriptions":false}' \
  --json \
  --user-agent apify-awesome-skills/apify-workday-careers-feed \
  2>/dev/null
```

Its coverage records, with the run's `defaultKeyValueStoreId` (use `ERRORS` in the same way):

```bash
apify key-value-stores get-value <KEY_VALUE_STORE_ID> RUN_SUMMARY \
  --user-agent apify-awesome-skills/apify-workday-careers-feed \
  2>/dev/null
```

Read the rows back from a finished run:

```bash
apify datasets get-items <DATASET_ID> --format json \
  --user-agent apify-awesome-skills/apify-workday-careers-feed \
  2>/dev/null
```

## What you get per job

`status`, `company`, `ats`, `title`, `department`, `location`, `locations`, `country`, `isRemote`, `workplaceType`, `employmentType`, `postedAt`, `jobId`, `url`, `applyUrl`, `salary` (`{min, max, currency, period, text}` or empty), `seniority`, `descriptionText`, `descriptionHtml`.
The Workday Actor adds `requisitionId`.
Resolved inputs also carry `boardUrl`, `resolvedBy` and `resolvedFrom`, so the user can see which site was used.

`isissa01/career-page-jobs-api` rows have no `status` and leave out fields the board does not publish.
To put them in the same table:

| Shared column | Field on these rows |
|---|---|
| `url`, `applyUrl` | `applyUrl` |
| `jobId` | `id` (`{ats}:{board}:{job id}`, stable across runs) |
| `location` | first entry of `locations` |
| `salary` | `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryText` |
| `seniority` | `experienceLevel`, in the board's own words |
| `descriptionText` | `description` |

`company`, `ats`, `title`, `department`, `locations`, `isRemote`, `employmentType` and `postedAt` have the same names.

## Cost

| Actor | Price per 1,000 jobs | Lowest tier (Gold) | Always free |
|---|---|---|---|
| `heyitsgautham/workday-jobs-scraper` | $1.00 | $0.70 | Sites not found, empty or failed, jobs your filters drop, and the name or website lookup |
| `heyitsgautham/career-site-jobs-scraper` | $1.50 | $0.90 | Boards not found, empty or failed, jobs your filters drop, and the lookup |
| `isissa01/career-page-jobs-api` | $2.00 | $1.60 | Companies not found, empty or failed, jobs `searchText` drops, the lookup, and a first watch run with `skipExistingOnFirstRun` |

Check live prices with `apify actors info` before quoting them.

Cost traps:

- A large employer can list tens of thousands of jobs. Set `maxJobsPerCompany` or `keywords` when the user wants a sample, and tell them the cap.
- A seniority or salary filter on a very large Workday site reads most job pages, so it is slow. Add `keywords` first.
- `isissa01/career-page-jobs-api` costs more per job, so for a one-off list use it only for the systems the other two do not read.
  A first watch run without `skipExistingOnFirstRun` charges for every open job.
  Each run also has a $0.00005 start fee, and a maximum run cost below $0.05 is refused.

## Troubleshooting

- `ats_not_detected` on the Workday Actor: the company may not use Workday. Try the career-site Actor, or ask the user for the careers URL.
- `unsupported_ats` on the career-site Actor with `ats: "workday"`: send its `input` to the Workday Actor, not its `boardUrl`.
- `no_jobs` on the career-site Actor with `resolvedBy: "board_name"`: the board may be another company's. Send its `input` to the Workday Actor too.
- `not_found` on the Workday Actor for a link with no site after the host, such as `https://nike.wd1.myworkdayjobs.com`: run it again with the company name or website.
- Fewer jobs than the careers page shows: a few very large Workday sites serve at most 2,000 jobs per query with no filter that splits them further. The run note and the summary row (`boardSummary: true`) say when a site was read only in part.
- `salary` is empty: Workday has no pay field, so pay comes from the description, and many non-US jobs state none. The career-site Actor reads only the pay the board itself sends, and Workable boards send none.
- Seniority is empty when the title and description give no clear level, which was 22% of 41,383 Workday jobs in the author's test run. `keepJobsWithoutSeniority: true` keeps those jobs in a filtered run.
- A company is in `ERRORS` on `isissa01/career-page-jobs-api`: no supported board was found, or the board refused the request. For "could not auto-detect", pass the careers URL. Workday and Oracle companies are not found by name, only by website or careers URL. For an HTTP or proxy error, run that company again later.
- Old jobs come back as new on a watch list: `maxJobsPerCompany` is below the company's number of open jobs, `searchText` changed, or the `monitoringId` did. Raise the cap, and keep one `monitoringId` per list and filter.
