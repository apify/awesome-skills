# Gotchas — Apify Dataset Post-Processing

Cost guardrails, error recovery, and common pitfalls when chaining post-processing Actors onto upstream Apify datasets.

## Cost guardrails

All routed Actors use `PAY_PER_EVENT` pricing with zero monthly subscription fees. Always check current pricing before launching large batches:

```bash
apify actors info "structmint/bulk-file-media-downloader" \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

### Confirmation thresholds

- Always start with a small sample (`maxRows: 50`, `maxFiles: 20`, or `dryRun: true`) before running against 10,000+ rows.
- Estimated run cost **>$5** → warn the user with a rough estimate ("around `$X`") and item count before calling.
- Estimated run cost **>$20** → require explicit user confirmation before launching.
- For large media or audio batches, verify `maxFiles` / `maxDatasetItems` / `maxEpisodesPerFeed` are explicitly bounded so runaway upstream scrapes cannot blow the budget.

## Common errors & fixes

| Error / Symptom | Root Cause | Fix |
|-----------------|------------|-----|
| `403 PERMISSION_DENIED` on Google Sheets export | Service Account `client_email` was not granted Editor access to the target spreadsheet | Prefer `operationMode: "export_apps_script"` (no key shared). If using `export_service_account`, share only that single sheet with a dedicated Service Account's `client_email` as Editor. |
| `429 RESOURCE_EXHAUSTED` from Google Sheets API | High-frequency concurrent writes hitting Google Sheets' per-minute quota | Keep batch writes inside a single `structmint/google-sheets-dataset-sync` run (uses built-in exponential backoff) instead of firing 1 webhook per row. |
| `"mode": "exact"` rejected by `dataset-lead-dedupe-normalizer` | Valid enum values are `"auto"`, `"generic"`, and `"lead"` | Pass `"mode": "generic"` for custom-key exact matching on catalog/company/web datasets. |
| Company names split into `firstName` / `lastName` (e.g., `"ACME Limited"`) | `"auto"` mode classifies contact-shaped records as people | Explicitly set `"mode": "generic"` when deduplicating companies, catalogs, or non-person rows. |
| Excel drops leading zeros (`"001"` → `1`) when opening raw CSV | Spreadsheet auto-typing parses bare numeric strings | Use `exportFormat: "xlsx"` or `"both"` in `structmint/dataset-lead-dedupe-normalizer` to get a native `.xlsx` workbook preserving string types. |
| Private URL / localhost SSRF rejection | Target URL resolves to a private, loopback, or cloud metadata IP | Use public HTTP/HTTPS URLs or pass private upstream Apify datasets via `sourceDatasetId` / `sourceDatasetIds`. |

## Security reminders

- **Google Sheets credentials:** Prefer the spreadsheet-bound **Apps Script Webhook** (`export_apps_script`) first so no Google private key leaves your account. Using `export_service_account` or `import_service_account` sends a Google Service Account private key (`serviceAccountJson`) to a third-party Actor — always restrict that Service Account strictly to the one target spreadsheet (never grant Drive-wide or multi-sheet access).
- Never put `APIFY_TOKEN`, `serviceAccountJson`, `byokApiKey`, or S3/R2 secret keys inside URL query strings or committed files.
