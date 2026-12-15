---
name: apify-pr-coverage-check
description: Measure a company's current PR / press coverage across major media outlets. Takes a company name, runs one `site:<outlet> "<company>"` Google search per outlet in parallel through the apify/web-search Server Actor (Actor Server HTTP interface, multi-tenant, no run started), reads Google's result count for each, and reports a coverage table (results per outlet, latest article date, top headlines) plus a tier-based coverage score and gaps. Use when the user asks to "check PR coverage for <company>", "how much press does <company> get", "is <company> covered in Forbes / TechCrunch", "media coverage audit", "press footprint of <company>", "compare PR coverage of <company A> vs <company B>", or gives a company name and asks about media mentions. Do NOT use for social-media mention tracking or for reading/summarising the articles themselves (fetch them with apify--web-fetch instead).
author: Fabian Maume
author_url: https://github.com/fmaume
---

# PR coverage check

## Prerequisites

- Apify account ([sign up](https://apify.com))
- [Apify MCP server](https://mcp.apify.com) connected, which exposes the `apify--web-search` tool (Server Actor interface of [apify/web-search](https://apify.com/apify/web-search)) and `send-server-actor-request`

Input: **company name** (required). Optional: custom outlet list, date range, country, competitor names to compare.

One search per outlet: `site:<outlet> "<company>"`. Google's result count for that query is the coverage signal.

## 1. Gather input

- Company name. If the user gave it, go. Do not ask more questions unless the name is ambiguous (see 2).
- Optional, only if the user mentions them: extra/replacement outlets, `dateFrom`/`dateTo` (e.g. "last 12 months"), competitors to compare (run the same flow per company).

## 2. Build the query

- Quote the name: `"Apify"`. Keeps multi-word names together and cuts partial matches.
- **Generic-word names** (Notion, Linear, Monday, Ramp, Square, Apple-style words) produce inflated counts from unrelated articles. Add a disambiguator from the company's category: `"Notion" (app OR startup OR software)`, or use the full legal/brand name (`"Linear app"`). Tell the user which form you used.
- If the user gave a date range, pass `dateFrom` / `dateTo` (YYYY-MM-DD) as parameters, not in the query text.

## 3. Default outlet list

Use this unless the user supplies their own. Tiers drive the score.

| Tier | Outlets |
|---|---|
| 1 — top business & tech | forbes.com, techcrunch.com, bloomberg.com, reuters.com, wsj.com, nytimes.com, ft.com, businessinsider.com, cnbc.com, theverge.com, wired.com, lemonde.fr, bbc.com, welt.de |
| 2 — tech / startup trade | venturebeat.com, fastcompany.com, inc.com, entrepreneur.com, zdnet.com, techradar.com, thenextweb.com, sifted.eu, theguardian.com, axios.com |

If the company is regional (e.g. Czech, German, French), ask once whether to add local outlets (e.g. forbes.cz, e15.cz, hn.cz, handelsblatt.com, lesechos.fr) and add them as their own tier.

## 4. Run the searches — Server Actor, all in parallel

Use the dedicated Apify MCP tool `apify--web-search` (the Server Actor interface of `apify/web-search`; if that tool is missing use `send-server-actor-request` with `actor: "apify/web-search"`, same method/path/query). **Send every outlet's request as separate tool calls in a single message** so they run at once.

```
tool: apify--web-search
method: GET
path: /
query: {
  "query": "site:forbes.com \"Apify\"",
  "provider": "google",
  "resolveRedirectUrls": false
}
```

Add `"dateFrom"` / `"dateTo"` / `"countryCode"` when needed. Keep `provider: "google"` — the count comes from Google; DuckDuckGo gives no reliable total.

Cost: one "Google Search result" event per request (≈ $0.0015 on Bronze, $0.005 on Free). 21 outlets ≈ $0.03–0.11. No start fee, no run in the user's account.

## 5. Read each response

The `body` is JSON. Use:
- `search.totalResults` → **coverage count** for that outlet. Google's estimate: exact when ≤ 10, approximate above (show as `~22,900`). `0` or missing with empty `results` = no coverage.
- `results[]` → `title`, `date`, `snippet`, `displayedUrl`. Take the **latest `date`** across results as "last seen", and the 1–2 most relevant titles.
- `search.checkUrl` → Google link the user can open to verify.
- `maxResults` is ignored by the Actor (always one page, ~10 results), so don't bother setting it.

Sanity-check the hits: if snippets show the name used in an unrelated sense (a common word, a different company with the same name), say so and re-run that outlet with a disambiguated query (see 2).

Classify every hit from its `domain`, `displayedUrl`, title and snippet (earned editorial coverage is what PR cares about):

| Type | How to spot it | Counts toward score? |
|---|---|---|
| 📰 Feature | company is the subject, or a named spokesperson is quoted | yes |
| 💬 Mention | company named in passing, in a tool list, or as a data source credit ("data from Apify") | yes |
| 🏆 Ranking | leaderboards / growth lists (FT 1000, Sifted 30) | yes, flag it |
| 🛒 Vendor listicle | "best X tools", reviews, "X vs Y" pages (e.g. forbes.com/advisor) | yes, flag it |
| 🗄️ Non-editorial | registry / data subdomains (`lei.bloomberg.com`, company profile or quote pages) | **no** — drop from the count |

Regional editions (`es.wired.com`, `de.businessinsider.com`) count for the parent outlet; name the edition in the table.

On a non-200 response, or a tool error such as "rate-limiting requests" (seen when 20+ requests go out at once), retry that outlet once; if it still fails, mark it "❔ not checked".

## 6. Score

Per outlet bucket:

| Count | Label |
|---|---|
| 0 | ⬜ None |
| 1–3 | 🟨 Light |
| 4–20 | 🟩 Covered |
| > 20 | 🟦 Strong |

Coverage score (0–100): Tier 1 outlets with ≥ 1 counted hit × 6 + Tier 2 outlets with ≥ 1 counted hit × 3, capped at 100 (non-editorial hits excluded). State the formula next to the number so it isn't taken as an industry metric.

## 7. Report (Markdown, in chat)

1. **Headline**: company, query form used, date range, coverage score, "X of Y outlets mention <company>".
2. **Coverage table** sorted by count desc: Outlet | Tier | Results | Label | Hit types | Last seen | Top headline.
3. **Gaps**: Tier 1 outlets with zero coverage — these are the PR targets.
4. **Notes**: ambiguity caveats, listicle-heavy outlets, outlets not checked, the fact that counts are Google estimates of indexed pages (not traffic, not unique articles).
5. **Cost line**: number of searches × per-search price.
6. **Next step**: offer to (a) compare against competitors with the same outlet list, (b) re-run for the last 12 months to see recent momentum, or (c) fetch and summarise the top articles with `apify--web-fetch`.

For competitor comparisons, add a side-by-side table: Outlet | <Company A> | <Company B> | …, plus each company's score.

Never invent counts or headlines: report only what the searches in this session returned.
