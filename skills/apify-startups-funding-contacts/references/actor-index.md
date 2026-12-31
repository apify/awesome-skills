# Actor index, apify-startups-funding-contacts

Routing table for the Actors routed by this skill. The two `shashwatbindal/*` Actors are authored and maintained by Shashwat Bindal (see Disclosure in `SKILL.md`), and `vdrmota/contact-info-scraper` is maintained by Apify as a Step 2 alternative. Prices below are live Apify Store Free-tier list prices at the time of writing; confirm live rates before large batches with:

```bash
apify actors info "shashwatbindal/sec-startup-funding-leads" --json \
  --user-agent apify-awesome-skills/apify-startups-funding-contacts 2>/dev/null
```

| Stage | User intent | Actor ID | Tier | Pay-per-event pricing & caps |
|-------|-------------|----------|------|------------------------------|
| 1. Discover Form C offerings & Form D raises | Pull recent US SEC EDGAR Form D (Reg D private placements with `amountSoldUsd` raises) and Form C (Reg CF open crowdfunding offerings currently raising now) filings, filter out pooled investment funds and real-estate SPVs, and rank operating startups by `leadScore` | `shashwatbindal/sec-startup-funding-leads` | community | `filing-extracted`: `$0.00195` Free / `$0.001755` Bronze / `$0.00156` Silver / `$0.001365` Gold. `$0` start fee. `$0` on filtered funds/SPVs. `maxResults`: `0`–`2000` (default `50`; Free tier capped at `500`/run). `daysBack`: `1`–`365`. |
| 2 (default). Enrich contacts & verify DNS MX | Read an upstream `datasetId` (`resourceType: "dataset"`, `resourcePermissions: ["READ"]`), `domains[]`, `startUrls[]`, `people[]`, or `emails[]` to extract ranked `bestEmail`, `peopleFound[]`, E.164 `phones[]`, `techStack[]`, and live DNS MX/SPF/DMARC `mxGrade` | `shashwatbindal/b2b-website-contact-email-verifier` | community | `domain-enriched`: `$0.00075` Free / `$0.000675` Bronze / `$0.0006` Silver / `$0.000525` Gold. `$0` start fee. `$0` on unreachable domains or `unknown_smtp_blocked`. `maxResults`: `0`–`5000` (default `50`; Free tier capped at `500`/run). `maxPagesPerDomain`: `1`–`10`. |
| 2 (Apify alternative). Deep-crawl URL list for contacts & socials | Crawl a manual list of startup URLs (`startUrls[]`) across multiple pages (`maxDepth`, `maxRequests`, `sameDomain`) to extract emails, phone numbers, and social links (LinkedIn, X/Twitter, Facebook, Instagram, Threads, Telegram) without DNS MX grading | `vdrmota/contact-info-scraper` | apify | `pages-scraped`: `$0.002` Free/Bronze / `$0.0015` Silver / `$0.00105` Gold; `actor-start-gb`: `$0.001`/GB. Smallest `maxTotalChargeUsd` cap: `$0.50`. Optional add-ons (`lead-scraped`, `social-profile-scraped`, `lead-email-verified`) and extras (`useBrowser`, residential proxy) billed separately. |

## Choosing a Step 2 Actor

- **Use `shashwatbindal/b2b-website-contact-email-verifier` (default)** when chaining directly from Step 1's SEC dataset via `datasetId`, verifying live MX mail servers and SPF/DMARC deliverability grades (`A`/`B`/`C`/`F`), or running small batches with zero start fee (`$0.00075`/domain).
- **Use `vdrmota/contact-info-scraper` (Apify-maintained alternative)** when you already have a manual list of URLs (`startUrls`) and want multi-page deep crawling for broad social links (LinkedIn, X/Twitter, Instagram, Facebook) and phone numbers without MX deliverability grading (pay-per-event, smallest `maxTotalChargeUsd` cap `$0.50`).

## Store links

- `shashwatbindal/sec-startup-funding-leads`: <https://apify.com/shashwatbindal/sec-startup-funding-leads>
- `shashwatbindal/b2b-website-contact-email-verifier`: <https://apify.com/shashwatbindal/b2b-website-contact-email-verifier>
- `vdrmota/contact-info-scraper`: <https://apify.com/vdrmota/contact-info-scraper>

## Fetching live input schemas

```bash
apify actors info "shashwatbindal/sec-startup-funding-leads" --input \
  --user-agent apify-awesome-skills/apify-startups-funding-contacts 2>/dev/null
```

```bash
apify actors info "shashwatbindal/b2b-website-contact-email-verifier" --input \
  --user-agent apify-awesome-skills/apify-startups-funding-contacts 2>/dev/null
```

```bash
apify actors info "vdrmota/contact-info-scraper" --input \
  --user-agent apify-awesome-skills/apify-startups-funding-contacts 2>/dev/null
```
