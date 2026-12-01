---
name: apify-mycelia-ai-readiness-auditor
description: Audit whether a website is ready for AI agents and LLM search: validates /llms.txt and /llms-full.txt (with SPA soft-404 rejection), .md markdown twins and Accept: text/markdown negotiation, /.well-known MCP and agent-skills manifests, robots.txt rules for AI crawlers (GPTBot, ClaudeBot, OAI-SearchBot, PerplexityBot), JSON-LD, and returns a 0-100 AEO score with concrete priority fixes. Use when asked if a site has llms.txt, whether ChatGPT/Perplexity/Claude can crawl or cite it, if a domain is AI/agent-ready, what to add for GEO or AEO, whether a competitor ships an llms.txt or MCP manifest, or to score/compare AI-readiness across a list of domains or competitors. HTTP only, no browser.
author: Mycelia
author_url: https://apify.com/mycelia
metadata:
  category: data-extraction
  keywords: llms.txt, AI readiness, AEO, GEO, AI crawlers, robots.txt GPTBot, MCP manifest, well-known, markdown twin, agent discovery, JSON-LD, llms-full.txt, AI SEO audit
---

# Is this site ready for AI agents and LLM search?

Given any list of domains, this skill returns the one thing an SEO or platform team keeps failing to
answer: **what an AI agent actually gets when it comes for this brand**. It validates the
agent-facing surfaces (`/llms.txt`, `/llms-full.txt`, `.md` twins, `.well-known` MCP manifests), reads
`robots.txt` as an **AI crawler policy** (which bots may *cite* you vs which may *train* on you), and
turns the whole crawl into a 0-100 `ai_readiness_score` with `priority_fixes` you can act on — in one
parallel HTTP pass, no browser.

Disclosure: the primary Actor here (`mycelia/ai-readiness-llms-txt-auditor`) is built and maintained by
the author of this skill and is paid, pay-per-event ($2.00 per 1,000 reachable domains; unreachable
domains cost $0). Community fallbacks in `references/actor-index.md` are third-party and paid too.
Links have no referral parameters.

## Example prompts

Prompts this skill handles:

- "Does cloudflare.com have an llms.txt? Is it real or a soft-404?"
- "Can ChatGPT and Perplexity crawl my site? What does my robots.txt actually allow?"
- "Audit my site for AI / agent readiness and tell me what to fix first."
- "Compare AI-readiness for these 20 competitors and give me a score per domain."
- "Which of these customers already publish an MCP or `.well-known` manifest?"
- "Is my docs site machine-readable — llms-full.txt, .md twins, JSON-LD?"

Out of scope (the boundary): this is a **public-surface audit of what an HTTP agent sees**, not an SEO
rankings tool, not a link index, and not a content generator (it never writes an `llms.txt` for you).
For page bodies use a content crawler — see `references/actor-index.md`.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)
- Nothing else: plain HTTPS egress, no browser, no proxy. Per-domain cloud latency is ~1 s
  (median 1,017 ms, p90 1,762 ms measured), and the whole 25-domain run took 9.3 s.

## Workflow

1. Decide what the user is actually asking, because the answer field differs:
   *"do we have llms.txt"* → `has_llms_txt` + `llms_txt_scope`; *"can AI bots crawl us"* →
   `ai_search_bots_allowed`, `blocked_ai_bots`; *"what should we fix"* → `priority_fixes`;
   *"how do we compare"* → `ai_readiness_score` / `readiness_grade`. Never answer from the score alone.
2. Write the input: `urls` accepts bare domains, full URLs, or `{url}`/`{website}` objects from a
   Maps/directory scraper (duplicate domains are deduplicated before billing), plus
   `checkWellKnownManifests` and `checkMarkdownTwin` (both default `true`, set one `false` for a
   focused audit), `maxConcurrency` (1–40, default 15) and `timeoutSecs` (5–30, default 15).
3. Run it and read the **KV summary** as well as the dataset:

```bash
apify actors call mycelia/ai-readiness-llms-txt-auditor   --input '{"urls":["cloudflare.com","anthropic.com","figma.com"],"maxConcurrency":8}'   --user-agent apify-awesome-skills/apify-mycelia-ai-readiness-auditor   --json 2>/dev/null
```

4. Read the billing + outcome summary (`<defaultKeyValueStoreId>` comes from the JSON output above):

```bash
apify api GET "key-value-stores/<defaultKeyValueStoreId>/records/SUMMARY"   --user-agent apify-awesome-skills/apify-mycelia-ai-readiness-auditor 2>/dev/null
```

   `SUMMARY.charged_events == SUMMARY.reachable` reconciles spend — unreachable and DNS-failed domains
   are pushed to the dataset and billed `0` events.
5. Pull the rows only if you need per-domain detail:

```bash
apify datasets get-items <defaultDatasetId> --format json   --user-agent apify-awesome-skills/apify-mycelia-ai-readiness-auditor 2>/dev/null
```

Full input schema (token-free): `GET https://api.apify.com/v2/acts/mycelia~ai-readiness-llms-txt-auditor/builds/default`

Published one-click Task pages (append `.md` for the machine-readable rendition) — use these when the
user wants a narrow audit rather than a full score:

- llms.txt and Markdown validator — <https://apify.com/mycelia/ai-readiness-llms-txt-auditor/examples/llms-txt-and-markdown-for-agents-validator>
- AI crawler robots.txt auditor — <https://apify.com/mycelia/ai-readiness-llms-txt-auditor/examples/ai-search-crawler-robots-txt-auditor>
- MCP and `.well-known` agent readiness score — <https://apify.com/mycelia/ai-readiness-llms-txt-auditor/examples/mcp-and-well-known-agent-readiness-score>

## Key output fields

| Field | Use |
|---|---|
| `ai_readiness_score` / `readiness_grade` | 0-100 and A-F for comparison; grade thresholds are fixed |
| `has_llms_txt` / `llms_txt_url` / `llms_txt_scope` | whether it exists and **where** — `root`, a `<link rel="llms-txt">` href, or `docs_subdomain` |
| `llms_txt_bytes` / `llms_txt_truncated` | size, and whether the size is a floor (350 KB read cap) |
| `llms_txt_links_count` | a 4-line `llms.txt` and a 300-link index both "exist"; only the second is useful |
| `has_llms_full_txt`, `markdown_twin_supported`, `served_markdown_variant` | low-token ingestion paths an agent can actually use |
| `well_known_manifests` | which of `mcp`, `agent-skills`, `ard`, `a2a-agent`, `ai-plugin` resolve as real JSON |
| `ai_search_bots_allowed` / `ai_training_bots_allowed` / `blocked_ai_bots` | cited vs trained, per bot, from RFC 9309 group matching |
| `meta_noai_directive`, `thin_spa_shell` | you are opted out of AI, or you serve a shell an agent can't read |
| `jsonld_types` | whether an agent can get structured entities at all |
| `priority_fixes` | the actionable list — quote these, they are sentence-shaped (`publish_llms_txt_at_root`, `unblock_ai_search_bots:GPTBot`) |
| `final_url` | what the agent was actually served after redirects — **check this before recommending a metadata fix** |

## Do not

- Do not report `llms_txt_bytes` as the file size when `llms_txt_truncated: true` — it is a floor.
- Do not call a root `404` "no llms.txt": many brands publish only on `docs.` — report
   `llms_txt_scope: "docs_subdomain"` and `publish_llms_txt_at_root` instead.
- Do not infer a blocked bot from a user agent string; read `blocked_ai_bots`.
- Do not use it to fetch content for RAG — it audits surfaces, it does not extract pages.

## References

- `references/gotchas.md` — what the 25-domain benchmark actually measured, and the traps in each field.
- `references/actor-index.md` — third-party Actors for the adjacent jobs (content crawling, generators).
