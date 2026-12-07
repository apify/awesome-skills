# Gotchas — Apify Dataset Post-Processing

Cost guardrails, error recovery, and common pitfalls when chaining post-processing Actors onto upstream Apify datasets.

## Cost guardrails

All routed Actors use `PAY_PER_EVENT` pricing with zero monthly subscription fees. Always check current pricing before launching large batches:

```bash
apify actors info "structmint/pdf-image-ocr-text-extractor" \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

### Confirmation thresholds

- Always start with a small sample (`maxRows: 50`, `maxFiles: 20`, or `dryRun: true`) before running against 10,000+ rows or 500+ PDFs.
- Estimated run cost **>$5** → warn the user with a rough estimate ("around `$X`") and item count before calling.
- Estimated run cost **>$20** → require explicit user confirmation before launching.
- For large media or audio batches, verify `maxFiles` / `maxDatasetItems` / `maxEpisodesPerFeed` are explicitly bounded so runaway upstream scrapes cannot blow the budget.

## Common errors & fixes

| Error / Symptom | Root Cause | Fix |
|-----------------|------------|-----|
| `403 PERMISSION_DENIED` on Google Sheets export | Service Account `client_email` was not granted Editor access to the target spreadsheet | Share the Google Sheet with `client_email` as Editor, or use `appsScriptUrl` webhook mode instead. |
| `429 RESOURCE_EXHAUSTED` from Google Sheets API | High-frequency concurrent writes hitting Google Sheets' per-minute quota | Keep batch writes inside a single `structmint/google-sheets-dataset-sync` run (uses built-in exponential backoff) instead of firing 1 webhook per row. |
| `0` tables extracted from a PDF in `pdf-structured-tables-watch` | PDF pages are scanned raster images with no embedded text layer (`hasScannedOnlyPages: true`) | Route the PDF to `structmint/pdf-image-ocr-text-extractor` with `ocrMode: "auto"` (auto-routes digital pages at `$0.0005` and scanned pages via RapidOCR at `$0.0025`). |
| Phantom diff rows on borderless / single-rule fee schedules | Wrapped 2-line descriptions extract as a separate empty-key row | Set `rowKeyColumns` (e.g. `["Code"]`) plus `mergeWrappedContinuationRows: true` and `ignoreNumericFootnoteMarkersInDiff: true` in `structmint/pdf-structured-tables-watch`. |
| Excel drops leading zeros (`"001"` → `1`) when opening raw CSV | Spreadsheet auto-typing parses bare numeric strings | Use `exportFormat: "xlsx"` or `"both"` in `structmint/dataset-lead-dedupe-normalizer` to get a native `.xlsx` workbook preserving string types. |
| Private URL / localhost SSRF rejection | Target URL resolves to a private, loopback, or cloud metadata IP | Use public HTTP/HTTPS URLs, pass private upstream Apify datasets via `sourceDatasetId` / `sourceDatasetIds`, or pass small private images/PDFs inline via `base64Files` in the OCR Actor. |

## Security reminders

- Never put `APIFY_TOKEN`, `serviceAccountJson`, `byokApiKey`, or S3/R2 secret keys inside URL query strings or committed files.
- Keep `storeCellValuesForDiff: false` (default hash-only mode) on confidential PDFs in `structmint/pdf-structured-tables-watch`; only enable `true` on public non-PII schedules where literal `previousValue -> currentValue` diff strings are needed.
