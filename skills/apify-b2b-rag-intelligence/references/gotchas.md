# Cost Guardrails & Error Recovery

1. **Always bound crawl fan-out on initial runs**:
   - Set `maxPagesPerDomain: 3` on `b2b-lead-ai-markdown-extractor` and `ai-seo-geo-schema-auditor`.
   - Set `maxProductsPerStore: 25` on `ecommerce-shopify-price-stock-monitor` before scaling to full 250+ SKU catalogs.
   - Set `maxFilingsPerCompany: 1` or `2` on `sec-edgar-financial-filings-ai-rag-extractor` when testing a new ticker list.
2. **Zero-browser efficiency**:
   - All 9 Actors use async HTTP + structured parsers rather than headless Chromium, keeping typical runs under 3–10 seconds with minimal compute memory (`128–256 MB`).
3. **YouTube captions availability**:
   - Videos with creator-disabled captions and no auto-generated track return metadata + chapter timestamps without transcript chunks; verify `hasTranscript: true` in the returned item.
