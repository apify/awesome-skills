---
name: apify-workday-careers-feed
description: "Pull live open jobs from companies' own careers pages, including Workday sites (myworkdayjobs.com, myworkdaysite.com) and Personio boards (jobs.personio.de/.com), and keep a daily feed of only new postings. Takes company names, websites or careers URLs, finds the right Workday site or Greenhouse, Lever, Ashby, Workable, SmartRecruiters or Recruitee board, and returns one row per job with title, department, locations, remote flag, posting date, apply link, salary when published, seniority (intern, entry and up) and the full description. Routes Workday companies to heyitsgautham/workday-jobs-scraper, Personio companies to redomic/personio-jobs, and the rest to heyitsgautham/career-site-jobs-scraper. Use when the user asks for jobs at named employers, a company's Workday careers page, internships or new grad roles at large companies, jobs with a stated salary, or a daily alert of new roles at a watch list of companies. Pay per job, no start fee, and companies with no jobs cost nothing."
author: Gautham Krishna (heyitsgautham), with a Personio route by Redomic
author_url: https://github.com/heyitsgautham
metadata:
  category: data-extraction
  keywords: "workday, workday-jobs, myworkdayjobs, personio, personio-jobs, careers-page, company-jobs, greenhouse, lever, ashby, workable, internships, new-grad, salary, job-alerts, ats, recruiting, apify"
---

# Jobs from company careers pages, Workday included

Disclosure: the author of this skill built and owns both of its original Actors (`heyitsgautham/workday-jobs-scraper` and `heyitsgautham/career-site-jobs-scraper`).
The Personio route was contributed by Redomic, which builds and monetises `redomic/personio-jobs`.
All routed Actors are pay-per-result Actors on Apify Store.
No referral or tracking parameters are used in this skill.

Most large employers post jobs on Workday, and each company's Workday site is its own tenant, so a user cannot search them all at once.
This skill turns a list of employers into one table of their open jobs, picks the right Actor per company, and sets up a daily feed of new postings.

## Example prompts

Prompts this skill handles:

- "Get every open software engineering job at NVIDIA, Salesforce and Boeing, with salary where they list it."
- "Find internships and new grad roles posted in the last 30 days at these 20 companies." (a pasted list of names or websites)
- "Watch Stripe, Snap and Nike's careers pages and tell me only about new roles each morning."
- "Get open jobs at Solactive and Vivid on their Personio career pages, with salary where stated."

When to use this skill instead of `apify-job-boards`, which also watches named companies:

- Use this one when any company on the list is on Workday or SmartRecruiters, or when the user gives a mixed list and does not know which system each company uses.
- Use `apify-job-boards` when every company is on Greenhouse, Lever, Ashby, Recruitee, BambooHR or Workable, or when the search is by role and place across job boards.
  Send the BambooHR companies on a mixed list there too, because neither Actor here reads BambooHR.

Out of scope (the boundary):

- "Search all jobs on LinkedIn or Indeed for 'data analyst in Berlin'." That is a job-board search across employers, not a careers-page read. Use the `apify-job-boards` skill.
- Recruiter or hiring-manager contact details. None of the routed Actors has personal contact fields.

## Prerequisites

- Apify account ([sign up](https://apify.com)).
- Authentication through `apify login`, or an `APIFY_TOKEN` environment variable (Apify Console, Settings, Integrations).

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Companies on Workday, or any `myworkdayjobs.com` / `myworkdaysite.com` link | `heyitsgautham/workday-jobs-scraper` | community | Large employers. Finds the Workday site from a company name or website |
| Companies on Greenhouse, Lever, Ashby, Workable, SmartRecruiters or Recruitee | `heyitsgautham/career-site-jobs-scraper` | community | Startups and mid-size companies. Finds the board from a name or website |
| Companies on Personio (`<name>.jobs.personio.de` or `.com`) | `redomic/personio-jobs` | community | Personio career pages: subdomain or full career-page URL; multi-company board reads and monitor mode |
| Not sure which system a company uses | Start with `heyitsgautham/career-site-jobs-scraper` | community | It answers with a free `unsupported_ats` row naming `workday` when the company uses Workday. Send that row's `input` to the Workday Actor |

The Workday and career-site Actors return the same fields per job, so those rows go in one table; the Workday Actor adds `requisitionId`.
The Personio Actor returns its own fields (listed under Personio below) and also fits one job-per-row table; keep its extra columns separate when merging.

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
   - `unsupported_ats` with any other `ats`, such as iCIMS: neither Actor reads it. Give the user the `boardUrl`.
   - `error`: the site kept failing after retries. Run that company again later.
For **Personio** companies (careers URL matches `*.jobs.personio.de` / `*.jobs.personio.com`, or the user names the Personio subdomain):
   - Run `redomic/personio-jobs` with `companies: ["solactive"]` (subdomains, full board URLs, or even a single job URL). A real board such as `solactive` is a better example than `personio-gmbh`, which may return no jobs. For a first check use `mode: "jobs"`, `includeDescription: false` for lean rows, and a small `maxItems`.
   - Remember `excludeEvergreen` is **on by default** (drops postings a year or older). Turn it off only if the user wants old/evergreen ads. `includeDescription` is on by default; turn it off or set `descriptionFormat` for smaller/faster rows.
   - An empty board is not a failed run: the run succeeds and explains per company in the key-value store **`INPUT-REPORT`** (and `INPUT-REPORT.csv`), with `input`, `status`, `org`, `jobsFound`, `jobsEmitted`, `error`. Read that report before telling the user a company has no jobs.
   - For a daily Personio feed, run `mode: "monitor"` with the same companies/filters on a schedule: the first run returns the baseline, later runs only `new`/`changed`/`removed` rows (unchanged rows are not charged). A quiet day returns no rows and costs nothing.

4. Merge the `ok` rows from both calls into one table, deduplicated on `url`.
   Count each company once, by its Workday result if it went through the second call.
   Report how many companies returned jobs, how many had none (`no_jobs`) and which were not found, unsupported or failed, so no company on the list goes missing.
5. For a feed, run the same input with `onlyNewSinceLastRun: true` on a daily Apify schedule (Console, Schedules, or the [schedules API](https://docs.apify.com/api/v2/schedules)).
   The first run returns everything and remembers it.
   Later runs return only jobs not returned before for the same site and filters, and a site with nothing new is a free `no_jobs` row.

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

Personio board read and monitor shape:

```bash
apify actors info "redomic/personio-jobs" --input --json \
  --user-agent apify-awesome-skills/apify-workday-careers-feed 2>/dev/null

apify actors call "redomic/personio-jobs" -i '{"companies":["solactive","https://vivid.jobs.personio.de"],"mode":"jobs","excludeEvergreen":true,"includeDescription":false,"maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-workday-careers-feed \
  2>/dev/null

apify actors call "redomic/personio-jobs" -i '{"companies":["solactive"],"mode":"monitor"}' \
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

**Personio rows (`redomic/personio-jobs`)** carry different fields: `id`, `globalId`, `company`, `companyOrder`, `rowInCompany`, `subcompany`, `title`, `department`, `recruitingCategory`, `office`, `additionalOffices`, `location`, `city`, `country`, `countryCode`, `workplaceType`, `isRemote`, `employmentType`, `schedule`, `seniority`, `yearsOfExperience`, `occupation`, `occupationCategory`, `salary`, `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryPeriod`, `createdAt`, `daysOpen`, `ageDays`, `companyOpenRoles`, `companyNewRoles7d`, `companyNewRoles30d`, `isNewlyPosted`, `skills`, `responsibilities`, `requirements`, `benefits`, `keywords`, `descriptionText`, `descriptionHtml`, `descriptionMarkdown`, `extractedEmails`, `url`, `applyUrl`, `firstSeenAt`, `lastSeenAt`, `closedOn`, `scrapedAt`, `changeType`. Monitor rows add `changeType` (`new`/`changed`/`removed`/`unchanged`); changed rows add `changedFields` and `changes`. `nearMatch` appears when no posting matched all filters and the rows matched the keyword only. In `companies` mode rows carry `openRoles`, `newRoles7d`, `newRoles30d`, `newlyPosted`, `salaryCoverage`, `remoteCount`, `topDepartments`.

## Cost

| Actor | Price per 1,000 jobs | Lowest tier (Gold) | Always free |
|---|---|---|---|
| `heyitsgautham/workday-jobs-scraper` | $1.00 | $0.70 | Sites not found, empty or failed, jobs your filters drop, and the name or website lookup |
| `heyitsgautham/career-site-jobs-scraper` | $1.50 | $0.90 | Boards not found, empty or failed, jobs your filters drop, and the lookup |
| `redomic/personio-jobs` | $1.50 | — | Empty/failed boards, jobs your filters drop; monitor bills only new/changed jobs and quiet days cost $0 |

Check live prices with `apify actors info` before quoting them.

Cost traps:

- A large employer can list tens of thousands of jobs. Set `maxJobsPerCompany` or `keywords` when the user wants a sample, and tell them the cap.
- A seniority or salary filter on a very large Workday site reads most job pages, so it is slow. Add `keywords` first.
- Personio: 100 jobs cost $0.15. `includeDescription` is on by default and returns HTML/text/Markdown descriptions; turn it off or set `descriptionFormat` when you only need metadata. A first `monitor` run pays for the baseline jobs; later runs pay only for new/changed jobs.

## Troubleshooting

- `ats_not_detected` on the Workday Actor: the company may not use Workday. Try the career-site Actor, or ask the user for the careers URL.
- `unsupported_ats` on the career-site Actor with `ats: "workday"`: send its `input` to the Workday Actor, not its `boardUrl`.
- `no_jobs` on the career-site Actor with `resolvedBy: "board_name"`: the board may be another company's. Send its `input` to the Workday Actor too.
- `not_found` on the Workday Actor for a link with no site after the host, such as `https://nike.wd1.myworkdayjobs.com`: run it again with the company name or website.
- Fewer jobs than the careers page shows: a few very large Workday sites serve at most 2,000 jobs per query with no filter that splits them further. The run note and the summary row (`boardSummary: true`) say when a site was read only in part.
- `salary` is empty: Workday has no pay field, so pay comes from the description, and many non-US jobs state none. The career-site Actor reads only the pay the board itself sends, and Workable boards send none.
- Seniority is empty when the title and description give no clear level, which was 22% of 41,383 Workday jobs in the author's test run. `keepJobsWithoutSeniority: true` keeps those jobs in a filtered run.
- Personio returns an empty board without failing: read `INPUT-REPORT` (`input`, `status`, `org`, `jobsFound`, `jobsEmitted`, `error`) from the run key-value store before reporting no jobs, and try a board known to have openings (`solactive`, `vivid`, `xempus`) when testing. `excludeEvergreen: true` (default) removes postings a year or older; if a board looks unexpectedly empty, try `excludeEvergreen: false`. `mode: "monitor"` first run is the baseline; a quiet later run returns no rows and costs nothing.
