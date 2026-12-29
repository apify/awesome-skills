# Actor index — the adjacent jobs

`mycelia/ai-readiness-llms-txt-auditor` (**author-owned, paid** $2.00 / 1,000 reachable domains) audits
the agent-facing surfaces and scores AI-readiness. It does **not** generate an `llms.txt`, and it does
not extract page bodies for RAG. For those jobs, third-party Actors (all paid, none affiliated):

| Job | Actor | Notes |
|---|---|---|
| Per-bot robots.txt verdict, no score | `zinin/ai-crawler-access-checker` | narrower: AI crawler checker for GPTBot/ClaudeBot + llms.txt presence |
| robots.txt rules for AI bots only | `locomint/ai-crawler-checker` | robots-focused, no `.well-known` or markdown checks |
| GEO/AEO visibility checker | `chrisfang100/llms-txt-ai-visibility-readiness-checker` | llms.txt + AI crawler readiness, overlapping scope |
| Generate the `llms.txt` you are missing | search the Store for "llms.txt generator" | several third-party generators; publishing a *generated* file is not the same as validating one |

Selection rule: reach for the author's Actor when the answer needs a **score, a comparison or a fix
list**; reach for a fallback when the job is *produce content* (a generator) or *extract pages*
(a crawler). Do not mix two auditors into one report without saying which one produced each number —
they disagree about soft-404s, byte caps and redirects.
