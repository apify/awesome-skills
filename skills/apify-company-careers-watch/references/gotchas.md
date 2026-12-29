# Gotchas: apify-company-careers-watch

Cost guardrails, error recovery and known limits for `isissa01/career-page-jobs-api`. Read this when building input or when a run looks wrong.

## Cost guardrails

The Actor is `PAY_PER_EVENT`: $0.002 per job pushed to the dataset ($2 per 1,000). There is no start fee and no charge per company, per page or for failed sources. Descriptions and salary fields cost nothing extra. Confirm the current price in the `pricingInfo` block of:

    apify actors info "isissa01/career-page-jobs-api" --json \
      --user-agent apify-awesome-skills/apify-company-careers-watch 2>/dev/null

| Situation | Upper bound to state before running |
|-----------|-------------------------------------|
| One-off snapshot | companies × `maxJobsPerCompany` × $0.002 |
| First monitoring run, `skipExistingOnFirstRun` off | Every current job at every company is billed once |
| First monitoring run, `skipExistingOnFirstRun` on | $0. The baseline is recorded without returning or billing it |
| Later monitoring runs | Only postings not delivered before. A repeat run with no new postings bills 0 jobs |
| `searchText` set | Only matching jobs are billed |

### Confirmation thresholds

- Upper bound **above $5**: tell the user the number before running.
- Upper bound **above $20**: get explicit confirmation.
- Present it as an upper bound ("at most about $X"). Most companies list fewer jobs than the cap.

To bound cost on a first look at an unknown company, run once with a low `maxJobsPerCompany` (e.g. 25), read the `found` count in `RUN_SUMMARY`, then size the real run. Don't do this for a monitoring watchlist. The capped run would set a partial baseline.

## Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| A source in `ERRORS`, 0 jobs for it | Website didn't link a supported board, slug guesses missed | Ask for the careers page URL; check for an unsupported ATS |
| Empty result for a bare slug | Lever, Ashby and SmartRecruiters answer an unknown slug with an empty list, so the probe can't tell "no jobs" from "wrong slug" | Use the website or full board URL |
| Workday company not found from its website | The careers page builds the Workday link with JavaScript | Pass the full `myworkdayjobs.com` URL including the site path |
| Old jobs reported as new | `maxJobsPerCompany` below the company's job count, or a shared `monitoringId` | Raise the cap above the job count; give each watchlist its own ID |
| Monitoring run returns nothing | No new postings since the last run with this `monitoringId` | Expected result. Report it, with closed-role counts from `RUN_SUMMARY` |
| A watchlist needs a clean restart | Stored state in the `ats-jobs-scraper-monitor` store | Change `monitoringId` rather than deleting the store, which holds other watchlists too |

## Actor-specific notes

### `isissa01/career-page-jobs-api`

- Six ATS platforms: Greenhouse, Lever, Ashby, SmartRecruiters, Personio, Workday. Nothing else.
- Website lookup reads public HTML only, at most 6 pages per site. A site that blocks automated visitors falls back to slug guessing.
- Salary fields come only from Ashby, Lever and Personio. Greenhouse, SmartRecruiters and Workday list feeds don't expose pay.
- SmartRecruiters and Workday descriptions cost one extra request per job and are skipped for companies with more than 300 open roles.
- Workday list pages give a relative `postedOnRaw` ("Posted 3+ Days Ago"). An ISO `postedAt` is added only when descriptions are fetched.
- Workday is fetched through Apify residential proxy by default. Its cost is included in the per-job price.
- The same company entered twice (e.g. `figma.com` and `boards.greenhouse.io/figma`) is fetched and billed once.
