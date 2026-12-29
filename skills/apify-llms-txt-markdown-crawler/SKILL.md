---
name: apify-llms-txt-markdown-crawler
description: "Crawl public documentation sites, blogs, or XML sitemaps over pure HTTP (256 MB RAM) to generate deployable llms.txt & llms-full.txt files, clean GFM Markdown, and overlapping RAG chunks (clearstream/sitemap-llms-markdown-crawler-api, $2.90/1k pages), and audit technical SEO + 2026 AI-search (GEO) readiness across 6 AI crawlers (GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended, CCBot), /llms.txt, and JSON-LD schema (clearstream/seo-technical-audit-ai-api, $4.90/1k URLs). Use when the user asks to generate llms.txt for a docs site, crawl a sitemap into RAG Markdown chunks, or run a technical SEO and AI-bot GEO audit."
author: clearstream-api
author_url: https://github.com/clearstream-api
metadata:
  category: data-extraction
  keywords: "llms-txt, sitemap-crawler, markdown-rag, technical-seo, geo-audit, ai-search, json-ld, robots-txt"
---

# Sitemap to `llms.txt`, LLM Markdown RAG Crawler & AI-Search SEO Audit

Generate llmstxt.org-compliant `llms.txt` / `llms-full.txt` files and clean RAG Markdown chunks from public sitemaps or documentation sites, and audit technical SEO plus 2026 AI-search (GEO) crawler readiness — all over pure HTTP (`256 MB` RAM, zero headless browser, SSRF-protected).

*Author disclosure: `clearstream/sitemap-llms-markdown-crawler-api` and `clearstream/seo-technical-audit-ai-api` are built and maintained by the author (`@clearstream`).*

## Example prompts

Prompts this skill handles:

- "Crawl https://docs.apify.com/actors via its sitemap (max 30 pages) and generate a deployable llms.txt, llms-full.txt, and RAG chunks."
- "Audit https://stripe.com and https://docs.apify.com for technical SEO issues, JSON-LD schema, /llms.txt validity, and whether GPTBot, ClaudeBot, and PerplexityBot are blocked."
- "Run an incremental Markdown crawl on our documentation site so only newly added or edited pages are returned for our vector DB sync."

Out of scope (the boundary):

- "Crawl a heavily client-side JavaScript SPA behind a login wall that renders empty HTML without executing JS." — Both Actors here are pure-HTTP (`256 MB`) without a headless browser; route JS-rendered or authenticated SPAs to `apify/website-content-crawler` instead.

## Prerequisites

- Apify account ([sign up](https://apify.com); free accounts include `$5/mo` platform credit)
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Crawl sitemap/docs into clean GFM Markdown, RAG chunks, `llms.txt` & `llms-full.txt` | `clearstream/sitemap-llms-markdown-crawler-api` | community | Pure-HTTP (`256 MB`) docs/blog ingestion with `sitemap_first`, `bfs_links`, or `single_pages` mode and `$0` delta skips |
| Audit technical SEO, JSON-LD schema, `/llms.txt`, and 6 AI bots (`GPTBot`, `ClaudeBot`, `PerplexityBot`, etc.) | `clearstream/seo-technical-audit-ai-api` | community | Fast `256 MB` technical SEO + GEO readiness scoring (`seoScore`, `aiReadinessScore`, `letterGrade`, ROI-sorted `quickWins`) |

## Pricing & cost guardrails

- **Sitemap / `llms.txt` Markdown Crawler (`clearstream/sitemap-llms-markdown-crawler-api`):** `$2.90 / 1,000` converted HTTP 2xx pages (`$0.0029`/page). Failed/empty pages and unchanged pages skipped via `onlyNewItems: true` are billed `$0`.
- **Technical SEO & AI-Search Audit (`clearstream/seo-technical-audit-ai-api`):** `$4.90 / 1,000` audited URLs (`$0.0049`/URL). Unchanged URLs skipped by `onlyNewItems: true`, SSRF-blocked targets, or failed fetches are billed `$0`.
- **Cost guardrail:** Start with `maxPages: 20` (and optional `includePatterns` / `excludePatterns`) when testing a new documentation domain before scaling up to `maxPages: 500`. Confirm estimated run cost with the user when crawling or auditing `> 100` pages.

## Workflow

1. **Route to the right Actor:**
   - Need Markdown corpus, RAG chunks, or generated `llms.txt` / `llms-full.txt` → `clearstream/sitemap-llms-markdown-crawler-api`.
   - Need SEO/GEO scores, AI-crawler robots.txt matrix, JSON-LD validation, or prioritized fix checklist → `clearstream/seo-technical-audit-ai-api`.
   - Need both ("audit my site's AI readiness and then generate an `llms.txt` for it") → run the audit first, then crawl the docs/sitemap.
2. **Verify live input schema before large runs:**
   ```bash
   apify actors info "clearstream/sitemap-llms-markdown-crawler-api" --input --json \
     --user-agent apify-awesome-skills/apify-llms-txt-markdown-crawler 2>/dev/null
   ```
3. **Run the Actor** with bounded `maxPages` / `urls` and `onlyNewItems: true` for recurring syncs or regression checks.
4. **Deliver results:** Summarize page counts, `llmsTxtUrl` / `llmsFullTxtUrl` Key-Value Store links (for crawls), or `letterGrade`, `seoScore`, `aiReadinessScore`, `aiCrawlerAccess`, `criticalIssues`, and top `quickWins` (for audits).

## Calling the Actors

### Option A: Apify CLI (recommended)

Generate `llms.txt`, `llms-full.txt`, and overlapping RAG chunks from a documentation site (sitemap-first with BFS fallback):

```bash
apify actors call "clearstream/sitemap-llms-markdown-crawler-api" \
  -i '{"startUrls":["https://docs.apify.com/actors"],"crawlMode":"sitemap_first","maxPages":25,"includeRagChunks":true,"generateLlmsTxt":true,"respectRobotsTxt":true,"concurrency":5}' \
  --json \
  --user-agent apify-awesome-skills/apify-llms-txt-markdown-crawler \
  2>/dev/null
```

Run a Technical SEO + 2026 AI-Search (GEO) audit across target URLs:

```bash
apify actors call "clearstream/seo-technical-audit-ai-api" \
  -i '{"urls":["https://stripe.com","https://docs.apify.com"],"checkDomainFiles":true,"followRedirects":true,"concurrency":5}' \
  --json \
  --user-agent apify-awesome-skills/apify-llms-txt-markdown-crawler \
  2>/dev/null
```

Retrieve dataset rows as JSON:

```bash
apify datasets get-items DATASET_ID --format json \
  --user-agent apify-awesome-skills/apify-llms-txt-markdown-crawler \
  2>/dev/null
```

### Option B: Apify MCP connector

Connect both tools directly via Streamable HTTP MCP:
<https://mcp.apify.com/?tools=clearstream/sitemap-llms-markdown-crawler-api,clearstream/seo-technical-audit-ai-api>

## Key output fields

- **`clearstream/sitemap-llms-markdown-crawler-api`:**
  - Dataset items: `estimatedTokenCount`, `internalLinkCount`, `externalLinkCount`, `codeBlockCount`, `tableCount`, `headingCount`, `ragReadyScore` (`0–100`), `ragChunks`, `isNewItem`, `isChangedItem`, `contentHash`
  - Key-Value Store `OUTPUT`: `llmsTxtUrl`, `llmsFullTxtUrl`, `llmsTxtPreview` (full files saved as `OUTPUT_LLMS_TXT` and `OUTPUT_LLMS_FULL_TXT`)
- **`clearstream/seo-technical-audit-ai-api`:**
  - Scores & grade: `letterGrade` (`A+`–`F`), `seoScore` (`0–100`), `aiReadinessScore` (`0–100`)
  - AI-search & schema: `aiCrawlerAccess` (`allowed` / `blocked` / `unspecified` for `GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`, `CCBot`), `schemaTypesFound`, `hasFaqOrHowToSchema`, `hasOrganizationSchema`, `jsonLdParseErrors`
  - Actionable checklist: `criticalIssues` (`[{ code, message, impactPoints }]`), `warnings`, `quickWins` (`[{ code, title, action, impactPoints, category }]`), `isChangedItem`

## Troubleshooting

- **Fewer pages crawled than expected:** Check whether `respectRobotsTxt: true` is honoring `Disallow` rules or whether `startUrls` points to a deeply nested path; try passing the root `/sitemap.xml` URL or switching `crawlMode` to `"bfs_links"` with `includePatterns`.
- **Empty Markdown on a JS-only SPA:** Pure-HTTP extraction only parses server-rendered HTML; switch to `apify/website-content-crawler` for client-rendered SPAs.
- **Target URL rejected with SSRF error:** Both Actors strictly block `localhost`, private IPs, and non-HTTPS schemes; verify the target is a public `https://` URL.
- **0 items returned on a second scheduled run:** When `onlyNewItems: true`, unchanged pages are intentionally skipped at `$0` cost; omit `onlyNewItems` or set it to `false` to force a full re-emit.
