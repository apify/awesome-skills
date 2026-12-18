---
name: apify-linkedin-jobs
description: Find LinkedIn job listings without a LinkedIn login and pay only for jobs matching your filters (filtered-out jobs are free). Use when the user asks to search LinkedIn jobs, monitor new job postings, build a job list for recruiting or job hunting, or get structured job data (title, company, location, salary text, URL) via Apify. Requires an Apify account/token or Apify MCP.
author: leadharbor
author_url: https://apify.com/leadharbor
metadata:
  keywords: [linkedin, jobs, job search, recruiting, hiring, apify, mcp]
  category: data-extraction
---

# LinkedIn Jobs Scraper (leadharbor)

Actor: `leadharbor/linkedin-jobs-scraper` — https://apify.com/leadharbor/linkedin-jobs-scraper
MCP: `https://mcp.apify.com?tools=leadharbor/linkedin-jobs-scraper`

## When to use
- "Find software engineer jobs in New York posted this week"
- Recurring monitoring of new postings for a role/location
- Building a structured job dataset for analysis, alerts, or a job board
Do NOT use for LinkedIn profiles/people search — this Actor returns job listings only. No LinkedIn login or cookies are needed.

## Cost (quote this before running)
- $0.60 per 1,000 **matching** jobs (Silver $0.51, Gold $0.42); filtered-out jobs are free.
- Optional full job-detail fetch: $1.00 per 1,000 detail fetches. Run start: $0.00005.
- Math: 50 matching jobs ≈ $0.03. 1,000 matching jobs = $0.60. Always cap with `maxJobsPerKeyword` and tell the user the worst-case cost = cap × $0.0006 (+ details if enabled).

## Canonical input (start here)
```json
{
  "keywords": ["software engineer"],
  "location": "New York, United States",
  "maxJobsPerKeyword": 50,
  "datePosted": "pastWeek",
  "titleInclude": ["engineer"],
  "fetchDetails": false
}
```
Notes: `keywords` is required for meaningful results unless using `searchUrls`/`companyIds`/`jobIds`. `onlyRelevant` requires `scoreRelevance` to also be enabled.

## Output (flat rows, one per job)
`jobId, title, company, companyUrl, location, postedText, postedAt, salaryText, url, keyword, searchLocation, scrapedAt`
Salary is present only when the listing shows it — never invent salary, dates, or company details.

## How to run
- MCP: connect `https://mcp.apify.com?tools=leadharbor/linkedin-jobs-scraper` and call the Actor tool with the input above.
- API: `POST https://api.apify.com/v2/acts/leadharbor~linkedin-jobs-scraper/run-sync-get-dataset-items` with `Authorization: Bearer <APIFY_TOKEN>` and the JSON input as body.

## Failure modes
- 0 results: broaden keywords, widen `datePosted`, check location spelling ("City, Country").
- Fewer results than cap: LinkedIn simply has fewer matching public listings; filtered-out jobs were not charged.
- Auth error: token missing/invalid — ask the user for their Apify token; never hard-code one.
- Timeout on large caps: lower `maxJobsPerKeyword` or split by keyword/location.

## Disclosure
This skill routes to an Actor built by its author (leadharbor). Prices above are the Actor's published pay-per-event prices as of Dec 2026; confirm on the Store page before large runs.
