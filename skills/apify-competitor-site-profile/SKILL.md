---
name: apify-competitor-site-profile
description: >-
  Sizes up a competitor's website from the outside: how much Google traffic it gets, which pages bring that traffic, which
  keywords it ranks for, how strong the domain is and who links to it. For total visits from all sources it uses the Similarweb
  Actor that Apify maintains. Gives one short profile, or a side-by-side table for several sites. Use when the user says "size up this competitor", "how much traffic does X get",
  "what are the top pages of X", "where does X get its traffic from", "who links to X", "compare our site with these
  competitors", or wants a quick SEO check of a site before a pitch, a partnership or an acquisition. Not for content plans
  from a keyword gap, volume lookups for a keyword list, or audits of the user's own pages. Top pages and keywords need a
  paid Apify plan.
author: Rowfeed
author_url: https://apify.com/rowfeed
metadata:
  category: seo
  keywords: "competitor analysis, website traffic checker, competitor traffic, top pages, organic keywords, domain authority, backlinks, referring domains, site comparison, seo due diligence"
---

# Competitor site profile

Answers "how big is this site, and what does it live on?" with up to five lookups and one page of findings.

Disclosure: the four `rowfeed/` Actors are built and sold by the skill author (Rowfeed). `tri_angle/fast-similarweb-scraper` is maintained by Apify, and Rowfeed earns nothing from it. You pay per result on Apify, without a subscription.

## Example prompts

- "How big is notion.so?"
- "Size up notion.so for me: traffic, top pages, authority and who links to them"
- "Compare our site acme-crm.com with pipedrive.com and close.com in the UK"
- "Which pages bring canva.com most of its Google traffic?"

Out of scope:

- "What should we write next to catch up with them?" Use `apify-seo-content-gap-plan`, which turns a keyword gap into a content plan.
- "Which AI answers mention us?" Use `apify-doesaiknow-seo-suite`.
- "Show me their real visitor numbers." Only the site owner has those. This skill returns estimates.

## Prerequisites

- Apify account ([sign up](https://apify.com)) on any paid plan. On the free plan, step A checks up to 100 domains once a month and step D one site a month (up to 100 links). Steps B and C return a row with `error: paid_plan_required`.
- `apify login`, or `APIFY_TOKEN` in the environment. Never ask the user to paste a token into the chat.

## Total visits or Google visits?

Two Actors answer "how much traffic does this site get?", and they measure different things. Tell the user which number they are getting, and offer the other one.

| | Total visits (step T) | Google visits (step A) |
|---|---|---|
| Actor | `tri_angle/fast-similarweb-scraper`, maintained by Apify | `rowfeed/website-traffic-checker` |
| What is counted | Visits from all sources: direct, search, referrals, social, mail | Visits from Google's unpaid results only, estimated from the keywords the site ranks for |
| Also gives | Global, country and category rank, top countries, traffic sources, time on site | Number of ranking keywords, authority score, linking domains, backlinks |
| Country | Whole world, with each top country's share | One country, or the whole world |
| Price for one site | about $0.003 | about $0.125 |
| Use it for | "How big is this site?", "Where do its visitors come from?" | "How strong is it on Google?", and as the total for steps B and C |

The two numbers come from different providers. Show them in separate columns, and do not subtract or divide one by the other to get "Google's share".

## Workflow

1. **Settle the scope.** Get the domains and one country. The traffic, page and keyword steps must use the same country, or the numbers cannot be compared. If the user names no country, use United States and say so.
2. **Drop the steps the question does not need.** "How big is X" and "how much traffic does X get" need step T only. "How much Google traffic does X get" needs step A only. A full profile uses T, A, B, C and D. "Who links to X" needs step D only.
3. **Estimate the cost** with the table below, tell the user, and get a yes before going above $1.
4. **Run the steps.** Steps T and A take all domains in one run. For step A that matters, because the $0.12 fee is per run of up to 1,000 domains, not per domain.
5. **Read the results** with the field names below and write the profile.

| Step | Question | Actor | Key input |
|---|---|---|---|
| T | How big is it, all traffic included? | `tri_angle/fast-similarweb-scraper` | `websites` |
| A | How big is it on Google, and how strong is the domain? | `rowfeed/website-traffic-checker` | `domains`, `location` (empty = worldwide) |
| B | Which pages bring the traffic? | `rowfeed/page-traffic-checker` | `domains`, `country`, `maxPages` |
| C | What does it rank for? | `rowfeed/competitor-keywords` | `domains`, `location`, `maxKeywordsPerDomain` |
| D | Who links to it? | `rowfeed/backlink-checker` | `targets`, `mode: "one_per_domain"`, `maxBacklinks` |

## Cost

List prices, checked 30 December 2026. Paid plans from Starter up get a small discount on the row prices of the `rowfeed/` Actors.

| Actor | Per run | Fixed fee before the first row | Per row | Lowest spending cap accepted |
|---|---|---|---|---|
| `tri_angle/fast-similarweb-scraper` | $0.0007 | none | $0.002 per website | none set |
| `rowfeed/website-traffic-checker` | $0.001 | $0.12 per run of up to 1,000 domains | $0.004 per domain | $0.20 |
| `rowfeed/page-traffic-checker` | $0.002 | $0.08 per domain and 1,000 pages | $0.002 per page | $0.15 |
| `rowfeed/competitor-keywords` | $0.001 | $0.02 per domain and 1,000 keywords | $0.002 per keyword, the summary row is free | $0.10 |
| `rowfeed/backlink-checker` | $0.001 | $0.04 per site and 1,000 links | $0.003 per link ($0.001 until 31 December 2026) | $0.50 |

**Worked example, one competitor:** T $0.003, A $0.125, B with 20 pages $0.122, C with 50 keywords $0.121, D with 100 links $0.341. Total about $0.71. Two more competitors add about $1.17, because the $0.12 fee in step A is paid once.

What makes a run expensive:

- `maxPages` defaults to 100 and `maxBacklinks` to 100, for every domain. Set both.
- `findCompetitors` in step C adds $0.085 per domain. Leave it off unless the user asks who the competitors are.
- The fixed fees are charged in steps A to D even when the site turns out to have no data.
- A cap below the last column is refused by Apify before the run starts. Limit the row counts instead.

## Commands

    apify actors call "tri_angle/fast-similarweb-scraper" \
      -i '{"websites":["pipedrive.com","close.com"]}' \
      --json --user-agent apify-awesome-skills/apify-competitor-site-profile 2>/dev/null

    apify actors call "rowfeed/website-traffic-checker" \
      -i '{"domains":["pipedrive.com","close.com"],"location":"United Kingdom"}' \
      --json --user-agent apify-awesome-skills/apify-competitor-site-profile 2>/dev/null

    apify actors call "rowfeed/page-traffic-checker" \
      -i '{"domains":["pipedrive.com"],"country":"United Kingdom","maxPages":20}' \
      --json --user-agent apify-awesome-skills/apify-competitor-site-profile 2>/dev/null

    apify actors call "rowfeed/competitor-keywords" \
      -i '{"domains":["pipedrive.com"],"location":"United Kingdom","maxKeywordsPerDomain":50}' \
      --json --user-agent apify-awesome-skills/apify-competitor-site-profile 2>/dev/null

    apify actors call "rowfeed/backlink-checker" \
      -i '{"targets":["pipedrive.com"],"mode":"one_per_domain","maxBacklinks":100}' \
      --json --user-agent apify-awesome-skills/apify-competitor-site-profile 2>/dev/null

    # Rows of a finished run
    apify datasets get-items DATASET_ID --format json \
      --user-agent apify-awesome-skills/apify-competitor-site-profile 2>/dev/null

    # Input schema, before using a field that is not shown here
    apify actors info "ACTOR_ID" --input --json \
      --user-agent apify-awesome-skills/apify-competitor-site-profile 2>/dev/null

Without the CLI, use the MCP server: `https://mcp.apify.com?tools=tri_angle/fast-similarweb-scraper,rowfeed/website-traffic-checker,rowfeed/page-traffic-checker,rowfeed/competitor-keywords,rowfeed/backlink-checker`.

## Reading the results

- **T, one row per website:** `name`, `estimatedMonthlyVisits` (the last three months, keyed by month), `engagements` (visits, bounce rate, pages per visit, time on site), `globalRank`, `countryRank`, `categoryRank`, `topCountries`, `trafficSources`, `snapshotDate`. Use the newest month and name it.
- **A, one row per domain:** `domain`, `organic_traffic` (estimated Google visits a month), `organic_keywords`, `paid_traffic`, `authority_score` (0-100), `referring_domains`, `backlinks`, `traffic_location`.
- **B, one row per page:** `page`, `position` (rank by traffic), `monthly_traffic`, `ranking_keywords`, `keywords_top_3`, `traffic_value_usd`, `keywords_lost`, `total_pages`.
- **C, two kinds of rows:** `row_type: "domain_summary"` has `ranked_keywords_total`, `estimated_monthly_traffic`, `keywords_top_3` and `keywords_top_10`. `row_type: "keyword"` has `keyword`, `position`, `url`, `search_volume`, `cpc_usd`, `keyword_difficulty`, `search_intent`, `estimated_traffic`. Split on `row_type` before counting or summing.
- **D, one row per linking domain:** `domain_from`, `url_from`, `url_to`, `anchor`, `dofollow`, `domain_from_rank` (0-1000), `spam_score`, `first_seen`, `live_check`. The total number of linking domains is in `referring_domains_total`.

Checks before writing:

- **How concentrated is the traffic?** Divide the `monthly_traffic` of the top 3 pages by `organic_traffic`, with A and B run for the same country. Never use the total visits from T here. A site that lives on three pages is easier to challenge than its total suggests.
- **How much is brand traffic?** Keywords in C that contain the company name are people who already know it. Report the rest separately.
- **Which scale?** `authority_score` runs to 100 and `domain_from_rank` to 1,000. Do not mix them, and do not call either one Moz DA.

## What to deliver

1. Two or three sentences on how big the site is and what it lives on.
2. A table with total visits, estimated Google visits, keywords, authority and linking domains, one row per site. Label the two traffic columns with those names.
3. The top pages and the strongest non-brand keywords.
4. The strongest `dofollow` links, leaving out rows with a high `spam_score`.
5. A line saying that both traffic figures are estimates: total visits from Similarweb for the month in `snapshotDate`, and Google visits from rankings, with the country and the `checked_at` date. Add dataset links and what the runs cost.

## When something goes wrong

| What you see | What it means | What to do |
|---|---|---|
| The run is refused before it starts, with a message about the maximum charge | The cap is below the minimum in the cost table | Raise the cap and limit the rows instead |
| A row with `error: paid_plan_required` | The account is on the free Apify plan | Tell the user. A new attempt gives the same answer |
| A row with another `error` | That item failed and was not charged | Follow `errorMessage`, for example an unknown country or an invalid domain |
| A row with `note` and no traffic | The site is too small to have data in that country | Try `location` empty in step A, and report "too small to measure" rather than zero |
| Zeros or empty fields from step T | Similarweb publishes nothing for that site. The row is still charged | Report "no Similarweb data" rather than zero visits, and use step A |
| Fewer rows than asked for | The spending cap ran out, or the site has no more | Read the run's status message |
