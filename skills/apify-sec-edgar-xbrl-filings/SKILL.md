---
name: apify-sec-edgar-xbrl-filings
description: "Fetch US SEC EDGAR 10-K, 10-Q, 8-K, 13F-HR, DEF 14A, S-1, and 20-F filings, parsed Form 4 XML insider trades (with Rule 10b5-1 planned-trade flags and net USD flow), structured XBRL financial ratios, automated risk red-flag alerts, and clean RAG Markdown chunks via clearstream/sec-edgar-filings-rag-api (pure HTTP, 256 MB RAM, $2.25/1k filings). Use when the user asks to pull SEC filings for a ticker or CIK, track insider buys and sells from Form 4, compare XBRL revenue/margins/free cash flow across companies, screen filings for risk red flags, or convert 10-K/10-Q documents into RAG chunks."
author: clearstream-api
author_url: https://github.com/clearstream-api
metadata:
  category: data-extraction
  keywords: "sec-edgar, xbrl, form-4, insider-trading, 10-k, 10-q, 8-k, 13f, financial-filings, rag"
---

# SEC EDGAR Filings, Form 4 Insider Trades & XBRL Ratios

Extract official US SEC EDGAR filings, parsed raw Form 4 XML insider buys/sells, XBRL CompanyFacts financial ratios, risk red-flag detections, and optional iXBRL-cleaned Markdown/RAG chunks over pure HTTP (`256 MB` RAM, zero headless browser).

*Author disclosure: `clearstream/sec-edgar-filings-rag-api` is built and maintained by the author (`@clearstream`).*

## Example prompts

Prompts this skill handles:

- "Pull the latest 10-K, 10-Q, and Form 4 filings for AAPL and NVDA and summarize net insider buying or selling."
- "Compare XBRL gross margin, operating margin, free cash flow, and debt-to-equity for MSFT, GOOGL, and META."
- "Extract clean RAG Markdown chunks and risk red flags from TSLA's most recent 10-K and 8-K filings since 2026-01-01."

Out of scope (the boundary):

- "What is AAPL's live intraday stock price and 5-minute candlestick chart?" — SEC EDGAR contains regulatory filings and financial statements, not real-time market quotes; use a market-data quote API instead.

## Prerequisites

- Apify account ([sign up](https://apify.com); free accounts include `$5/mo` platform credit)
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| SEC 10-K/10-Q/8-K/13F filings, Form 4 XML insider trades, XBRL ratios, RAG Markdown | `clearstream/sec-edgar-filings-rag-api` | community | Pure-HTTP (`256 MB`) extraction from official SEC EDGAR APIs with structured XBRL ratios and parsed Form 4 XML |

## Pricing & cost guardrails

- **Base event:** `$2.25 / 1,000` filings (`$0.00225` per filing) — includes filing metadata, XBRL CompanyFacts financials/ratios (`includeXbrlFinancials: true`), and parsed Form 4 XML insider trades (`includeInsiderTrades: true`).
- **Full document Markdown add-on:** `+$1.25 / 1,000` filings (`$0.00125` per filing) **only** when `includeDocumentMarkdown: true` is enabled.
- **Zero-waste billing:** `$0` billed on failed/empty responses, and `$0` on unchanged filings when running scheduled delta checks.
- **Cost guardrail:** Before enabling `includeDocumentMarkdown: true` across many tickers, cap `maxFilingsPerCompany` (e.g., `5`) and set `startDate` (e.g., `"2026-01-01"`), and confirm the estimated filing count with the user if `tickersOrCiks.length * maxFilingsPerCompany > 100`.

## Workflow

1. **Identify targets and scope:** Collect `tickersOrCiks` (up to 50 tickers or 1–10 digit SEC CIKs), target `formTypes` (e.g., `["10-K", "10-Q", "8-K", "4"]`), and optional `startDate`/`endDate` (`YYYY-MM-DD`).
2. **Verify live input schema (recommended before large runs):**
   ```bash
   apify actors info "clearstream/sec-edgar-filings-rag-api" --input --json \
     --user-agent apify-awesome-skills/apify-sec-edgar-xbrl-filings 2>/dev/null
   ```
3. **Run the Actor** with the minimal input required (keep `includeDocumentMarkdown: false` unless the user specifically asks for full text, red-flag scanning, or RAG chunks).
4. **Fetch and present results:** Report the filing count, key XBRL ratios (`financialRatios.*`), Form 4 net insider USD flow (`netInsiderUsd`, `insiderSignal`, `insiderTrades[]`), any `riskRedFlags[]`, and link to the Apify dataset/run.

## Calling the Actor

### Option A: Apify CLI (recommended)

Fetch recent `10-K`, `10-Q`, `8-K`, and Form `4` filings with XBRL ratios and parsed Form 4 XML insider trades (base pricing only):

```bash
apify actors call "clearstream/sec-edgar-filings-rag-api" \
  -i '{"tickersOrCiks":["AAPL","NVDA"],"formTypes":["10-K","10-Q","8-K","4"],"startDate":"2026-01-01","maxFilingsPerCompany":8,"includeXbrlFinancials":true,"includeInsiderTrades":true,"includeDocumentMarkdown":false}' \
  --json \
  --user-agent apify-awesome-skills/apify-sec-edgar-xbrl-filings \
  2>/dev/null
```

Extract full iXBRL-cleaned Markdown, risk red-flag alerts, and section-aware RAG chunks for deep 10-K analysis:

```bash
apify actors call "clearstream/sec-edgar-filings-rag-api" \
  -i '{"tickersOrCiks":["MSFT"],"formTypes":["10-K","10-Q"],"maxFilingsPerCompany":2,"includeXbrlFinancials":true,"includeDocumentMarkdown":true,"maxMarkdownChars":50000}' \
  --json \
  --user-agent apify-awesome-skills/apify-sec-edgar-xbrl-filings \
  2>/dev/null
```

Retrieve dataset items as JSON after a run completes:

```bash
apify datasets get-items DATASET_ID --format json \
  --user-agent apify-awesome-skills/apify-sec-edgar-xbrl-filings \
  2>/dev/null
```

### Option B: Apify MCP connector

Connect directly via Streamable HTTP MCP at:
<https://mcp.apify.com/?tools=clearstream/sec-edgar-filings-rag-api>

## Key output fields

Each dataset item represents one SEC filing:

- **Identifiers:** `filingId`, `cik`, `ticker`, `companyName`, `form`, `filingDate`
- **XBRL financials & ratios:** `xbrlRevenueUsd`, `xbrlNetIncomeUsd`, `financialRatios.grossMarginPct`, `financialRatios.operatingMarginPct`, `financialRatios.netMarginPct`, `financialRatios.revenueYoYGrowthPct`, `financialRatios.debtToEquity`, `financialRatios.freeCashFlowUsd`, `financialRatios.cashToDebtRatio`
- **Form 4 insider trades:** `insiderTrades[]` (transaction code, shares, price, Rule 10b5-1 planned flag), `netInsiderUsd`, `insiderSignal`
- **Document RAG & monitoring:** `riskRedFlags[]`, `estimatedTokenCount`, `isNewItem`, `isChangedItem`, `contentHash`

## Troubleshooting

- **Ticker not found or recently renamed:** Pass the company's 10-digit SEC CIK (e.g., `"0000320193"` or `"CIK0001045810"`) in `tickersOrCiks`.
- **Empty `insiderTrades` array on 10-K/10-Q rows:** Insider trade parsing applies only to Form `4` and `4/A` filings — ensure `"4"` is included in `formTypes` and `includeInsiderTrades: true`.
- **No Markdown text or `riskRedFlags` returned:** `includeDocumentMarkdown` defaults to `false` to keep runs fast and low-cost; set `"includeDocumentMarkdown": true` when full text or red-flag scanning is needed.
- **Very large 10-K output exceeding agent context:** Set `maxMarkdownChars` (e.g., `40000`) or inspect `estimatedTokenCount` and read only targeted sections from the dataset.
