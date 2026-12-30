# Actor index, apify-startups-funding-contacts

Routing table for the two Actors chained by this skill. Both are authored and maintained by Shashwat Bindal (`shashwatbindal`; see Disclosure in `SKILL.md`). Prices below are live Apify Store Free-tier list prices at the time of writing; confirm live rates before large batches with:

```bash
apify actors info "shashwatbindal/sec-startup-funding-leads" --json \
  --user-agent apify-awesome-skills/apify-startups-funding-contacts 2>/dev/null
```

| Stage | User intent | Actor ID | Tier | Pay-per-event pricing & caps |
|-------|-------------|----------|------|------------------------------|
| 1. Discover Form C offerings & Form D raises | Pull recent US SEC EDGAR Form D (Reg D private placements with `amountSoldUsd` raises) and Form C (Reg CF open crowdfunding offerings currently raising now) filings, filter out pooled investment funds and real-estate SPVs, and rank operating startups by `leadScore` | `shashwatbindal/sec-startup-funding-leads` | community | `filing-extracted`: `$0.00195` Free / `$0.001755` Bronze / `$0.00156` Silver / `$0.001365` Gold. `$0` start fee. `$0` on filtered funds/SPVs. `maxResults`: `0`–`2000` (default `50`; Free tier capped at `500`/run). `daysBack`: `1`–`365`. |
| 2. Enrich contacts & verify DNS MX | Read an upstream `datasetId` (`resourceType: "dataset"`, `resourcePermissions: ["READ"]`), `domains[]`, `startUrls[]`, `people[]`, or `emails[]` to extract ranked `bestEmail`, `peopleFound[]`, E.164 `phones[]`, `techStack[]`, and live DNS MX/SPF/DMARC `mxGrade` | `shashwatbindal/b2b-website-contact-email-verifier` | community | `domain-enriched`: `$0.00075` Free / `$0.000675` Bronze / `$0.0006` Silver / `$0.000525` Gold. `$0` start fee. `$0` on unreachable domains or `unknown_smtp_blocked`. `maxResults`: `0`–`5000` (default `50`; Free tier capped at `500`/run). `maxPagesPerDomain`: `1`–`10`. |

## Store links

- `shashwatbindal/sec-startup-funding-leads`: <https://apify.com/shashwatbindal/sec-startup-funding-leads>
- `shashwatbindal/b2b-website-contact-email-verifier`: <https://apify.com/shashwatbindal/b2b-website-contact-email-verifier>

## Fetching live input schemas

```bash
apify actors info "shashwatbindal/sec-startup-funding-leads" --input \
  --user-agent apify-awesome-skills/apify-startups-funding-contacts 2>/dev/null
```

```bash
apify actors info "shashwatbindal/b2b-website-contact-email-verifier" --input \
  --user-agent apify-awesome-skills/apify-startups-funding-contacts 2>/dev/null
```
