---
name: apify-dataset-post-processing
description: "Post-process Apify datasets and scraped files end-to-end: sync datasets to Google Sheets with 1-click Apps Script webhook or scoped Service Account JWT upsert (no expiring OAuth), merge and deduplicate multi-dataset exports into clean CSV/XLSX, batch-download and WebP-optimize scraped images/PDFs to S3/R2/ZIP, and transcribe audio/podcast datasets with Whisper. Use when the user asks to 'sync an Apify dataset to Google Sheets', 'merge and deduplicate Apify datasets to Excel', 'download all scraped images to WebP or R2/S3/ZIP', or 'transcribe scraped audio/podcast URLs'. Disclosure: Routed structmint/* Actors are built and monetized by the skill author (StructMint); plain Apify CLI export paths are also documented where no Actor is needed."
author: StructMint
author_url: https://github.com/stqnbapxao-source
metadata:
  category: data-extraction
  keywords: "dataset, post-processing, google-sheets, deduplicate, excel, bulk-download, webp, r2, s3, whisper, transcription, limited-permissions"
---

# Apify Dataset Post-Processing & File Pipeline

Turn raw Apify scraper outputs (datasets, document/product image URLs, and audio/podcast enclosures) into clean spreadsheets, deduplicated Excel files, optimized media archives, or Whisper transcripts using `LIMITED_PERMISSIONS` post-processing Actors.

> **Disclosure:** Routed `structmint/*` Actors in this skill are built and monetized by the skill author ([StructMint](https://apify.com/structmint)). Where a plain Apify CLI export (`apify datasets get-items`) is sufficient without paying for a post-processing Actor, the routing table below directs you to the free CLI path first.

## Example prompts

Prompts this skill handles:

- "Sync dataset `abc123XYZ` into my Google Sheet using an Apps Script webhook (or scoped Service Account) with upsert on `url`, flattening nested JSON objects."
- "Merge these two Apify datasets (`ds_jan`, `ds_feb`), deduplicate by `url` or `sku`, and give me a clean Excel `.xlsx` file."
- "Download all product images from dataset `ds_products`, convert them to WebP, and package them into an `ARCHIVE.zip` (or upload to my Cloudflare R2 bucket)."
- "Transcribe the audio URLs or podcast RSS feed in dataset `ds_episodes` into SRT, WebVTT, and Markdown."

Out of scope (the boundary):

- "Scrape Google Maps leads or Instagram profiles from scratch." — Use upstream scraping skills (such as `apify-ultimate-scraper` or platform-specific scrapers) first, then pass the resulting `datasetId` to this skill.
- "Extract tables or run OCR on PDFs." — Handled separately from this dataset/file post-processing skill.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)
- Never embed an Apify token in query strings (`?token=...`); use `apify` CLI auth or `Authorization: Bearer` headers only.

## Routing — start with the simplest path

Before calling a paid post-processing Actor, verify whether a plain Apify CLI command or an Apify-maintained usage-only Actor (no per-event markup — platform usage only) solves the request first:

| User need | Route | Tier | Why / When to choose |
|-----------|-------|------|----------------------|
| Dump one small flat dataset to local JSON/CSV | `apify datasets get-items` (CLI) | free | No dedupe, flattening, XLSX, or external destination needed. |
| Write a dataset to Google Sheets with basic deduplication | `lukaskrivka/google-sheets` | Apify-maintained (usage only) | No extra Actor fee (platform usage only); good fit when standard Google login/OAuth is fine and basic sheet deduplication is enough. |
| Export/upsert dataset to Google Sheets (unattended cron, no Google login) or import public Sheet | `structmint/google-sheets-dataset-sync` | community | Choose over `lukaskrivka/google-sheets` when you need no expiring Google OAuth (**1-click Apps Script Webhook** `export_apps_script` with no private key shared, or scoped `export_service_account` / `import_service_account` RS256 JWT), primary-key `upsert` updates, nested JSON flattening, or `429` backoff. |
| Merge and deduplicate Apify datasets only | `lukaskrivka/dedup-datasets-limited-permissions` | Apify-maintained (usage only) | No extra Actor fee (platform usage only); good default when you only need to combine and deduplicate existing Apify datasets. |
| Merge 2+ datasets / CSV / JSONL, deduplicate (custom keys or fuzzy) & export `.csv` + native `.xlsx` | `structmint/dataset-lead-dedupe-normalizer` | community | Choose over `lukaskrivka/dedup-datasets-limited-permissions` when merging CSV/JSONL URLs or inline text alongside datasets, exporting leading-zero-safe native `.xlsx` (`numFmtId="49"`, e.g. `"001"`), using fuzzy contact matching (`mode: "lead"`), or custom survivorship rules. |
| Download scraped images to a ZIP file or S3 | `lukaskrivka/images-download-upload` | Apify-maintained (usage only) | No extra Actor fee (platform usage only); good default for straightforward image downloads to ZIP or S3. |
| Download scraped files/images/PDFs (or discover images from HTML pages) to WebP/AVIF, `ARCHIVE.zip`, S3, R2, or GCS | `structmint/bulk-file-media-downloader` | community | Choose over `lukaskrivka/images-download-upload` when you need `$0` HTML webpage asset discovery (`extractFromWebpages`), non-image files (PDF/audio/video), WebP/AVIF resizing + EXIF stripping, SHA-256 skip, or direct Cloudflare R2/GCS uploads (~`$1.81/1k` typical small files). |
| Transcribe MP3/MP4/WAV/OGG, Podcast RSS, Google Drive, Dropbox, Apple Podcasts, or audio datasets | `structmint/audio-podcast-transcriber` | community | Local Whisper INT8 (`$0.0055/min`) or BYOK Groq/OpenAI/Deepgram (`$0.0025/min`), free `.srt`/`.vtt`/`.md`, 5-min WAV chunking for 1h+ episodes. |

> **Google Sheets credential warning:** Prefer `operationMode: "export_apps_script"` (webhook bound to that single spreadsheet) whenever possible because it avoids sharing any Google private key. Using `export_service_account` or `import_service_account` hands a full Google Service Account private key (`serviceAccountJson`) to a third-party Actor — if you choose that route, create a dedicated Service Account that has access **only** to the one target spreadsheet.

See [references/actor-index.md](references/actor-index.md) for exact key input parameters, real output field names, and pricing breakdowns.

## Workflow

1. **Clarify source & destination:** Confirm whether the input is an existing Apify `datasetId`, raw public URLs, or a public spreadsheet, and confirm the target format (Google Sheet, `.xlsx`/`.csv`, `ARCHIVE.zip`/S3/R2, or Whisper transcript).
2. **Fetch live input schema before calling:** Never guess optional field names — inspect the Actor's live schema first:

```bash
apify actors info "structmint/google-sheets-dataset-sync" --input \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

3. **Estimate cost and confirm if non-trivial:** Check item/minute volume before launching large runs (`>$5` warn; `>$20` require explicit confirmation). Always verify pricing via:

```bash
apify actors info "structmint/bulk-file-media-downloader" \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

4. **Run the Actor via Apify CLI (or MCP):** Pass verified input fields and capture the returned `defaultDatasetId` / `defaultKeyValueStoreId`:

```bash
# Example 1: Preview Google Sheets export via Apps Script route (dryRun=true first, zero writes, no key shared)
# After reviewing the preview, set "appsScriptUrl" to your deployed Web App URL and "dryRun": false to write rows.
apify actors call "structmint/google-sheets-dataset-sync" \
  --input '{"operationMode":"export_apps_script","sheetName":"Sheet1","writeMode":"upsert","primaryKeyColumn":"url","dryRun":true,"sourceDatasetId":"DATASET_ID","maxRows":100}' \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

```bash
# Example 2: Merge & deduplicate two Apify datasets into OUTPUT.csv and OUTPUT.xlsx
# Valid mode values: "auto" | "generic" | "lead".
# Use "generic" for company, catalog, or web rows so names like "ACME Limited" are not parsed as people.
apify actors call "structmint/dataset-lead-dedupe-normalizer" \
  --input '{"sourceDatasetIds":["DATASET_A","DATASET_B"],"dedupeKeys":["url"],"mode":"generic","exportFormat":"both"}' \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

```bash
# Example 3: Discover & download images from webpages into ARCHIVE.zip
apify actors call "structmint/bulk-file-media-downloader" \
  --input '{"urlsText":"https://example.com/gallery","extractFromWebpages":true,"maxAssetsPerPage":20,"maxFiles":50}' \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

5. **Fetch structured results & KVS deliverables:** Read dataset items via CLI and report exact counts, file links (`OUTPUT.csv`, `OUTPUT.xlsx`, `ARCHIVE.zip`, or signed `outputUrl`), and actual run cost:

```bash
apify datasets get-items "RESULT_DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

## Calling Actors — alternative interfaces

- **Apify MCP connector:** Hosted Streamable HTTP endpoint at <https://mcp.apify.com> (`?tools=structmint/google-sheets-dataset-sync,structmint/bulk-file-media-downloader,structmint/dataset-lead-dedupe-normalizer,structmint/audio-podcast-transcriber`). See <https://docs.apify.com/platform/integrations/mcp>.
- **Native Apify `Add integration`:** All dataset-capable Actors above declare `LIMITED_PERMISSIONS` + `READ`-only Dataset Resource Pickers (`sourceDatasetId` / `sourceDatasetIds`) and honor webhook `payload.resource.defaultDatasetId` with zero extra token pasting.

## Troubleshooting

- **Google Sheets `403 PERMISSION_DENIED`:** Prefer switching to `operationMode: "export_apps_script"` with a spreadsheet-bound webhook URL (no Service Account key shared). If using `export_service_account` / `import_service_account`, share only the target Google Sheet with a dedicated Service Account's `client_email` (`...@...iam.gserviceaccount.com`) as **Editor**.
- **Company names parsed as person names (`firstName`/`lastName`) in `dataset-lead-dedupe-normalizer`:** In `"auto"` mode, contact-like records (e.g., `"ACME Limited"`) can trigger fuzzy contact parsing. Set `"mode": "generic"` explicitly for company, product catalog, or general web datasets.
- **Private dataset access fails under `LIMITED_PERMISSIONS`:** Pass the dataset via `sourceDatasetId` / `sourceDatasetIds` (so Apify scopes `READ` permission cleanly) instead of scraping raw private API URLs.
- For full cost guardrails, billing traps, and recovery steps, see [references/gotchas.md](references/gotchas.md).
