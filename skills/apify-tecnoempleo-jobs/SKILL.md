---
name: apify-tecnoempleo-jobs
description: "Scrape Tecnoempleo.com IT and telecom job offers in Spain with the Apify Actor redomic/tecnoempleo-jobs. Search by keyword, province/city or remote-only, filter contract/experience/work mode/pay/date, fetch full offer details and skills, or monitor a search for new, changed and removed offers with optional Slack/Discord/Telegram/webhook alerts. Returns flat rows with title, company, city, province, country ES, workplaceType, contractType, experience, postedAt, salaryMinEur/salaryMaxEur/salaryText, skills, url, changeType and detailFetched. Use when the user asks for Spanish tech jobs, Tecnoempleo scraper/API, remote Java/Python jobs in Madrid/Barcelona, salary ranges in Spain, or a daily new-offers feed. Pay $1.20 per 1,000 delivered offers, monitor bills only new/changed, no start fee."
metadata:
  category: data-extraction
  keywords: "tecnoempleo, tecnoempleo jobs, spain tech jobs, spanish jobs, it jobs spain, remote jobs spain, java jobs madrid, python jobs barcelona, salary data spain, job monitor, recruiting spain"
author: Redomic
author_url: https://apify.com/redomic
---

# Tecnoempleo IT jobs in Spain

Turn a Spanish tech hiring question into flat offer rows with salary, skills, location and dates, or a scheduled monitor of only new/changed offers.

Disclosure: the routed Actor, `redomic/tecnoempleo-jobs`, is built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "Find remote Java jobs in Spain posted in the last 24 hours."
- "Which backend Python offers in Madrid and Barcelona pay at least €40,000?"
- "Watch these searches every morning and send me new or changed offers."

Out of scope (the boundary):

- "Jobs outside Spain or non-tech boards." This Actor covers Tecnoempleo only; for multi-country company ATS boards use `apify-open-jobs-search`, for Google Jobs use `apify-google-jobs-feed`.
- "Apply to offers or contact recruiters." The Actor reads public offers only; no login, applications or personal contact data (no recruiter names, emails or phone numbers).
- "Predict a salary when no pay is published." Salary columns stay empty unless the employer published a figure.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Search/list/detail/monitor Spanish IT offers | `redomic/tecnoempleo-jobs` | community | Keyword/province/remote search, salary/skill fields, monitor and alerts |
| Company ATS boards across countries | `apify-open-jobs-search` | community | Greenhouse/Lever/Ashby/Workday etc. |
| Google Jobs aggregator | `apify-google-jobs-feed` | community | Google Jobs index |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Choose search/detail/monitor and pin keywords/provinces
- [ ] Step 2: Build input and filters; decide detail fetching
- [ ] Step 3: Estimate cost and set maxItems/caps
- [ ] Step 4: Run, read STATUS/SUMMARY (and alert failures), fetch dataset
- [ ] Step 5: Report clearly with salary/currency caveats
```

### Step 1: Choose mode and inputs

- **Search** (`mode: "search"`, default): `query` (keyword, supports `AND`, `OR`, `AND NOT`, quoted phrases) or `queries` (several keywords; replaces `query`, dedupes offers, shares caps, tags each row with its keyword). Location: `province` (e.g. `Madrid`, `Barcelona`, `Valencia`, `Bilbao`) or `provinces` (multiple; results merged/deduped, each gets STATUS). Empty province = all Spain. Other filters: `remoteOnly` (100% remote; site filter plus post-check), `category` (e.g. `Programador`, `Tester/QA`, `Big Data`), `contractType`, `workday`, `experience`, `employmentType`, `workplaceType` (`Remote`/`Hybrid`/`On-site`, accepts Spanish aliases), `postedWithin` (`any`/`24h`), `postedFrom` (ISO date), `minSalaryEur`, `onlyWithSalary`, `startUrl` (pasted results URL), `compact` (small rows for agents).
- **Detail** (`mode: "detail"`): `jobUrls` array of full offer URLs (use full `/ofertas-trabajo/...` links, not short `rf-...` search URLs). Adds `descriptionText` and detail-only fields.
- **Monitor** (`mode: "monitor"`): same search inputs on a schedule; state is keyed by inputs (keywords sorted, provinces, filters, `postedFrom`), so different searches don't share a baseline. First run saves baseline; later runs return only `new`/`changed`/`removed` (`changeType`, `firstSeenAt`, `lastSeenAt`). Unchanged/removed offers free; quiet rerun succeeds with 0 rows and $0. Optional alerts: `webhookUrl`, `slackWebhookUrl`, `discordWebhookUrl`, `telegramBotToken`+`telegramChatId` (send per change; failed alerts counted in STATUS, never fail the run).
- **Detail fetching:** `includeDescription` defaults **true**, so the Actor opens offer pages for contract/experience/education/applicant count/pay/full text/skills (`detailFetched: true`). Set `includeDescription: false` for a faster list-only run (those fields empty, `detailFetched: false`). `maxDetailFetches` defaults to `min(maxItems, 100)`; `maxPages` default 10 (30 offers/page, max 50) stops early at `maxItems` or last page.

### Step 2: Cost and caps

Price is **$1.20 per 1,000 delivered offers** ($0.0012/result), with **no start fee**. 100 offers = $0.12; 1,000 = $1.20. Monitor charges only `new` and `changed` offers; unchanged, removed, status/summary rows and failed requests are never in the dataset and never charged. A quiet monitor day costs $0. Set `maxItems` (default 100, max 1000) to cap a run; for salary filters the Actor opens up to 100 offer pages and pages until enough paid offers match. Start with `maxItems: 10–20` for a sample. If a run could exceed a few hundred offers, state the cap/cost; above ~$5 confirm, above ~$20 get explicit confirmation. Use `maxTotalChargeUsd` through API/MCP where supported.

### Step 3: Run and read results

Fetch the live schema before unusual inputs:

```bash
apify actors info "redomic/tecnoempleo-jobs" --input --json \
  --user-agent apify-awesome-skills/apify-tecnoempleo-jobs 2>/dev/null
```

Examples:

```bash
apify actors call "redomic/tecnoempleo-jobs" \
  -i '{"mode":"search","query":"java","province":"Madrid","postedWithin":"24h","maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-tecnoempleo-jobs \
  2>/dev/null

apify actors call "redomic/tecnoempleo-jobs" \
  -i '{"mode":"search","query":"python","provinces":["Madrid","Barcelona"],"minSalaryEur":40000,"maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-tecnoempleo-jobs \
  2>/dev/null

apify actors call "redomic/tecnoempleo-jobs" \
  -i '{"mode":"monitor","query":"devops","remoteOnly":true,"maxItems":100,"slackWebhookUrl":"https://hooks.slack.com/services/..."}' \
  --json \
  --user-agent apify-awesome-skills/apify-tecnoempleo-jobs \
  2>/dev/null
```

Read rows from `defaultDatasetId`:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-tecnoempleo-jobs 2>/dev/null
```

Read the run's key-value `STATUS` array and `SUMMARY` object before delivering. They carry per-search/per-URL row counts, reasons, `offersChecked`, `offersWithPay`, webhook success/failure counts and monitor counts.

### Step 4: Deliver

- Report search filters (keywords, provinces, remote, salary floor, date window), count delivered and `detailFetched` (a row with `detailFetched: false` came from the search card when the time budget ran out or details were off; some fields are empty).
- State salary only when published: `salaryMinEur`/`salaryMaxEur` are annual EUR figures (with `salaryCurrency: EUR`, `salaryPeriod: year`), original wording in `salaryText`; empty means employer did not publish pay, not zero. `offersChecked` vs `offersWithPay` in STATUS says how many were checked and how many had pay.
- Use `country: "ES"` (ISO code) and note offers can still be remote or listed without a city/province. Don't invent a province when missing.
- For monitor runs: label the first run as baseline, report `changeType` (`new`/`changed`/`removed`) and any alert delivery failures from STATUS. A quiet rerun is healthy and free. Changing keywords/provinces/filters/date starts a new baseline.
- Provide the dataset link or CSV/JSON export; include `url`, `companyUrl`/`companyLogo` and `directApply` where returned (no recruiter names/contact).

## Output fields (verified names)

Full/search rows: `id`, `title`, `company`, `companyUrl`, `companyLogo`, `companyId`, `city`, `province`, `country`, `workplaceType`, `category`, `contractType`, `employmentType`, `experience`, `workday`, `education`, `applicantCount`, `postedAt`, `isUrgent`, `salaryMinEur`, `salaryMaxEur`, `salaryCurrency`, `salaryPeriod`, `salaryText`, `skills`, `descriptionHtml`, `descriptionSnippet`, `query`, `searchQuery`, `url`, `directApply` (enriched rows when published), `extractedUrls`/`socialProfiles` (when description has links), `detailFetched`, `scrapedAt`. Detail adds `descriptionText`. Monitor adds `changeType` (`new`/`changed`/`removed`), `firstSeenAt`, `lastSeenAt`. With `compact: true`, rows keep only `id`, `title`, `company`, `city`, `province`, `workplaceType`, `postedAt`, `salaryMinEur`, `salaryMaxEur`, `salaryCurrency`, `skills`, `descriptionSnippet`, `url` (plus monitor change fields), omitting empty values.

## Troubleshooting and honest limits

- **Keyword finds no offers:** the status row names the keyword and suggests a wider search; the run ends with an error so a scheduler can tell it apart from a quiet monitor day. Widen the keyword, remove `postedWithin: "24h"`/too-narrow province, or lower salary floor.
- **Salary filter returns empty:** if `minSalaryEur` or `onlyWithSalary` finds no qualifying pay, the status names the floor and `offersChecked`/`offersWithPay`; the run still succeeds with an honest empty result. Don't treat it as no jobs overall.
- **Unknown province:** fails the run with a clear message instead of silently searching all Spain; use a known province or big city name (`Madrid`, `Barcelona`, `Valencia`, `Bilbao`, `Sevilla`).
- **Partial detail rows:** if the run nears its time limit, it keeps card rows already collected and marks `detailFetched: false` with a partial status; some detail fields are empty. Raise time/cap or rerun fewer rows for complete detail. A pasted short `rf-...` link in `jobUrls` is a search URL; use the full offer URL.
- **Blocked/rate-limited pages:** search continues with card data when a detail page fails (`detailFetched: false`); real fetch failures show in STATUS/SUMMARY. Retry or lower `maxDetailFetches`. Webhook/Slack/Discord/Telegram failures are counted in `webhooksSent`/`webhooksFailed` and never fail the run; Telegram requires both token and chat id.
- **No personal data:** recruiter names, emails and phone numbers are not collected. `companyLogo`/`companyId` are public employer metadata. The Actor reads public pages only; pay/contract/experience are only filled when the offer page was opened and published them.
- **Monitor state:** state is tied to exact input including sorted keyword set, provinces, postedFrom and filters. Reusing a previous monitor state with changed inputs starts fresh. Unchanged and removed rows are free; `firstSeenAt` shows genuinely new offers.
