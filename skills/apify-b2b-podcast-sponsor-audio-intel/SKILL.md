---
name: apify-b2b-podcast-sponsor-audio-intel
description: Query spoken B2B podcast sponsors, promo codes, advertiser domains, ad placements, and timestamps extracted from audio transcription and show notes via Apify Actor mellowbot/b2b-podcast-sponsor-audio-intel.
metadata:
  version: "1.0"
  keywords: "apify, podcasts, podcast-sponsors, b2b-saas, ad-intelligence, promo-codes, audio-transcription, media-buying, sales-intelligence"
---

# B2B Podcast Sponsor & Ad Read Database

Query spoken pre-roll, mid-roll, and post-roll podcast sponsor reads extracted from audio transcription alongside show-note sponsors across B2B SaaS, Tech & AI, VC & Startups, Marketing & Growth, and Finance & Earnings shows.

## Prompts this skill handles

- "Which B2B SaaS brands bought spoken mid-roll podcast ads this month, and what promo codes did they use?"
- "Find podcasts where Vanta or Linear ran spoken sponsorships with exact episode timestamps."
- "Pull recent VC and AI podcast episodes with advertiser domains and promo codes published after 2026-11-01."

## Out of scope

- Full copyrighted podcast transcripts or raw MP3 downloads (only structured factual sponsor metadata and timestamps are returned).
- Consumer entertainment, true crime, or sports podcasts outside B2B categories.

## Cost & Billing Disclosure (Paid Pay-Per-Event)

This skill calls the author-maintained paid Pay-Per-Event Actor `mellowbot/b2b-podcast-sponsor-audio-intel`:

- **Actor start (`apify-actor-start`):** `$0.005` per batch run.
- **Per record (`episode-intel`):** `$0.01` (`$10.00` per 1,000 records; platform compute is absorbed by the Actor creator).
- **Spend caps:** Always start with a small `maxResults` (`10` to `25`) and pass `maxTotalChargeUsd` (for example `0.30`) so the run stops cleanly before exceeding your budget. Confirm with the user before running queries above `50` records.
- **Zero-charge MCP discovery:** Standby MCP `initialize`, `tools/list`, `prompts/list`, and `resources/list` incur `$0`.

## Prerequisites

- Apify account authenticated via `apify login` (Apify CLI) or the `APIFY_TOKEN` environment variable. Never paste tokens into URLs or command arguments.
- Optional MCP connection: `https://mcp.apify.com?tools=mellowbot/b2b-podcast-sponsor-audio-intel` or immutable Standby URL `https://BAa78tZeq00qbqztu.apify.actor/mcp`.

## Workflow

1. Clarify the filter scope before triggering a paid run:
   - `categories`: `["B2B SaaS", "Tech & AI", "VC & Startups", "Marketing & Growth", "Finance & Earnings"]`
   - `extractionSources`: `["audio_whisper_llm", "show_notes_verified"]` (use `["audio_whisper_llm"]` to isolate spoken audio ads omitted from show notes)
   - `adPlacements`: `["pre-roll", "mid-roll", "post-roll", "show-notes"]`
   - `sponsorBrand` or `sponsorDomain`: filter to a specific advertiser across shows
   - `requireSponsorsOnly`: `true` (recommended default for sponsor prospecting)
   - `requirePromoCode`: `true` to isolate direct-response campaigns with tracked codes
   - `sincePublishedDate`: ISO date (`YYYY-MM-DD`) for incremental monitoring
   - `maxResults`: bounded integer (default `20` for initial previews)
2. Run a bounded preview first via Apify CLI (Option A) or MCP (Option B).
3. Summarize unique sponsor brands alongside advertiser domains, show titles, ad placements, timestamps, and promo codes without duplicating episodes.

## How to Run

### Option A: Apify CLI (Recommended)

~~~bash
apify actors call "mellowbot/b2b-podcast-sponsor-audio-intel" \
  -i '{"categories":["B2B SaaS","Tech & AI"],"extractionSources":["audio_whisper_llm"],"adPlacements":["mid-roll","pre-roll"],"requireSponsorsOnly":true,"maxResults":20}' \
  --max-total-charge-usd 0.30 \
  --json \
  --user-agent apify-awesome-skills/apify-b2b-podcast-sponsor-audio-intel \
  2>/dev/null
~~~

### Option B: Streamable HTTP MCP (`query_b2b_podcast_sponsors`)

~~~json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "query_b2b_podcast_sponsors",
    "arguments": {
      "categories": ["B2B SaaS", "VC & Startups"],
      "requirePromoCode": true,
      "maxResults": 15
    }
  }
}
~~~

## Caveats & Troubleshooting

- **Zero rows on narrow filters:** Remove `requirePromoCode: true` or include both `audio_whisper_llm` and `show_notes_verified` in `extractionSources`.
- **Payload size in Standby mode:** Standby HTTP `/query` responses stay under `200 KB` before billing for Clay and n8n compatibility; use batch runs for wider historical pulls.
- **Compliance:** Returns public commercial sponsor reads and company tickers only; no listener or personal PII is collected.
