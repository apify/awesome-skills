# Actor Index — Apify Dataset Post-Processing

Reference table of live public `LIMITED_PERMISSIONS` Actors routed by this skill, their verified key input fields, actual output fields, and Pay-Per-Event (PPE) rates.

> **Disclosure:** All `structmint/*` Actors listed below are built and monetized by the skill author ([StructMint](https://apify.com/structmint)).

## 1. `structmint/google-sheets-dataset-sync`

- **Best for:** Unattended scheduled dataset exports to Google Sheets (Service Account RS256 JWT or Apps Script Webhook), primary-key `upsert`, nested JSON flattening, and importing public Google Sheets back into Apify datasets.
- **Key input fields:** `operationMode` (`"export_dataset"` | `"import_public_sheet"`), `spreadsheetUrlOrId`, `sheetName`, `writeMode` (`"append"` | `"replace"` | `"upsert"`), `dryRun`, `sourceDatasetId`, `records`, `maxRows`, `serviceAccountJson`, `appsScriptUrl`.
- **Key output fields:** Dataset summary item (`status`, `operationMode`, `spreadsheetId`, `sheetName`, `rowsWritten`, `rowsUpdated`, `rowsSkipped`, `columns`, `error`) + `OUTPUT.csv` in Key-Value Store on public imports.
- **Pricing (PPE):** `$0.00005` start + `$0.005`/sync + `$0.10` per `1,000` synced rows (`$0` on failed or dry-run writes; Bronze–Diamond discounts apply).

## 2. `structmint/dataset-lead-dedupe-normalizer`

- **Best for:** Merging multiple Apify datasets, CSV, JSON, or JSONL files; deduplicating on exact or fuzzy keys; preserving leading zeros in Excel; exporting clean `OUTPUT.csv` and native `OUTPUT.xlsx`.
- **Key input fields:** `sourceDatasetIds`, `sourceUrls`, `records`, `csvText`, `jsonlText`, `dedupeKeys`, `mode` (`"exact"` | `"fuzzy"`), `survivorship`, `normalizeUrls`, `caseSensitive`, `similarityThreshold`, `exportFormat` (`"csv"` | `"xlsx"` | `"both"`).
- **Key output fields:** Cleaned dataset rows + KVS files `OUTPUT.csv`, `OUTPUT.xlsx`, and `OUTPUT` summary JSON (`inputRowCount`, `outputRowCount`, `duplicatesRemoved`).
- **Pricing (PPE):** `$0.00005` start + `$0.30` per `1,000` clean output rows (`$0.20`/1k on Gold+).

## 3. `structmint/bulk-file-media-downloader`

- **Best for:** Batch downloading scraped images, PDFs, audio, or videos from URL lists, HTML gallery pages (`extractFromWebpages: true`), or upstream Apify datasets; optional WebP/AVIF resizing; SHA-256 skip; streaming `ARCHIVE.zip` or direct upload to AWS S3 / Cloudflare R2 / GCS.
- **Key input fields:** `urlsText`, `extractFromWebpages`, `webpageAssetTypes`, `maxAssetsPerPage`, `sourceDatasetId`, `urlFieldPaths`, `maxFiles`, `concurrency`, `timeoutSecs`.
- **Key output fields:** Per-file records (`sourceUrl`, `status`, `mimeType`, `bytesDownloaded`, `sha256`, `outputUrl`, `s3Uri`, `error`) + optional KVS `ARCHIVE.zip`.
- **Pricing (PPE):** `$0.00005` start + cumulative run bytes + per-file event (~`$1.81` per `1,000` typical small files to ZIP; `$0` HTML discovery fee; `$0` on failed or SHA-256 unchanged files).

## 4. `structmint/pdf-structured-tables-watch`

- **Best for:** Extracting structured CSV/JSON/Markdown tables and page-cited RAG chunks from digital text-layer PDFs at flat per-PDF pricing, plus recurring edition-to-edition `reportDiff` monitoring.
- **Key input fields:** `pdfUrls`, `tableStrategy` (`"auto"` | `"lines"` | `"text"`), `includeMarkdown`, `includeRagChunks`, `maxPagesPerPdf`, `watchMode`, `onlyChanged`, `watchStateKey`, `matchBaselineByWatchKey`, `storeCellValuesForDiff`, `rowKeyColumns`, `minCharsPerPageForDiff`, `ignoreNumericFootnoteMarkersInDiff`, `mergeWrappedContinuationRows`.
- **Key output fields:** `documentId`, `watchStatus`, `pageCount`, `hasScannedOnlyPages`, `scannedPagesDetected[]`, `tables[]` (`headers`, `rows`, `records`, `csv`, `markdownTable`, `sectionTitle`, `pageNumber`), `ragChunks[]`, `markdown`, `reportDiff` (`tablesAdded`, `tablesRemoved`, `rowsAddedCount`, `rowsRemovedCount`, `cellChanges[]`, `diffGated`).
- **Pricing (PPE):** `$0.00005` start + `$0.006` flat per extracted PDF regardless of page count (`$0.004` Gold+; `$0` item charge on unchanged watch runs).

## 5. `structmint/pdf-image-ocr-text-extractor`

- **Best for:** Running hybrid digital + local RapidOCR ONNX on scanned PDFs, receipts, invoices, and rotated document photos without expensive LLM vision tokens.
- **Key input fields:** `urlsText`, `urls`, `sourceDatasetId`, `urlField`, `base64Files`, `ocrMode` (`"auto"` | `"force_ocr"` | `"text_only"`), `minTextCharsPerPage`, `dpi`, `autoRotate`, `minConfidence`, `includeMarkdown`, `includeBoundingBoxes`.
- **Key output fields:** `filename`, `fileType`, `status`, `pageCount`, `ocrPagesCount`, `textLayerPagesCount`, `avgConfidence`, `text`, `markdown`, `pages[]`, `ragChunks[]`, `billedEvents`, `error` + KVS `OUTPUT.md` and `OUTPUT.txt`.
- **Pricing (PPE):** `$0.00005` start + `$0.0025` per OCR page (`$0.0005` per embedded digital text-layer page; `$0` on failed/corrupt files).

## 6. `structmint/audio-podcast-transcriber`

- **Best for:** Transcribing MP3/MP4/WAV/OGG audio/video, Podcast RSS feeds, public Google Drive/Dropbox/Apple Podcasts share links, or Apify audio datasets into plain text, free `.srt`/`.vtt`/`.md`, and optional RAG chunks.
- **Key input fields:** `mediaUrls`, `rssFeedUrls`, `maxEpisodesPerFeed`, `sourceDatasetId`, `audioUrlField`, `maxDatasetItems`, `modelSize`, `byokProvider`, `byokApiKey`, `byokModel`, `language`, `initialPrompt`.
- **Key output fields:** `sourceUrl`, `title`, `status`, `durationSeconds`, `language`, `text`, `segments[]`, `ragChunks[]`, `srtUrl`, `vttUrl`, `markdownUrl`, `error`.
- **Pricing (PPE):** `$0.00005` start + `$0.0055/min` local Whisper INT8 (`$0.33/hr`) or `$0.0025/min` BYOK (`$0.15/hr`); `.srt`/`.vtt`/`.md` exports are free; `$0` on failed/silent/unchanged episodes.
