# Gotchas & Cost Guardrails — `apify-korean-aeo-seo`

## Live Pricing & Cost Control

As of December 2026, `keyword-tracked` is billed at `$0.004` per verified `status == "ok"` keyword on the Free plan (`$0.0036` Bronze, `$0.0032` Silver, `$0.0028` Gold+; e.g., 50 keywords = `$0.20` on Free). Check the Actor's **Pricing** tab on Apify Store (<https://apify.com/ydududu/naver-seo-aeo-tracker>) or live metadata from `apify actors info` before quoting exact totals, as tier pricing can change with notice.

- Billed event is `keyword-tracked`, once per verified `status == "ok"` keyword.
- `apify-actor-start` and blocked/CAPTCHA/HTTP-error rows are unbilled (`$0`).
- Expected count equals `len(keywords)`. Setting `includeAiSummaryText: false` trims output size for tight LLM contexts, **but does not reduce event count or unit price**.
- Default `proxyConfiguration: {"useApifyProxy": false}` runs on Apify Cloud AWS with zero proxy bandwidth cost. Enabling a Korean proxy (`apifyProxyCountry: "KR"`) adds Apify Proxy bandwidth charges on top of PPE.

## Bounded REST Run & `CAMPAIGN_SUMMARY`

Because `apify actors call` has no hard spend-cap flag, use the REST API with `?maxTotalChargeUsd=` when you need a strict ceiling, and read `CAMPAIGN_SUMMARY` from the run's `defaultKeyValueStoreId` (requires `APIFY_TOKEN` exported in your shell):

```bash
RUN_DATA=$(curl -sS -X POST \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  "https://api.apify.com/v2/acts/ydududu~naver-seo-aeo-tracker/runs?waitForFinish=60&maxTotalChargeUsd=0.25" \
  -d '{"keywords":["선크림 백탁 없는 제품 추천"],"brandNames":["닥터지"],"targetDomains":["dr-g.co.kr"],"proxyConfiguration":{"useApifyProxy":false}}')

KV_ID=$(printf '%s' "$RUN_DATA" | jq -r '.data.defaultKeyValueStoreId')
curl -sS -H "Authorization: Bearer $APIFY_TOKEN" \
  "https://api.apify.com/v2/key-value-stores/${KV_ID}/records/CAMPAIGN_SUMMARY"
```

## Common Pitfalls

### Generic brand terms distort attribution

Passing category nouns (such as `청약통장` or `무기자차`) or blanket `blog.naver.com` matches unrelated pages and inflates `brandMentionedInAi` / `targetCitedInAi`. Pass real brand terms and owned subdomains or channel prefixes (`blog.naver.com/mybrand`).

### Secondary AI templates and organic slice depth

`aibExtractionMode` reports the primary template (`fender_json`, `fender_shopping`, `fender_video`, or `ssr_stock_issue`). Secondary `aib*` media and `relatedQuestions` blocks are merged automatically when present. `maxOrganicResults` (1–100) only caps links from the initial mobile search HTML and does not paginate page 2+.

### Credentials stay out of URLs

Read credentials only from `APIFY_TOKEN` or `apify login`. Never pass `?token=...` in URLs or commit secrets to a repository.
