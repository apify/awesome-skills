---
name: apify-dataset-post-processing
description: "Post-process Apify datasets and scraped files end-to-end: sync datasets to Google Sheets with Service Account JWT or Apps Script upsert (no expiring OAuth), merge and deduplicate multi-dataset exports into clean CSV/XLSX, batch-download and WebP-optimize scraped images/PDFs to S3/R2/ZIP, extract structured PDF tables or OCR scanned PDFs/receipts, and transcribe audio/podcast datasets with Whisper. Use when the user asks to 'sync an Apify dataset to Google Sheets', 'merge and deduplicate Apify datasets to Excel', 'download all scraped images to WebP or R2/S3/ZIP', 'extract tables or OCR from scraped PDFs', or 'transcribe scraped audio/podcast URLs'. Disclosure: Routed structmint/* Actors are built and monetized by the skill author (StructMint); plain Apify CLI export paths are also documented where no Actor is needed."
author: StructMint
author_url: https://github.com/stqnbapxao-source
metadata:
  category: data-extraction
  keywords: "dataset, post-processing, google-sheets, deduplicate, excel, bulk-download, webp, r2, s3, pdf-tables, ocr, whisper, transcription, limited-permissions"
---

# Apify Dataset Post-Processing & File Pipeline

Turn raw Apify scraper outputs (datasets, PDF/document links, product image URLs, and audio/podcast enclosures) into clean spreadsheets, deduplicated Excel files, optimized media archives, structured tables/OCR Markdown, or Whisper transcripts using `LIMITED_PERMISSIONS` post-processing Actors.

> **Disclosure:** Routed `structmint/*` Actors in this skill are built and monetized by the skill author ([StructMint](https://apify.com/structmint)). Where a plain Apify CLI export (`apify datasets get-items`) is sufficient without paying for a post-processing Actor, the routing table below directs you to the free CLI path first.

## Example prompts

Prompts this skill handles:

- "Sync dataset `abc123XYZ` into my Google Sheet `1BxiMVs0...` using upsert on `url`, flattening nested JSON objects."
- "Merge these two Apify datasets (`ds_jan`, `ds_feb`), deduplicate by `domain` and `email`, and give me a clean Excel `.xlsx` file."
- "Download all product images from dataset `ds_products`, convert them to WebP, and package them into an `ARCHIVE.zip` (or upload to my Cloudflare R2 bucket)."
- "Run OCR on the scanned PDFs in `https://example.com/scanned-invoice.pdf` and return clean Markdown plus page-cited RAG chunks."

Out of scope (the boundary):

- "Scrape Google Maps leads or Instagram profiles from scratch." — Use upstream scraping skills (such as `apify-ultimate-scraper` or platform-specific scrapers) first, then pass the resulting `datasetId` to this skill.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)
- Never embed an Apify token in query strings (`?token=...`); use `apify` CLI auth or `Authorization: Bearer` headers only.

## Routing — start with the simplest path

Before calling a paid post-processing Actor, verify whether a plain Apify CLI command solves the request at `$0`:

| User need | Route | Tier | Why / When to choose |
|-----------|-------|------|----------------------|
| Dump one small flat dataset to local JSON/CSV | `apify datasets get-items` (CLI) | free | No dedupe, flattening, XLSX, or external destination needed. |
| Export/upsert dataset to Google Sheets (unattended cron) or import public Sheet | `structmint/google-sheets-dataset-sync` | community | Pure RS256 Service Account JWT or 1-click Apps Script Webhook (no expiring browser OAuth), nested JSON flattening, `upsert` by primary key, `429` backoff. |
| Merge 2+ datasets / CSV / JSONL, deduplicate (exact or fuzzy) & export `.csv` + native `.xlsx` | `structmint/dataset-lead-dedupe-normalizer` | community | Native `sourceDatasetIds` Resource Picker (`READ` / `LIMITED_PERMISSIONS`), preserves leading zeros in Excel (`"001"`), writes `OUTPUT.csv` and `OUTPUT.xlsx`. |
| Download scraped files/images/PDFs (or discover images from HTML pages) to WebP/AVIF, `ARCHIVE.zip`, S3, or R2 | `structmint/bulk-file-media-downloader` | community | Cumulative byte billing (~`$1.81/1k` typical small files), `$0` HTML webpage asset discovery, SHA-256 skip, direct R2/S3/GCS upload. |
| Extract structured CSV/JSON/Markdown tables from digital text PDFs + edition-to-edition diffs | `structmint/pdf-structured-tables-watch` | community | `$0.006` flat per PDF (any page count), composite `rowKeyColumns`, multi-page continuation pooling, rotated table recovery, scanned-page diff gating. |
| OCR scanned PDFs, receipts, screenshots, or mixed digital+scanned PDFs | `structmint/pdf-image-ocr-text-extractor` | community | Hybrid fast-path (`$0.0005`/digital page) + local pre-baked RapidOCR ONNX (`$0.0025`/OCR page), auto-rotation, `OUTPUT.md`, `OUTPUT.txt`, optional RAG chunks. |
| Transcribe MP3/MP4/WAV/OGG, Podcast RSS, Google Drive, Dropbox, Apple Podcasts, or audio datasets | `structmint/audio-podcast-transcriber` | community | Local Whisper INT8 (`$0.0055/min`) or BYOK Groq/OpenAI/Deepgram (`$0.0025/min`), free `.srt`/`.vtt`/`.md`, 5-min WAV chunking for 1h+ episodes. |

See [references/actor-index.md](references/actor-index.md) for exact key input parameters, real output field names, and pricing breakdowns.

## Workflow

1. **Clarify source & destination:** Confirm whether the input is an existing Apify `datasetId`, raw public URLs, or a public spreadsheet, and confirm the target format (Google Sheet, `.xlsx`/`.csv`, `ARCHIVE.zip`/S3/R2, Markdown tables, OCR text, or Whisper transcript).
2. **Fetch live input schema before calling:** Never guess optional field names — inspect the Actor's live schema first:

```bash
apify actors info "structmint/google-sheets-dataset-sync" --input \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

3. **Estimate cost and confirm if non-trivial:** Check item/page/minute volume before launching large runs (`>$5` warn; `>$20` require explicit confirmation). Always verify pricing via:

```bash
apify actors info "structmint/bulk-file-media-downloader" \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

4. **Run the Actor via Apify CLI (or MCP):** Pass verified input fields and capture the returned `defaultDatasetId` / `defaultKeyValueStoreId`:

```bash
# Example 1: Preview Google Sheets export (dryRun=true first, zero writes)
apify actors call "structmint/google-sheets-dataset-sync" \
  --input '{"operationMode":"export_dataset","spreadsheetUrlOrId":"1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms","sheetName":"Sheet1","writeMode":"upsert","dryRun":true,"sourceDatasetId":"DATASET_ID","maxRows":100}' \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

```bash
# Example 2: Merge & deduplicate two Apify datasets into OUTPUT.csv and OUTPUT.xlsx
apify actors call "structmint/dataset-lead-dedupe-normalizer" \
  --input '{"sourceDatasetIds":["DATASET_A","DATASET_B"],"dedupeKeys":["url"],"mode":"exact","exportFormat":"both"}' \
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

```bash
# Example 4: Hybrid OCR on a scanned PDF (auto routes text pages vs RapidOCR pages)
apify actors call "structmint/pdf-image-ocr-text-extractor" \
  --input '{"urlsText":"https://example.com/scanned-invoice.pdf","ocrMode":"auto","autoRotate":true,"includeMarkdown":true}' \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

5. **Fetch structured results & KVS deliverables:** Read dataset items via CLI and report exact counts, file links (`OUTPUT.csv`, `OUTPUT.xlsx`, `ARCHIVE.zip`, `OUTPUT.md`, or signed `outputUrl`), and actual run cost:

```bash
apify datasets get-items "RESULT_DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-dataset-post-processing \
  --json 2>/dev/null
```

## Calling Actors — alternative interfaces

- **Apify MCP connector:** Hosted Streamable HTTP endpoint at <https://mcp.apify.com> (`?tools=structmint/google-sheets-dataset-sync,structmint/bulk-file-media-downloader,...`). See <https://docs.apify.com/platform/integrations/mcp>.
- **Native Apify `Add integration`:** All dataset-capable Actors above declare `LIMITED_PERMISSIONS` + `READ`-only Dataset Resource Pickers (`sourceDatasetId` / `sourceDatasetIds`) and honor webhook `payload.resource.defaultDatasetId` with zero extra token pasting.

## Troubleshooting

- **Google Sheets `403 PERMISSION_DENIED`:** Share the target Google Sheet with the Service Account's `client_email` (`...@...iam.gserviceaccount.com`) as **Editor**, or switch to the 1-click `appsScriptUrl` webhook mode.
- **Scanned PDF returns 0 tables in `pdf-structured-tables-watch`:** Check `hasScannedOnlyPages` and `scannedPagesDetected[]` in the output item; switch to `structmint/pdf-image-ocr-text-extractor` (`ocrMode: "auto"`).
- **Private dataset access fails under `LIMITED_PERMISSIONS`:** Pass the dataset via `sourceDatasetId` / `sourceDatasetIds` (so Apify scopes `READ` permission cleanly) instead of scraping raw private API URLs.
- For full cost guardrails, billing traps, and recovery steps, see [references/gotchas.md](references/gotchas.md).
