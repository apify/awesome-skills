---
name: b2b-podcast-sponsor-audio-intel
description: Query B2B podcast spoken sponsors plus promo codes and advertiser domains via Apify Actor `mellowbot/b2b-podcast-sponsor-audio-intel`.
---

# B2B Podcast Sponsor & Ad Read Database

Query spoken pre-roll or mid-roll podcast sponsor mentions extracted from audio transcription alongside verified show-note sponsors across B2B SaaS, Tech & AI, VC & Startups, Marketing & Growth, or Finance & Earnings podcasts.

## Cost & Billing Disclosure (Paid Pay-Per-Event)

This skill invokes the paid Apify Pay-Per-Event (PPE) Actor `mellowbot/b2b-podcast-sponsor-audio-intel`:
- **Actor start:** `$0.005` per batch run.
- **Per record returned (`episode-intel`):** `$0.01` (`$10.00` per 1,000 episode intelligence records; platform compute is absorbed by the Actor creator).
- **Spend guardrails:** Always set `maxResults` in the Actor input (start with `10` to `25` for exploratory queries) and pass `maxTotalChargeUsd` (for example `0.30`) on Apify API calls to cap spend automatically.
- **Zero-charge discovery:** Standby MCP `initialize` plus `tools/list`, `prompts/list`, and `resources/list` incur `$0`.

## Prerequisites

- An Apify API token stored in `APIFY_TOKEN`.
- Optional: Apify MCP Server URL `https://mcp.apify.com?tools=mellowbot/b2b-podcast-sponsor-audio-intel` or immutable Standby MCP endpoint `https://BAa78tZeq00qbqztu.apify.actor/mcp`.

## Workflow

1. Clarify the filter scope before triggering a paid run:
   - `categories`: `["B2B SaaS", "Tech & AI", "VC & Startups", "Marketing & Growth", "Finance & Earnings"]`
   - `extractionSources`: `["audio_whisper_llm", "show_notes_verified"]` (use `["audio_whisper_llm"]` to isolate spoken audio reads omitted from show notes)
   - `adPlacements`: `["pre-roll", "mid-roll", "post-roll", "show-notes"]`
   - `sponsorBrand` or `sponsorDomain`: track a specific advertiser across shows
   - `requireSponsorsOnly`: `true` (default for sponsor prospecting)
   - `requirePromoCode`: `true` to isolate tracked direct-response campaigns
   - `sincePublishedDate`: ISO date `YYYY-MM-DD` for incremental weekly monitoring
   - `maxResults`: bounded integer (default `25`)
2. Run via Apify API (`POST /v2/acts/mellowbot~b2b-podcast-sponsor-audio-intel/run-sync-get-dataset-items?maxTotalChargeUsd=0.30`) or call MCP tool `query_b2b_podcast_sponsors`.
3. Summarize unique sponsor brands alongside advertiser domains, show titles, ad placements, timestamps, and promo codes without duplicating episodes.

## Example Input (Bounded Preview)

```json
{
  "categories": ["B2B SaaS", "Tech & AI"],
  "extractionSources": ["audio_whisper_llm"],
  "adPlacements": ["mid-roll", "pre-roll"],
  "requireSponsorsOnly": true,
  "maxResults": 20
}
```

## Example MCP Tool Call

```json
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
```

## Compliance Notes

- Extracts public commercial sponsor reads and company tickers only; no listener or personal PII is collected.
- Standby HTTP `/query` responses stay under 200 KB before billing for safe ingestion into Clay and n8n workflows.
