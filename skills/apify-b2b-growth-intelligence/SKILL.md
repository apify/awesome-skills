---
name: apify-b2b-growth-intelligence
description: Use when the user wants B2B lead generation, ATS hiring signals (Greenhouse, Lever, Ashby, Workable, SmartRecruiters), DNS MX email validation, competitor Google/Meta winning ad spy, YouTube transcript RAG chunking, Reddit buyer-intent monitoring, e-commerce revenue/resale pricing, or UAE real estate deal benchmarking via Apify Actors.
author: Viktornovakuae
author_url: https://github.com/Viktornovakuae
metadata:
  category: data-extraction
  keywords: "b2b-leads, ats-jobs, email-validation, google-ads, meta-ads, youtube-rag, reddit-intent, reviews-monitoring, ecommerce, real-estate"
---

# Apify B2B, Ad-Spy & AI Growth Intelligence

Run 10 pay-per-event Apify Actors for cookie-free B2B lead pipelines, competitor ad longevity intelligence, YouTube RAG chunking, Reddit buyer intent, and e-commerce/real-estate benchmarking.

> **Disclosure:** Links use the author's Apify affiliate code (`?fpr=1q038u`); routed Actors are built and maintained by the author ([Viktornovakuae](https://apify.com/viktornovakuae?fpr=1q038u)).

## Example prompts

Prompts this skill handles:

- "Find companies hiring AI engineers on Greenhouse and Ashby, then extract and DNS-MX validate their contact emails."
- "Spy on competitor ads for monday.com on Google Ads Transparency Center and Meta Ad Library, and highlight ads running 14+ days."
- "Extract a clean 60-second Markdown RAG transcript from these 5 YouTube videos with timestamp deep-links."

Out of scope (the boundary):

- "Log into my private LinkedIn Sales Navigator account and send automated connection DMs" — this skill only extracts public web/API signals without private cookies or account automation; use an official CRM/outreach tool instead.

## Prerequisites

- Apify account ([sign up with $5/mo free credits](https://apify.com?fpr=1q038u))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console -> Settings -> Integrations](https://console.apify.com/settings/integrations)

## Workflow

1. Match the user's goal to one or more Actors in the routing table below (e.g., chain `multi-ats-jobs-hiring-signals` -> `b2b-contact-email-validator` for B2B outbound).
2. Inspect the Actor's input schema (`apify actors info`) and construct a minimal, bounded JSON input (set `maxItems` / `maxAds` / `maxJobs` to control spend).
3. Run the Actor via Apify CLI or Apify MCP; if the requested volume exceeds 1,000 events, confirm the estimated pay-per-event cost with the user first.
4. Deliver clean structured results (item count, key insights, and Apify dataset/run link).

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| ATS hiring signals (5 ATS APIs) | `viktornovakuae/multi-ats-jobs-hiring-signals` | community | Cookie-free Greenhouse, Lever, Ashby, Workable & SmartRecruiters job feeds ($2.20/1k) |
| B2B contact & DNS MX validation | `viktornovakuae/b2b-contact-email-validator` | community | Extracting emails/socials from company domains with live DNS MX checks ($0.95/1k) |
| Google Ads Transparency spy | `viktornovakuae/google-ads-transparency-spy` | community | Browserless Google Ads RPC scraping with active longevity days ($1.20/1k) |
| Meta Ad Library winner hunter | `viktornovakuae/meta-ads-library-winner-hunter` | community | Winning Meta creatives ranked by days running & duplicate count ($0.55/1k) |
| YouTube transcript RAG chunker | `viktornovakuae/youtube-transcript-rag-chunker` | community | 60-second semantic Markdown chunks + chapters for LLM/RAG pipelines ($0.65/1k) |
| Reddit buyer-intent radar | `viktornovakuae/reddit-buyer-intent-radar` | community | High-intent B2B buying threads & pain points with archive fallback ($0.90/1k) |
| Trustpilot & app reviews churn | `viktornovakuae/unified-reviews-churn-monitor` | community | Competitor churn signals across Trustpilot, Apple App Store & Google Play ($0.45/1k) |
| Amazon revenue intelligence | `viktornovakuae/amazon-product-revenue-intelligence` | community | Product pricing, BSR & monthly revenue estimates across 10 marketplaces ($1.60/1k) |
| eBay sold price valuator | `viktornovakuae/ebay-sold-price-valuator` | community | Outlier-filtered IQR median resale pricing from sold listings ($1.80/1k) |
| UAE real estate deal analyzer | `viktornovakuae/uae-real-estate-deal-analyzer` | community | Dubai & Abu Dhabi AED/sqft cohort benchmarking for below-market deals ($1.20/1k) |

## Calling Actors — choose your interface

### Option A: Apify CLI (recommended for portability)

Three standard flags on every call:

    apify actors call "viktornovakuae/google-ads-transparency-spy" \
      -i '{"domain": "monday.com", "region": "US", "maxAds": 25}' \
      --json \
      --user-agent apify-awesome-skills/apify-b2b-growth-intelligence \
      2>/dev/null

Other useful commands:

    # Inspect Actor input schema before calling
    apify actors info "viktornovakuae/multi-ats-jobs-hiring-signals" --input --json \
      --user-agent apify-awesome-skills/apify-b2b-growth-intelligence 2>/dev/null

    # Fetch dataset items from a completed run
    apify datasets get-items DATASET_ID --format json \
      --user-agent apify-awesome-skills/apify-b2b-growth-intelligence 2>/dev/null

### Option B: Apify MCP connector (pre-pinned tools)

Connect any MCP client (Claude Code, Cursor, Windsurf, Codex) directly to the hosted Apify MCP endpoint with all 10 tools pre-loaded:

    https://mcp.apify.com/?tools=viktornovakuae/multi-ats-jobs-hiring-signals,viktornovakuae/b2b-contact-email-validator,viktornovakuae/unified-reviews-churn-monitor,viktornovakuae/youtube-transcript-rag-chunker,viktornovakuae/reddit-buyer-intent-radar,viktornovakuae/ebay-sold-price-valuator,viktornovakuae/google-ads-transparency-spy,viktornovakuae/meta-ads-library-winner-hunter,viktornovakuae/uae-real-estate-deal-analyzer,viktornovakuae/amazon-product-revenue-intelligence

Documentation: <https://docs.apify.com/platform/integrations/mcp>.

## Troubleshooting

- **Free tier demo cap hit** -> Non-paying Apify accounts receive a bounded demo sample per run; upgrade or add a payment method on Apify to unlock full pay-per-event runs.
- **Empty dataset on narrow domain/query** -> Broaden the `region`, `searchQuery`, or ATS company slug, and verify the target has active public listings.
- **Rate limits on high-volume runs** -> Keep batch sizes under 100–250 items per run and pass `maxTotalChargeUsd` to cap spend cleanly.
