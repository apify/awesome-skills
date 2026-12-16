---
name: apify-b2b-rag-intelligence
description: >
  Extract clean LLM/RAG Markdown chunks and structured B2B intelligence across
  9 specialized zero-browser Apify Store Actors: B2B domain emails/contacts and
  36+ SaaS tech-stack signals, AI Search (GEO) and llms.txt readiness audits,
  Shopify product and SKU variant price/stock monitoring normalized to USD,
  developer docs/sitemap/OpenAPI RAG chunking with SHA-256 vector IDs, GitHub
  repository traction and SPDX license lead mining, YouTube timestamped chapter
  transcripts, Hacker News/StackOverflow/Dev.to buying-intent signals, SEC
  EDGAR 10-K/10-Q/8-K US-GAAP XBRL financial filings, and arXiv/PubMed/OpenAlex
  scientific papers with BibTeX. Use when the user asks to "enrich B2B company
  domains into leads and Markdown", "audit a site for AI search GEO or
  llms.txt", "monitor Shopify competitor SKU prices and stock", "chunk docs or
  OpenAPI specs for RAG", "extract SEC EDGAR 10-K XBRL metrics and Item 1A
  chunks", "pull YouTube timestamped transcripts for RAG", or "search arXiv and
  PubMed papers with BibTeX".
author: Zhiyi Yang
author_url: https://github.com/yy3350008-lgtm
metadata:
  category: data-extraction
  keywords: "b2b-leads, rag, markdown-chunking, sec-edgar, xbrl, shopify-scraper, geo-seo, llms-txt, youtube-transcript, arxiv-pubmed, buying-intent, github-intelligence"
---

# Apify B2B Lead & AI RAG Intelligence Suite

Route domain-specific B2B enrichment, financial/scientific RAG chunking, and e-commerce price intelligence tasks to fast, zero-browser HTTP Actors on Apify Store that emit deterministic JSON and SHA-256-indexed Markdown chunks.

> **Disclosure:** Routed `ponderable_zeitgeist/*` Actors on the Apify Store are built and maintained by the skill author ([Zhiyi Yang](https://github.com/yy3350008-lgtm)) using Pay-Per-Event pricing.

## Example prompts

Prompts this skill handles:

- "Extract normalized US-GAAP XBRL revenue/margins and Item 1A Risk Factor Markdown RAG chunks from NVDA and AAPL's latest 10-K filings."
- "Enrich these 10 SaaS company domains with verified business emails, tech-stack signals, and clean Markdown, then audit their `/llms.txt` and GPTBot/ClaudeBot GEO readiness."
- "Track all SKU variants, stock availability, and >15% USD-normalized discounts on a competitor's Shopify storefront."

Out of scope (the boundary):

- "Log into a private password-protected dashboard or bypass a CAPTCHA wall" — these Actors only extract publicly accessible web, API, SEC, and academic endpoints without browser login automation. For general dynamic JS browser crawling, use `apify/website-content-crawler` instead.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Workflow

1. **Match the target source** to the dedicated Actor in the routing table below (and [references/actor-index.md](references/actor-index.md) for full schemas).
2. **Inspect or build the JSON input** with explicit bounds (`maxPagesPerDomain`, `maxProductsPerStore`, `maxFilingsPerCompany`, or `maxPapersPerSource`) so cost stays predictable.
3. **Call the Actor** via Apify CLI or the Apify MCP connector (`https://mcp.apify.com`) and retrieve the resulting Dataset items.
4. **Return structured findings** (key metrics, SHA-256 chunk IDs, deep-links, and Dataset/Console link).

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| B2B emails, contacts, 36+ SaaS stack signals & clean Markdown | `ponderable_zeitgeist/b2b-lead-ai-markdown-extractor` | community | Company domain lead enrichment & `/llms.txt` conversion |
| AI Search (GEO: GPTBot/ClaudeBot/PerplexityBot), `/llms.txt` & JSON-LD SEO audit | `ponderable_zeitgeist/ai-seo-geo-schema-auditor` | community | 0-100 GEO citation & technical SEO scoring |
| Shopify & e-commerce SKU variant price, stock & 18-currency USD monitor | `ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor` | community | Competitor price-drop & restock alerts |
| Developer docs, XML sitemaps & OpenAPI/Swagger to SHA-256 RAG chunks | `ponderable_zeitgeist/mcp-docs-openapi-rag-chunker` | community | Code-fence-safe Markdown chunking for Vector DBs |
| GitHub repository momentum, AI/MCP stack, SPDX license & maintainer leads | `ponderable_zeitgeist/github-oss-dev-lead-intelligence` | community | Open-source ecosystem & developer lead research |
| YouTube transcripts, timestamped chapters & deep-linked RAG chunks | `ponderable_zeitgeist/youtube-transcript-rag-chapter-extractor` | community | Video knowledge ingestion without browser overhead |
| Hacker News, StackOverflow & Dev.to buying-intent & churn lead mining | `ponderable_zeitgeist/hn-dev-buying-intent-lead-miner` | community | 0-100 developer buying-intent & SDR outreach hooks |
| SEC EDGAR 10-K, 10-Q & 8-K US-GAAP XBRL financials & Item-aware RAG chunks | `ponderable_zeitgeist/sec-edgar-financial-filings-ai-rag-extractor` | community | Public equity research & financial filing RAG |
| arXiv, PubMed & OpenAlex papers, citations, OA PDFs, BibTeX & RAG chunks | `ponderable_zeitgeist/arxiv-pubmed-research-paper-rag-extractor` | community | Scientific & biomedical literature review |

## Calling Actors — choose your interface

### Option A: Apify CLI (recommended for portability)

    # Example 1: SEC EDGAR 10-K XBRL + Item-aware Markdown RAG chunks
    apify actors call "ponderable_zeitgeist/sec-edgar-financial-filings-ai-rag-extractor" \
      -i '{"tickersOrCiks":["NVDA"],"formTypes":["10-K"],"maxFilingsPerCompany":1,"includeXbrlFinancials":true,"extractFilingMarkdownChunks":true}' \
      --json \
      --user-agent apify-awesome-skills/apify-b2b-rag-intelligence \
      2>/dev/null

    # Example 2: Shopify SKU variant price & stock monitor normalized to USD
    apify actors call "ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor" \
      -i '{"startUrls":[{"url":"https://gymshark.com"}],"maxProductsPerStore":20,"expandVariants":true,"targetCurrency":"USD"}' \
      --json \
      --user-agent apify-awesome-skills/apify-b2b-rag-intelligence \
      2>/dev/null

    # Fetch Dataset items from the returned defaultDatasetId
    apify datasets get-items DATASET_ID --format json \
      --user-agent apify-awesome-skills/apify-b2b-rag-intelligence 2>/dev/null

### Option B: Apify MCP connector

Connect your MCP client to <https://mcp.apify.com> and enable any of the `ponderable_zeitgeist/*` Actors above as direct callable tools. Documentation: <https://docs.apify.com/platform/integrations/mcp>.

### Option C: MCP client of your choice (e.g. `mcpc`)

Standalone CLI client for MCP tool execution: <https://github.com/apify/mcpc>.

## Troubleshooting

- **Empty Shopify products array** → Target store is not running Shopify's `/products.json` storefront API or blocks datacenter IPs; enable Apify Proxy in `proxyConfiguration`.
- **SEC EDGAR rate limiting (HTTP 429)** → Keep `maxFilingsPerCompany` ≤ 5 per run and pass a descriptive contact string in `secUserAgent`.
- For detailed cost guardrails, PPE pricing breakdown, and recovery tips, see [references/gotchas.md](references/gotchas.md) and [references/actor-index.md](references/actor-index.md).
