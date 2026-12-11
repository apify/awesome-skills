---
name: apify-ai-web-markdown-lead-extractor
description: Turn one public HTTPS page into markdown, with optional contact, pricing, and tech signals. Use when the user gives a page URL and wants markdown or leads from that page.
author: epistemedeus
author_url: https://github.com/epistemedeus
metadata:
  category: data-extraction
  keywords: "markdown, web page, leads, contacts, pricing, tech signals"
---

# AI Website Markdown and Lead Extractor

Call the public Apify Actor `epistemedeus/ai-web-markdown-lead-extractor` for one or more public HTTPS pages. A saved HTTP 200-299 page costs $0.0015. Failed, blocked, and invalid URLs cost $0, an empty run costs $0, and there is no start fee. The author of this skill publishes the Actor. Store links below have no affiliate parameter.

Store page: https://apify.com/epistemedeus/ai-web-markdown-lead-extractor

**CLI rules:** Every `apify` command in this skill passes `--user-agent apify-awesome-skills/apify-ai-web-markdown-lead-extractor`, `--json` (except a schema fetch with `--input`), and `2>/dev/null`.

## Prerequisites

- Apify CLI (`npm install -g apify-cli`)
- Auth via `apify login` or `APIFY_TOKEN`

## Scope

Use this skill only for public HTTPS pages. Do not send private-network hosts, credentialed pages, or non-HTTPS URLs. The Actor rejects those with `https_required`, `private_host`, or `invalid_url`.

Required input is `urls`: an array of 1 to 500 public HTTPS URLs. Optional fields, all defaulting as noted:

| Field | Default |
| --- | --- |
| `extractContacts` | true |
| `extractPricing` | true |
| `extractTechSignals` | true |
| `maxConcurrency` | 5 (integer 1-10) |

## Workflow

### 1. Read the Actor

```bash
apify actors info "epistemedeus/ai-web-markdown-lead-extractor" \
  --user-agent apify-awesome-skills/apify-ai-web-markdown-lead-extractor \
  --json \
  2>/dev/null
```

Schema only (this form is not JSON):

```bash
apify actors info "epistemedeus/ai-web-markdown-lead-extractor" --input \
  --user-agent apify-awesome-skills/apify-ai-web-markdown-lead-extractor \
  2>/dev/null
```

### 2. Run one page

```bash
apify actors call "epistemedeus/ai-web-markdown-lead-extractor" \
  -i '{"urls":["https://example.com"],"extractContacts":true,"extractPricing":true,"extractTechSignals":true,"maxConcurrency":1}' \
  --user-agent apify-awesome-skills/apify-ai-web-markdown-lead-extractor \
  --json \
  2>/dev/null
```

Tell the user the price before a large `urls` list. Use the run's `defaultDatasetId` when status is `SUCCEEDED`.

### 3. Read the dataset

```bash
apify datasets get-items DATASET_ID --limit 5 \
  --user-agent apify-awesome-skills/apify-ai-web-markdown-lead-extractor \
  --format json \
  2>/dev/null
```

## Gotchas

- Do not add a JSON output flag to the schema command in step 1. That flag returns the whole Actor object instead of the input schema.
- Keep `urls` on public HTTPS only. A failed URL does not add a saved-page charge.
- `maxConcurrency` above 10 is outside the schema.
