---
name: apify-b2b-company-lists
description: "Build B2B company lists and firmographic cards with three Apify Actors by the same author: filter 115M+ companies by country, industry, HQ city, founding year, headcount and last funding round with a free count first (b2bsearch/company-database-search), turn a list of website domains into company cards (b2bsearch/domain-to-company), and find lookalikes of seed customers by industry, country and size (b2bsearch/lookalike-company-finder). Use when the user says build a target account list, find SaaS companies in Germany with 50-200 employees, list companies that raised a seed round this year, enrich these domains with headcount and industry, find companies like our best customers, or size a market before buying. Company records only, no people, emails or phone numbers. All three routed Actors are built by this skill's author (see Disclosure)."
author: b2bsearch
author_url: https://apify.com/b2bsearch
license: MIT
metadata:
  category: data-extraction
  keywords: "company-search, firmographics, target-accounts, account-list, abm, b2b, funding, startups, lookalike-companies, domain-enrichment, crm-enrichment, market-sizing, headcount, industry"
---

# B2B company lists

Count a company segment for free, then pull the rows, enrich a domain list with company cards, or grow a seed list with lookalikes

**Disclosure:** the three routed Actors (`b2bsearch/company-database-search`, `b2bsearch/domain-to-company`, `b2bsearch/lookalike-company-finder`) are built and published by the author of this skill and charge per row found. No affiliate or referral parameters are used on any link. Carry this disclosure into anything the skill generates

## Example prompts

Prompts this skill handles:

- "How many fintech companies in the UK and Ireland have 50 to 500 employees? Then give me the first 200"
- "List US B2B SaaS companies that raised a seed or Series A round since January, with domain, headcount and round size"
- "Here are 40 domains from our CRM: add industry, headcount, country and founding year"
- "Find 25 companies like linear.app and vercel.com in the same size band"

Out of scope (the boundary):

- "Find the CEO's email at these companies": this skill returns company records only. Use a people or email-finder skill for that step

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Workflow

1. Pick the Actor from the routing table: filters → company-database-search, a domain list → domain-to-company, seed customers → lookalike-company-finder
2. Fetch the input schema before building the input, the fields below can grow:

       apify actors info "b2bsearch/company-database-search" --input --json \
         --user-agent apify-awesome-skills/apify-b2b-company-lists 2>/dev/null

3. For a filter search, always count first with `"previewOnly": true`. It returns one row with the number of matching companies in `_total` and costs nothing. Show the count and the cost estimate (count × price per row) before the paid run
4. Run with `previewOnly` off and `maxResults` set to what the user asked for, then read the dataset
5. Deliver: row count, the columns, what was skipped and why (rows with `_status` other than `found` carry an `_error` or `_note` sentence and are free), and the dataset link

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Companies by country, industry, HQ city, founding year, headcount, funding | `b2bsearch/company-database-search` | community | Target account lists, market sizing with a free count |
| Company cards for domains the user already has | `b2bsearch/domain-to-company` | community | CRM and sign-up list enrichment |
| Companies similar to seed domains | `b2bsearch/lookalike-company-finder` | community | "More customers like these" |

## Calling the Actors

### Count, then list (company-database-search)

    apify actors call "b2bsearch/company-database-search" \
      -i '{"countries":["gb","ie"],"industries":["Financial Services"],"employeesMin":50,"employeesMax":500,"previewOnly":true}' \
      --json \
      --user-agent apify-awesome-skills/apify-b2b-company-lists \
      2>/dev/null

    apify actors call "b2bsearch/company-database-search" \
      -i '{"countries":["gb","ie"],"industries":["Financial Services"],"employeesMin":50,"employeesMax":500,"maxResults":200}' \
      --json \
      --user-agent apify-awesome-skills/apify-b2b-company-lists \
      2>/dev/null

    apify datasets get-items DATASET_ID --format json \
      --user-agent apify-awesome-skills/apify-b2b-company-lists 2>/dev/null

Filters:

- `countries`, `countryGroups`, `excludeCountries`: ISO codes
- `industries`: names or taxonomy ids; a sector covers everything under it. An unknown name fails before anything is charged, and the error names the closest match
- `hqLocations`: free-text match on the HQ address ("Berlin", "Texas")
- `employeesMin` / `employeesMax`. Companies with no recorded headcount are left out unless `includeCompaniesWithoutHeadcount: true`
- `foundedFrom` / `foundedTo`
- Funding: `hasFunding`, `fundingRounds` (the LAST recorded round: `seed` means "has not raised past seed"), `fundedAfter` / `fundedBefore` (`YYYY-MM-DD`), `fundingAmountMin` / `fundingAmountMax` in USD
- `companyDomains`: fetch specific companies
- `maxResults`: default 500, up to 50,000; rows come largest first

Row fields: `name`, `domain`, `website`, `linkedinUrl`, `countryCode`, `employeeCount`, `industry`, `founded`, `hqLocality`, `hqRegion`, `description`, `lastRoundType`, `lastRoundDate`, `lastRoundAmountUsd`

### Company cards for known domains (domain-to-company)

    apify actors call "b2bsearch/domain-to-company" \
      -i '{"domains":["stripe.com","linear.app"]}' \
      --json \
      --user-agent apify-awesome-skills/apify-b2b-company-lists \
      2>/dev/null

`domains` takes bare domains or any URL on the site, up to 1,000 a run. One row per domain: `companyName`, `linkedinUrl`, `employeeCount`, `employeeRange`, `industry`, `country`, `hqLocality`, `hqRegion`, `founded`, `description`, `hasFunding`, `lastRoundType`, `lastRoundDate`, `lastRoundAmountUsd`. A domain that matches nothing is a free `not_found` row

### Lookalikes (lookalike-company-finder)

    apify actors call "b2bsearch/lookalike-company-finder" \
      -i '{"seedDomains":["linear.app","vercel.com"],"maxPerSeed":25,"sameCountry":true,"sameSize":true}' \
      --json \
      --user-agent apify-awesome-skills/apify-b2b-company-lists \
      2>/dev/null

`seedDomains` up to 50, `maxPerSeed` default 25 (up to 500). `sameCountry` and `sameSize` are on by default; pass `countries` to look elsewhere. Each row names its `seed` and `matchedOn` (which of industry, country and size band it matched)

### Other interfaces

The same Actors work through the [Apify MCP connector](https://mcp.apify.com) (`https://mcp.apify.com/?tools=b2bsearch/company-database-search,b2bsearch/domain-to-company,b2bsearch/lookalike-company-finder`) or [mcpc](https://github.com/apify/mcpc)

## Cost

Pay per row found; misses, counts and note rows are free. Prices per 1,000 rows by Apify plan:

| Actor | Free and Starter | Scale | Business and up |
|-------|------------------|-------|-----------------|
| company-database-search | $2 | $1.75 | $1.50 |
| domain-to-company | $6.50 | $5.50 | $4.40 |
| lookalike-company-finder | $1.50 | $1.35 | $1.20 |

On the Free Apify plan a company search run delivers up to 100 rows and 500 rows a month per account. Set `maxResults` to the number the user needs: it is the cost cap of a run. Prices change: check the Actor's Pricing tab before quoting a total

## Troubleshooting

- The count is far smaller than expected → a filter the database cannot apply comes back as a free `_note` row; read it, then drop or widen that filter
- An industry name fails the run → the error names the closest valid industry; use that name and rerun (nothing was charged)
- Fewer rows than `maxResults` on the Free plan → the 100-per-run cap; the run log names it
- Headcount filters return few companies → add `includeCompaniesWithoutHeadcount: true` only if the user accepts companies with an unknown size
- `fundingRounds: ["seed"]` misses a company that raised seed last year and Series A this year → the filter reads the last round only; say so when the user asks "companies that raised a seed"
