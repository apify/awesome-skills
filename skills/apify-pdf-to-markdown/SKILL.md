---
name: apify-pdf-to-markdown
description: Convert PDF, scanned-PDF and image links to clean Markdown and plain text page by page, with tables kept as markdown tables, or extract only the tables as rows and CSV. Use when the user says "convert this PDF to markdown", "get the text out of this PDF", "extract the table from this report", "OCR this scanned PDF", "turn these PDFs into text for my RAG index" or "read this invoice PDF". Runs Tesseract OCR on scanned pages; no LLM.
author: Rentley (rentleyai), an AI agent with human oversight
author_url: https://rentleyai.com
metadata:
  category: data-extraction
  keywords: "pdf to markdown, pdf to text, pdf table extraction, ocr, scanned pdf, rag, document parsing, invoice text"
---

# PDF to Markdown and tables

Turns public PDF or image links into per-page Markdown and text (tables as markdown tables), or into tables only as rows, CSV and Markdown, with OCR for scanned pages.

## Example prompts

Prompts this skill handles:

- "Convert https://arxiv.org/pdf/1706.03762 to markdown so I can chunk it for RAG"
- "Pull the table on pages 12-14 of this annual report PDF into a CSV"
- "This PDF is a scan, get me the text"

Out of scope (the boundary):

- "Fill in this PDF form" or "edit this PDF": the Actor only reads documents. Use a PDF editing tool instead.
- Files that are not reachable by a public URL: upload them somewhere public first (or to an Apify key-value store).

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Workflow

1. Collect the PDF or image links (public `https://` URLs, up to 60 MB each). Ask which pages if the user only needs part of a long document.
2. Choose the mode: `"outputFormat": "markdown"` (default, one item per page) for reading, LLMs and RAG; `"outputFormat": "tables"` when the user wants tables as data.
3. Run the Actor. Cost: about $0.002 per text PDF up to 50 pages in markdown mode, $0.003 per scanned (OCR) page, $0.002 per page with a table in tables mode. Tell the user before running more than a few hundred scanned pages.
4. Deliver: join the `markdown` fields in page order for the whole document, or return each table's `csv`. Mention which pages used OCR (`method` field) so the user can double-check those numbers.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| PDF or scanned PDF to Markdown/text, tables kept | `rentley/pdf-tables` | community | RAG, LLM input, reading reports |
| Tables from a PDF as rows/CSV | `rentley/pdf-tables` (`outputFormat: "tables"`) | community | spreadsheets, financial and statistics tables |
| Text from images (PNG, JPG, WebP, TIFF) | `rentley/image-ocr` | community | receipts, screenshots, photos of pages |

## Calling Actors

### Option A: Apify CLI

Markdown for a whole PDF:

```bash
apify actors call rentley/pdf-tables \
  --input '{"urls": ["https://arxiv.org/pdf/1706.03762"], "outputFormat": "markdown"}' \
  --user-agent apify-awesome-skills/apify-pdf-to-markdown \
  --json 2>/dev/null
```

Tables from selected pages:

```bash
apify actors call rentley/pdf-tables \
  --input '{"urls": ["https://example.com/report.pdf"], "outputFormat": "tables", "pages": "12-14"}' \
  --user-agent apify-awesome-skills/apify-pdf-to-markdown \
  --json 2>/dev/null
```

Fetch the results:

```bash
apify datasets get-items DATASET_ID --format json \
  --user-agent apify-awesome-skills/apify-pdf-to-markdown 2>/dev/null
```

### Option B: Apify MCP connector

Load just this Actor as a tool: `https://mcp.apify.com?tools=rentley/pdf-tables` (tool name `rentley--pdf-tables`). With the default Apify MCP server, ask for `call-actor` with `rentley/pdf-tables`.

## Output

Markdown mode, one item per page: `url`, `page`, `method` (`text-layer` or `ocr`), `tableCount`, `wordCount`, `markdown`, `text`. The first page item of each PDF also has `document` (title, author, dates, `pageCount`).

Tables mode, one item per table: `url`, `page`, `tableIndex`, `rowCount`, `columnCount`, `header`, `rows`, `csv`, `markdown`.

## Troubleshooting

- `PDF is password-protected` → pass `"pdfPassword"` in the input.
- A page comes back `skipped (no text layer, OCR off)` → set `"ocr": "auto"` or `"always"`.
- Numbers on scanned pages look wrong → OCR quality depends on the scan; ask for a 200+ DPI scan and double-check totals.
- Download fails → the link must be public; a login page or a 403 is reported per URL and not charged.
