# Actor Index & Sample Inputs

| Actor ID | Primary Input Fields | Output Highlights |
|----------|----------------------|-------------------|
| `ponderable_zeitgeist/b2b-lead-ai-markdown-extractor` | `startUrls`, `crawlContactPages` (`true`), `maxPagesPerDomain` (`3`) | `emails`, `phones`, `socialProfiles`, `techStack`, `markdown` |
| `ponderable_zeitgeist/ai-seo-geo-schema-auditor` | `startUrls`, `crawlInternalPages` (`true`), `checkBrokenLinks` (`true`) | `geoReadinessScore`, `aiBotsAllowed`, `hasLlmsTxt`, `jsonLdTypes`, `recommendations` |
| `ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor` | `startUrls`, `maxProductsPerStore` (`25`), `expandVariants` (`true`), `targetCurrency` (`"USD"`) | `priceNormalizedUsd`, `discountPct`, `inStock`, `variants` |
| `ponderable_zeitgeist/mcp-docs-openapi-rag-chunker` | `startUrls`, `maxPages` (`20`), `chunkMaxTokens` (`500`) | `chunkId` (`sha256:...`), `headingPath`, `markdown`, `mcpResource` |
| `ponderable_zeitgeist/github-oss-dev-lead-intelligence` | `repositories` (`["modelcontextprotocol/servers"]`), `extractDeveloperLeads` (`true`) | `momentumScore`, `spdxLicenseRisk`, `aiTechStack`, `developerLeads` |
| `ponderable_zeitgeist/youtube-transcript-rag-chapter-extractor` | `videoUrls`, `preferredLanguages` (`["en"]`), `targetChunkChars` (`1200`) | `chapters`, `deepLinkUrl`, `chunkId`, `transcriptMarkdown` |
| `ponderable_zeitgeist/hn-dev-buying-intent-lead-miner` | `keywords` (`["firecrawl alternative", "rag chunking"]`), `lookbackDays` (`30`) | `intentScore`, `intentCategory`, `authorProfile`, `sdrOutreachHook` |
| `ponderable_zeitgeist/sec-edgar-financial-filings-ai-rag-extractor` | `tickersOrCiks` (`["NVDA"]`), `formTypes` (`["10-K","10-Q"]`), `includeXbrlFinancials` (`true`) | `xbrlFinancials` (Revenue, Net Income, Margin, Cash, Debt, EPS), `markdownChunks` |
| `ponderable_zeitgeist/arxiv-pubmed-research-paper-rag-extractor` | `queries` (`["agentic RAG"]`), `sources` (`["arxiv","pubmed","openalex"]`), `maxPapersPerSource` (`10`) | `title`, `citationCount`, `openAccessPdfUrl`, `bibtex`, `ragChunks` |
