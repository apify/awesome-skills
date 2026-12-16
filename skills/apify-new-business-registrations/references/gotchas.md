# Gotchas: apify-new-business-registrations

Cost guardrails, error recovery and per-Actor notes. Read on demand when building input or when a run does not look right.

## Cost guardrails

Both routed Actors are `PAY_PER_EVENT`. Prices below were read from the Apify Store on 2026-12-15; read the live `pricingInfos` (an array; the last entry is current) before quoting.

| Actor | Charged event | Price | Not charged |
|---|---|---|---|
| `plain_rows/us-business-registry` | each record saved to the dataset | $0.004 (Silver $0.0036, Gold $0.0032) | rows removed by `cityContains`, `entityTypeContains`, `activeOnly`; failed or skipped sources |
| `plain_rows/website-contact-details` | each website where an email or phone was found | $0.001 | `no-contacts`, `refused`, `skipped`, `failed` rows; the mail-server check |

Both also charge a start event of $0.00005 (the number of start events depends on run memory).

- `maxItems` is the only spend cap on the registry Actor. With no `maxItems`, a three-day run over all fifteen sources is several thousand records. Never start a run without it.
- A registry run costs at most `maxItems × $0.004`: 100 rows $0.40, 1,000 rows $4, 10,000 rows $40.
- A weekly schedule multiplies. One city source is $0.20 to $1.10 a week; unfiltered Texas is about $32 a week, about $140 a month. Say the monthly figure when the user asks for a recurring feed.
- The contact Actor has no item cap of its own; the cap is the number of websites you send. 1,000 websites cost at most $1.

### Confirmation thresholds

- Estimated cost above **$5**: tell the user the figure before running.
- Estimated cost above **$20**: require an explicit yes.
- Present every figure as "around $X".

## Common errors

| What you see | Cause | Fix |
|---|---|---|
| Run `SUCCEEDED`, status message ends "N of M queries failed; see RUN_SUMMARY." | One portal timed out or rate-limited after five attempts | Read `RUN_SUMMARY.queries[]` for `ok: false` and its `error`; rerun that source alone |
| Run `FAILED`: "Every query failed. First error: ..." | All selected portals errored | Wait and rerun; if one source keeps failing, drop it and tell the user |
| Run `FAILED`: "Registered until (...) is earlier than Registered since (...)" | Dates reversed | Swap them |
| Run `FAILED`: "Nothing to search for..." | `mode: "search"` with only one-character terms | Send a term of two or more letters or digits |
| Rows for "Acme Plumbing" | `mode: "search"` with no `searchTerms` and no `entityIds` | The Actor searched its example name; resend with real terms |
| Fewer rows than `maxItems` from a multi-source run | The cap is `ceil(maxItems / number of sources)` per source and a quiet source's share is not reused | Run the busy source alone, or raise `maxItems` |
| 0 rows from a source that should be busy | The source has not published yet | Probe with `daysBack: 60`, `maxItems: 5` and read the first `formationDate` |
| Oldest row is later than the requested start date | The 20,000-records-per-source read limit was reached, or filters were applied to a truncated read | Split the window with `registeredSince` and `registeredUntil` |
| `entry.skipped` in `RUN_SUMMARY` | Florida in search mode, or Pennsylvania with `activeOnly: true` | Expected; tell the user that source was left out and why |
| Contact row `status: "refused"` | The website declined an automated request | Leave blank; the Actor does not work around refusals and neither should you |
| Contact row `status: "no-contacts"` on a site that visibly shows an email | Contact details are drawn by JavaScript; the Actor reads HTML only | Use `contactPageUrl` or `contactFormUrl`, or raise `maxPagesPerWebsite` (max 15) if the contact page was not among the pages read |

## Actor-specific notes

### `plain_rows/us-business-registry`

- Results come newest first. Within a run, a record is returned once per `source` + `entityId`.
- `cityContains` matches the principal city **or** the mailing city. For `NY` and `TX` only the mailing city exists. For `NY`, `county` is the reliable place field.
- City spelling is the register's own: the same run returned both `Denver` and `DENVER`. The filter is case-insensitive; your own grouping must be too.
- A registered-agent office shows up as hundreds of "new local businesses". Before delivering state-registry rows as local leads, count repeated `principalStreet` values and rows where `principalStreet` equals `agentStreet`, and tell the user how many rows that leaves.
- `isActive: null` means unknown or delinquent, not inactive. Pennsylvania rows always have `status: null` and `isActive: null`.
- Los Angeles lists some businesses with a start date in the future; they appear when the date arrives.
- Chicago returns first-time licences only. One business can hold several licences.
- `phone` is the business number the city publishes (Seattle, New York City, New Orleans). It is unformatted digits. Calling and texting rules that apply to the user still apply.
- No login, cookies or proxy input exists. Do not add `proxyConfiguration`.

### `plain_rows/website-contact-details`

- One output row per website, including the ones that failed. Join on `input`.
- Fields with no value are `null` or empty on every row read, never missing. `error` is set on rows with no result.
- `primaryEmail` prefers a shared mailbox on the company's own domain. An address on a domain with no mail server is moved to the end of `emails`.
- A site with a WhatsApp link but no email or phone is `no-contacts` (free) with `whatsappNumber` and `whatsappUrl` filled.
- `address` comes from the site's structured data only.
- A run of 100 websites usually finishes in a few minutes. Three websites at `maxPagesPerWebsite: 2` took 34 seconds locally on 2026-12-15.

### `compass/crawler-google-places` (optional bridge, not the author's)

- Use only to find a website for a named business, one place per search (`maxCrawledPlacesPerSearch: 1`).
- It charges per place returned and extra for add-ons; leave `scrapeContacts`, reviews and images off for this use.
- A business licensed this week is often not on Google Maps yet. An empty result is the normal case, not an error.
- Accept a match only when street number and ZIP agree with the register row.
