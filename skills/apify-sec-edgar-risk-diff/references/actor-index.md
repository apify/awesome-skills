# Actor index — apify-sec-edgar-risk-diff

The agent reads this after `SKILL.md` when choosing inputs or deciding whether a request belongs here at all.

| User intent | Actor ID | Tier | Notes |
|---|---|---|---|
| Deterministic or AI 10-K/10-Q risk-factor diff against the prior same-form filing, plus a structured briefing | `sanonymous/sec-edgar-ai-briefing` | community | Pay-per-event: `filing-fetched` $0.0005, `extractive-brief` $0.005, `ai-brief` $0.05, `risk-factor-diff` $0.002, `apify-actor-start` $0.00005. No LLM key required; `llmApiKey: ""` selects extractive mode. |

## Decision matrix for `sanonymous/sec-edgar-ai-briefing`

| Question | Input choice |
|---|---|
| Which companies? | Official SEC tickers in `tickers`; 10-digit CIKs in `ciks`. Both are combined and deduplicated. Numeric strings in `tickers` resolve directly as CIKs. |
| Which forms? | `filingTypes: ["10-K"]` for annual risk-factor comparison, `["10-Q"]` for quarterly, `["10-K","10-Q"]` for both. Amendments are grouped by form family. |
| How many filings? | `maxFilings` (1–50 per company). A diff requires a prior same-form filing in `filings.recent` even if `maxFilings` is `1`. |
| Want risk themes compared? | `includeRiskDiff: true` (default) finds the most recent earlier filing of the same form family and fetches up to 60,000 chars of its primary document. Set `false` to save $0.002 + prior fetch when only a brief is needed. |
| Narrative AI or deterministic? | `llmApiKey: ""` (default) → `analysisMode: "extractive"`, `tokensUsed: 0`, $0.005 brief. A valid key → `analysisMode: "ai"`, `tokensUsed > 0`, $0.05 brief plus the user's LLM provider charges. Any LLM error falls back to extractive. |
| LLM provider/model? | `llmProvider` one of `openai`, `anthropic`, `gemini`, `openai-compatible`; `llmModel` overrides provider defaults. `openai-compatible` requires `LLM_BASE_URL` in the run environment. |
| Detail level / caching? | `analysisDepth`: `brief` (14,000-char LLM prompt cap) or `full` (24,000-char cap). AI results are cached in the default KeyValueStore under a SHA-256 key of accession number, depth and model, so repeated runs reuse cached briefs. |
| Async completion? | `webhookUrl` (HTTPS only) receives counts, `aborted` and `charges` on completion. |

## Boundaries — when not to route here

- General filing lists, Form 4 insider transaction tables, 13F holdings deltas, Form D raises, IPO calendars, or non-US exchange filings: use a broader SEC/regulator records skill such as `apify-sec-regulatory-intelligence`. This Actor's `Form 4` and `13F` inputs still emit the same generic 13-field briefing record, not structured trade or holdings tables.
- Live stock prices, valuation, screening or investment advice: decline.
- Archived SEC `submissions-*.json` history: only `filings.recent` is indexed, so very old filings cannot be compared.

## Verify before running

1. Check live Actor status and current prices:

```bash
apify actors info "sanonymous/sec-edgar-ai-briefing" --json --user-agent apify-awesome-skills/apify-sec-edgar-risk-diff 2>/dev/null
```

2. If the Store has changed fields, re-check the documented `--input` examples in `SKILL.md` against `.defaultBuild.inputSchema` and update them before running.
