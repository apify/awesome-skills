# Actor index: apify-company-careers-watch

Read this after `SKILL.md` to confirm the request belongs here, and to see where neighbouring requests go instead.

## Routed Actor

| Platform | User intent | Actor ID | Tier | Notes |
|----------|-------------|----------|------|-------|
| Greenhouse, Lever, Ashby, SmartRecruiters, Personio, Workday | Open jobs at named companies, one-off | `isissa01/career-page-jobs-api` | community | Pay per event, $0.002 per job; input is company websites, career-page URLs or slugs |
| Same six platforms | Daily "new jobs only" watch on a company list | `isissa01/career-page-jobs-api` | community | `onlyNewJobs: true`, a distinct `monitoringId`, optional `skipExistingOnFirstRun` |
| Ashby, Lever, Personio | Published salary ranges at named companies | `isissa01/career-page-jobs-api` | community | `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryText` where the employer publishes them |

The Actor is built by this skill's author (see the Disclosure line in `SKILL.md`).

## Input recognition

| What the user gives | Example | Handled as |
|---------------------|---------|------------|
| Company website | `stripe.com`, `https://www.notion.com` | Site scanned (at most 6 pages) for the jobs board, then slug guesses |
| Greenhouse URL | `https://boards.greenhouse.io/stripe` | Greenhouse board |
| Lever URL | `https://jobs.lever.co/spotify` | Lever board |
| Ashby URL | `https://jobs.ashbyhq.com/ramp` | Ashby board |
| SmartRecruiters URL | `https://jobs.smartrecruiters.com/Ubisoft2` | SmartRecruiters board |
| Personio URL | `https://1komma5grad.jobs.personio.de` | Personio feed |
| Workday URL | `https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite` | Workday tenant and site (no slug guessing for Workday) |
| Bare slug | `figma` | Probed across Greenhouse, Lever, Ashby, SmartRecruiters, Personio |

## Requests that belong to other skills

| Request shape | Why not this skill | Go to |
|---------------|--------------------|-------|
| Role plus city or "remote" with no named companies | Market-wide search across job boards; this Actor only reads the companies you list | `apify-job-boards` or `apify-jobs-data` skill |
| "Which companies use Ashby?" or Ashby-only boards with equity flags and company discovery | Company discovery isn't offered here | `apify-ashby-jobs-scraper` skill |
| Careers pages on iCIMS, Taleo, SuccessFactors, Workable, Teamtailor or a custom site | Unsupported ATS | Tell the user; a general crawler such as `apify/website-content-crawler` can read the page text, but without a job schema |

## How to extend

1. Search for candidates: `apify actors search "careers page jobs" --json --limit 20 --user-agent apify-awesome-skills/apify-company-careers-watch 2>/dev/null`
2. Fetch an input schema: `apify actors info "ACTOR_ID" --input --json --user-agent apify-awesome-skills/apify-company-careers-watch 2>/dev/null`
3. Add a row above with the user intent that should trigger it.
