# Gotchas — apify-sec-edgar-risk-diff

Cost guardrails, SEC API behavior, and error recovery for `sanonymous/sec-edgar-ai-briefing`.

## Cost guardrails

The Actor uses Apify Pay-Per-Event (PPE). Confirm the current schedule before any run:

```bash
apify actors info "sanonymous/sec-edgar-ai-briefing" --json --user-agent apify-awesome-skills/apify-sec-edgar-risk-diff 2>/dev/null
```

Look at `.pricingInfos[-1].pricingPerEvent.actorChargeEvents`, `.pricingInfos[-1].minimalMaxTotalChargeUsd` (currently $0.10), and `.defaultRunOptions.maxTotalChargeUsd` (currently $1). Events are charged only after the corresponding unit of work succeeds, with deterministic idempotency keys; Apify deduplicates repeated charges within its idempotency window.

| Event | Price | Trigger |
|---|---|---|
| `filing-fetched` | $0.0005 | Primary document fetched and parsed |
| `extractive-brief` | $0.005 | No LLM key or LLM failure; deterministic brief produced |
| `ai-brief` | $0.05 | Validated LLM briefing produced (`analysisMode: "ai"`, primary event) |
| `risk-factor-diff` | $0.002 | Prior same-form filing existed and diff was produced |
| `apify-actor-start` | $0.00005 | Synthetic start event, one per GB of allocated memory (min 1) |

Worked totals per filing:
- Extractive + diff: $0.0005 + $0.005 + $0.002 = **$0.0075**
- AI + diff: $0.0005 + $0.05 + $0.002 = **$0.0525**
- No prior same-form filing: subtract $0.002 (no `risk-factor-diff` charge).
- `includeRiskDiff: false`: no prior fetch and no diff charge.

Upper-bound estimate: `len(tickers + ciks) × maxFilings × (0.0005 + (0.05 if llmApiKey else 0.005) + (0.002 if includeRiskDiff else 0)) + 0.00005`. Actual spend is usually lower because unknown tickers, missing prior filings and fetch errors are not charged. LLM provider API charges and Apify compute/memory/storage are separate from PPE.

### Spend cap settings

- Set `ACTOR_MAX_TOTAL_CHARGE_USD` in the run environment, or the platform `maxTotalChargeUsd` run option (default $1, minimum $0.10).
- The Actor enforces the cap **pre-flight** before every `Actor.charge` call and stops when `ChargeResult.eventChargeLimitReached` is reported. Charges are logged in the run summary as `chargedTotalUsd` and in `statusMessage` (`Processed N filings; charged $X.XXXX`).
- A cap below $0.0005 stops before any billable work.
- Suggested confirmation thresholds: warn above $5, require explicit user confirmation above $20.
- The cheapest first run is `{"tickers": ["AAPL"], "filingTypes": ["10-K"], "maxFilings": 1, "analysisDepth": "brief", "includeRiskDiff": true}` with `llmApiKey` empty (~$0.0075 plus compute).

## SEC API and parsing notes

- Data comes only from official public endpoints: `https://www.sec.gov/files/company_tickers.json`, `https://data.sec.gov/submissions/CIK##########.json`, and primary documents under `https://www.sec.gov/Archives/`.
- The default descriptive `SEC_USER_AGENT` is `Apify SEC EDGAR AI Briefing/0.0 (contact: support@apify.com)`. SEC fair-access policy requires a descriptive User-Agent with contact info; override via the `SEC_USER_AGENT` environment variable if blocked, using a real contact address.
- Client rate is capped at 8 requests/second (SEC guidance asks for ≤10) with 3 retries and exponential backoff honoring `Retry-After` on HTTP 429 and 5xx, capped at 10 s per delay.
- Only `filings.recent` in the submissions JSON is scanned; older `submissions-*.json` files are not indexed. `find_prior_filing` searches for the most recent earlier filing of the same form family within that array.
- Current document text is capped at 120,000 chars; prior-document text for diffing is capped at 60,000 chars. LLM prompt input is capped at 14,000 chars (`brief`) or 24,000 chars (`full`), and prior text at 10,000 chars. Long exhibits and XBRL-only attachments may be truncated.
- In extractive mode, the diff is a deterministic keyword/theme frequency comparison of risk-related sentences; in AI mode it is an LLM comparison. Neither is a legal opinion or audited financial analysis.
- Filings may be amended after ingestion; always cite `accessionNumber` and `filingUrl` in the answer.

## Common errors and recovery

| Error / symptom | Cause | Fix |
|---|---|---|
| `Unknown ticker or identifier 'X'; skipping` and `unknownIdentifiers > 0` | Ticker not in SEC `company_tickers.json` | Verify spelling (including dots such as `BRK.B`) or supply the 10-digit CIK in `ciks`. |
| `No matching filings for CIK ...` and 0 items | No `filings.recent` entry matches `filingTypes` | Widen `filingTypes`, try a different company, or report that no matching recent filings exist. Never invent a summary. |
| `riskFactorDiff.available: false` in a record | No prior same-form filing in `filings.recent`, or `Prior filing text unavailable`, or `includeRiskDiff: false` | Honest no-data outcome, no diff charge. Retry on prior-fetch error; otherwise report no prior filing available. |
| `SEC EDGAR returned HTTP 429/5xx after 4 attempts` or `Network failure calling SEC EDGAR` | SEC rate limiting, outage, or run-network egress problem | Retry after backoff; reduce `tickers` and `maxFilings`; check `SEC_USER_AGENT` compliance. |
| `LLM briefing failed (<Type> for provider ...); using extractive fallback` | Invalid key, model, endpoint, quota, or non-JSON response | Verify `llmProvider`, `llmModel`, `llmApiKey`, and `LLM_BASE_URL` for `openai-compatible`. Report `analysisMode: "extractive"` honestly. |
| `Pre-flight charge limit reached` / `Charge limit reached` | Budget cap hit; run stopped before next billable step | Report partial results; raise cap with user consent or reduce `tickers`, `maxFilings`, `includeRiskDiff`. |
| `No tickers or ciks supplied; nothing to do` | Empty `tickers` and `ciks` | Provide at least one identifier; MCP/empty-input defaults to `AAPL`. |
| `Webhook skipped (requires HTTPS and httpx)` | Non-HTTPS `webhookUrl` | Use HTTPS or omit `webhookUrl`; does not fail the run. |
| `statusMessage` includes `(aborted)` | Aborting signal or timeout (default 600 s) | Report processed count and charges; rerun with a smaller scope. |

## Run inspection helpers

```bash
apify runs info RUN_ID --json --user-agent apify-awesome-skills/apify-sec-edgar-risk-diff 2>/dev/null
apify datasets get-items DATASET_ID --format json --user-agent apify-awesome-skills/apify-sec-edgar-risk-diff 2>/dev/null
```

Check `.status`, `.statusMessage`, `.stats` and the run log for `processed`, `unknownIdentifiers`, `errors`, `aborted`, and `charges` (`chargedCounts` per event) before reporting results.
