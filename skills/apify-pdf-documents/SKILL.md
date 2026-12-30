---
name: apify-pdf-documents
description: >-
  Extract data from PDFs and images with pay-per-use Apify Actors: tables to rows (bank statements, invoices, reports, ready for CSV or Excel), text page by page for RAG and search, and OCR for scanned PDFs and images in 26 languages. Use when the user says "pdf to excel", "extract tables from this pdf", "convert bank statement to csv", "pdf to text", "ocr this scan", "read text from image", or "chunk this pdf for rag".
author: Rowfeed
author_url: https://apify.com/rowfeed
metadata:
  category: data-extraction
  keywords: "pdf, pdf to excel, pdf to csv, pdf table extraction, bank statement converter, pdf to text, ocr, scanned pdf, image to text, rag, document parsing"
---

# PDF and document extraction (tables, text, OCR)

Extract data from PDFs and images with pay-per-use Apify Actors: tables to rows (bank statements, invoices, reports, ready for CSV or Excel), text page by page for RAG and search, and OCR for scanned PDFs and images in 26 languages.

Disclosure: the routed Actors are built and sold by the skill author (Rowfeed); you pay per result on Apify, no subscription.

## Example prompts

Prompts this skill handles:

- "Convert these 12 bank statement PDFs into one CSV of transactions"
- "Extract the text of this 300-page PDF page by page so I can search it"
- "OCR these scanned German invoices and give me the text"

Out of scope (the boundary):

- "Fill in this PDF form for me" — this skill reads documents; it does not edit or fill them.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- All three Actors run with limited permissions, so no approval step is needed. In `rowfeed/pdf-table-extractor`, public links go in `pdfs`. A file the user uploaded in Apify Console goes in `pdfFile`.
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Workflow

1. Pick the Actor from the routing table for the user's need.
2. Fetch its input schema (`apify actors info ACTOR_ID --input --json --user-agent apify-awesome-skills/apify-pdf-documents 2>/dev/null`) and build the input. Every Actor takes a list, so batch the user's items into one run.
3. Estimate the cost with the table under "Cost and output fields" and tell the user before large runs. A cap (`maxTotalChargeUsd`) below the minimum in the table is refused by Apify before the run starts.
4. Run, then summarise the rows returned and give the dataset link.

### Bank statements: check that the numbers add up

1. Run `rowfeed/pdf-table-extractor`. Each row has the cells by column name in `data`, and as a list in `cells`.
2. Read `balance_check` on every row: `ok` means the amount and the previous balance add up to this balance, `mismatch` means they do not, and `null` means the row could not be checked.
3. Check the whole statement too: opening balance plus all transactions must equal the closing balance.
4. List every `mismatch` with `file_name`, `page` and `row`, and ask the user to compare it with the PDF. Never correct an amount yourself.
5. Columns without a readable header are named `col_1`, `col_2` and so on. Ask the user what they contain if it is not obvious. Column names over two lines are joined when the second line clearly names the columns. Check the first row before you use the names: if it holds words where the other rows hold numbers, it is a second header line, not data.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Tables in PDFs to rows | `rowfeed/pdf-table-extractor` | community | Bank statements, invoices, reports; one row per table row with page number |
| Text of PDFs page by page | `rowfeed/pdf-page-text-extractor` | community | Digital PDFs, page-level text for RAG and search |
| Scanned PDFs and images (OCR) | `rowfeed/image-to-text-ocr` | community | Tesseract OCR, 26 languages, page by page |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Cost and output fields

List prices, checked 28 December 2026.

| Actor | Price | Minimum cap | Main output fields |
|---|---|---|---|
| `rowfeed/pdf-table-extractor` | $0.002 per run, $0.0001 per page read, $0.003 per page with a table | $0.02 | `file_name`, `page`, `table`, `row`, `columns`, `data`, `balance_check`, `excel_url` |
| `rowfeed/pdf-page-text-extractor` | $0.007 per run, $0.0005 per page with text | $0.10 | `url`, `page`, `text` |
| `rowfeed/image-to-text-ocr` | $0.0005 per run, $0.001 per page read with OCR, $0.0004 per page that already has text | $0.10 | `url`, `page`, `text`, `method`, `ocr_confidence`, `char_count` |

Put many PDFs in one run. For the text Actor the start fee costs more than 10 pages do.

## Calling Actors — choose your interface

### Option A: Apify CLI (recommended for portability)

    apify actors call "rowfeed/pdf-table-extractor" \
      -i '{"pdfs":["https://example.com/statement.pdf"],"mode":"auto"}' \
      --json \
      --user-agent apify-awesome-skills/apify-pdf-documents \
      2>/dev/null

    # Fetch results
    apify datasets get-items DATASET_ID --format json \
      --user-agent apify-awesome-skills/apify-pdf-documents 2>/dev/null

### Option B: Apify MCP connector

Hosted MCP server at <https://mcp.apify.com>, for example `https://mcp.apify.com?tools=rowfeed/pdf-table-extractor,rowfeed/pdf-page-text-extractor,rowfeed/image-to-text-ocr`.
Documented at <https://docs.apify.com/platform/integrations/mcp>.

### Option C: MCP client of your choice (e.g. `mcpc`)

Standalone CLI client. See <https://github.com/apify/mcpc>.

## Troubleshooting

- PDFs must be reachable by URL (public or signed link); password-protected files are reported, not charged.
- Use OCR only for scans; digital PDFs are faster and cheaper with the text extractor.
- A row with `error` and `errorMessage` was not charged; the message says what to fix.
