---
name: apify-web-to-markdown
description: Turn a public web page into LLM-ready Markdown with the hiddenstrip/web-to-markdown Apify Actor. Common hidden text is removed and listed. Use when the user wants a URL as Markdown, page text for an LLM, or a JavaScript-rendered public page as Markdown. $0.0015 per page; JS mode is $0.004 per page and needs the run started at 2048 MB (callOptions.memory: 2048). Failed pages are free.
author: HiddenStrip
author_url: https://apify.com/hiddenstrip/web-to-markdown
metadata:
  category: data-extraction
  keywords: "web to markdown, url to markdown, page to markdown, hidden text, apify, llm markdown, javascript page"
---
# Web to Markdown

Turn a public page into LLM-ready Markdown with the HiddenStrip Actor on the Apify Store. Common hidden text is removed and listed.

The routed Actor, [hiddenstrip/web-to-markdown](https://apify.com/hiddenstrip/web-to-markdown), is built by the author of this skill.

## Example prompts

Prompts this skill handles:

- "Convert this URL to Markdown for my LLM"
- "Read this public page and return Markdown, with hidden text listed"
- "Fetch this JavaScript-heavy public page as Markdown"

Out of scope (the boundary):

- "Bypass a login, captcha, or bot wall" — this Actor does not do that; use a tool meant for authenticated sessions, or ask the user for a public URL.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Workflow

1. Confirm the user has a public page URL. Refuse logins, captchas, and bot-protection bypass.
2. For a normal static page, call `hiddenstrip/web-to-markdown` with the URL. Price is $0.0015 per page, plus a start fee of $0.00005 per GB (minimum one). Failed pages are free.
3. If the page needs JavaScript, set JS mode and start the run at 2048 MB (`callOptions.memory: 2048`). JS mode is $0.004 per page. The default 512 MB memory refuses JS mode.
4. Return the Markdown and the list of removed hidden text. Link the Apify run or dataset if one exists.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Public page to Markdown; hidden text removed and listed | `hiddenstrip/web-to-markdown` | community | Static pages at $0.0015; JS mode at $0.004 with 2048 MB memory |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Calling Actors — choose your interface

### Option A: Apify CLI (recommended for portability)

    apify actors call "hiddenstrip/web-to-markdown" -i '{"urls":["https://example.com/"]}' \
      --json \
      --user-agent apify-awesome-skills/apify-web-to-markdown \
      2>/dev/null

For JS mode, start the run at 2048 MB and set the Actor's JS-mode input (the Store field is `renderJs`). Do not call JS mode at the 512 MB default.

Other useful commands:

    apify actors info "hiddenstrip/web-to-markdown" --input --json \
      --user-agent apify-awesome-skills/apify-web-to-markdown 2>/dev/null

    apify datasets get-items DATASET_ID --format json \
      --user-agent apify-awesome-skills/apify-web-to-markdown 2>/dev/null

### Option B: Apify MCP connector

Hosted MCP server at <https://mcp.apify.com>. Pass `tools=hiddenstrip/web-to-markdown`. Documented at <https://docs.apify.com/platform/integrations/mcp>.

### Option C: MCP client of your choice (e.g. `mcpc`)

Standalone CLI client. See <https://github.com/apify/mcpc>.

## Troubleshooting

- JS mode is refused at the default 512 MB memory → restart the run with `callOptions.memory: 2048`.
- The page needs JavaScript and JS mode was off → retry with JS mode and 2048 MB; do not treat that as a hidden-text result.
- 403 / robots / login or captcha errors → stop; this Actor does not bypass those.
- For cost, confirm with the user before a large batch. There is a start fee of $0.00005 per GB, minimum one (one at 512 MB, two at 2048 MB).
