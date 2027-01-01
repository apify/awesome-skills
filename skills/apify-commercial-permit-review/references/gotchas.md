# Running one approved search

Use the user's established Apify connection. The [run endpoint](https://docs.apify.com/api/v2/act-runs-post) accepts a JSON input and a run price cap. Use an authenticated client with credentials stored in its secret manager. Never ask the user to paste a token into chat or put it in a link.

## Start and read

Only after explicit approval and the price check, submit the agreed JSON once to the following path at `https://api.apify.com`. This example is for the US$0.01 report event at the checked rate.

```text
POST /v2/acts/apifmcpfactory~company-profile-evidence-review/runs?maxTotalChargeUsd=0.01&restartOnError=false
```

Record `data.id` privately. Read `GET /v2/actor-runs/{runId}` at reasonable intervals until the run finishes. Stop polling if the session times out. Resume with that same ID. Only use a `SUCCEEDED` result for the review. Check the actual run receipt before reporting a cost. A spending cap cannot guarantee full coverage.

Take `storeId` from `data.defaultKeyValueStoreId` and `datasetId` from `data.defaultDatasetId` on that run. Use the same authenticated client for reads.

- `GET /v2/key-value-stores/{storeId}/records/OUTPUT` returns the summary. Check the coverage fields even for an empty dataset.
- `GET /v2/datasets/{datasetId}/items?format=json&limit=25` returns the rows. If their count disagrees with `rowCount`, report the discrepancy and withhold a completeness claim.
- `GET /v2/key-value-stores/{storeId}/records/HISTORY.json` retrieves history. Store it privately with the search settings if requested. The input accepts up to 50,000 recent references.
- For optional local matching, use the run's `CRM-MATCH.html` only in the user's trusted environment. Keep the crosswalk and any CRM identifiers private. Skip this step if an approved mapping is unavailable.

## When the result needs investigation

- **No rows** — Check both the requested cities and the returned period. If a source failed or is absent, mark that city's coverage unknown. With healthy sources, check `eligible`, the product filter and prior history. Say whether the report found no matches or no new changes where the evidence supports that distinction. Ask before widening or repeating.
- **Partial or capped** — Flag a nonzero `remaining` even when `partial` is false. A later report may include older unseen records. Check `historyAtRisk` and `historyDropped` before asserting that a record is new. Never purchase the next page automatically.
- **Blocked** — For `FREE_PLAN_LIMIT` inspect the reset information in the run message or account. Wait for the user to decide. For HTTP 401 or 403 have the user check the existing connection and access. Never switch accounts to bypass restrictions.
- **Failed or timed out** — Check the original run ID, status message and charge record. If the launch response was lost, inspect the user's run history before deciding whether a run exists. Never repeat a launch after a network error. For a rate-limited read respect `Retry-After` and limit retries.
- **Conflicting records** — If the city record differs or cannot be verified, preserve the original evidence and flag the discrepancy for a person. Keep any existing hold in force. Do not send messages or change CRM records.
