# Gotchas: cost, dates, codes and link fields

## Cost

- Every Actor bills per returned row, and most add a small start fee. Prices change, so read them at run time from `.pricingInfos[-1]` in `apify actors info "nexgendata/ACTOR_NAME" --json --user-agent apify-awesome-skills/apify-sec-regulatory-intelligence 2>/dev/null`.
- Estimate before each run: rows cap times row price, plus the start fee. Confirm with the user above $1.
- Start with a cap of 10 to 25 and a short window. Widen after the first rows look right.
- Set the cap yourself. Several Actors default to 50 or 100 rows when it is left out.
- 13F is the easy one to overspend on: one filing can hold thousands of positions. Set `maxHoldingsPerFiling` as well as `maxFilings`.

## Dates

- Form 4, 8-K, 13D/G and 13F need `dateFrom` and `dateTo` (`YYYY-MM-DD`).
- 13F filings arrive in the 45 days after a quarter ends. Outside mid-February, mid-May, mid-August and mid-November, expect few.
- Late-filing notices cluster around 10-K and 10-Q deadlines. Use `days_back` of 90 before reporting none.
- For 13D/G, the form codes changed in December 2024: use `SCHEDULE 13D` and `SCHEDULE 13G` for current filings, `SC 13D` and `SC 13G` for older ones.
- Japan, Taiwan, Hong Kong and Singapore dates are local. Widen by a day when a fresh filing seems to be missing.

The date fields differ:

| Field style | Actors |
|---|---|
| `dateFrom` / `dateTo` | Form 4, 8-K, 13D/G, 13F, `sec-edgar-filings-api` |
| `date_from` / `date_to` | TDnet, MOPS, EDINET, MAS, ASIC, Korea IPO |
| `startDate` / `endDate` | HKEX dealings, China A-share |
| `start_date` / `end_date` | SEBI |
| `decision_date_from` / `decision_date_to` | SFC |
| `days_back`, `daysBack` or `lookbackDays` | Form D, Form 144, late filings, Reg A+, FINMA/MAS/SFC, HKEXnews, SGX |

## Company codes

- U.S.: a ticker works for listed companies. Private issuers and most Form D filers have none, so search by name and confirm the CIK.
- Japan and Taiwan: 4-digit code (Toyota `7203`, TSMC `2330`). China A-share: 6 digits (`600519`). Hong Kong: `0700`. Singapore: SGX code (`D05`).
- Company names in Japan, Taiwan and China come back in the local script. Keep the original and add an English gloss.

## Source keys the user must supply

| Actor | Input | Key |
|---|---|---|
| `nexgendata/japan-edinet-insider-filings` | `apiKey` | Free EDINET key from Japan's FSA |
| `nexgendata/japan-houjin-bangou-corporate-registry` | `nta_api_key` | Free application ID from the National Tax Agency; it can take two weeks to a month |

Check for the key before the run. Without it, these return a message instead of filings.

## Links

Link fields are not uniform. [actor-index.md](actor-index.md) names the field for each Actor. Two registries, Singapore ACRA and India MCA, return no link per row: cite the source and the registration number. On some U.S. Actors `filing_index_url` opens the company's filing list, so prefer the document field where the index names one. China A-share rows are read from Eastmoney's public data, not directly from the exchange; say so when citing them.

## Zero rows and failures

- `SUCCEEDED` with 0 rows: read `.statusMessage` in `apify runs info RUN_ID --json --user-agent apify-awesome-skills/apify-sec-regulatory-intelligence 2>/dev/null`. Enforcement and insider sources are low volume, so an empty short window is common.
- `FAILED`: usually the source did not answer, or a date or code is in the wrong format. Check the input against the live schema, then retry once.
- A misspelled input field is usually ignored, so it looks like an unfiltered result.
