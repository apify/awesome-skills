# Actor index: apify-new-business-registrations

Read this after `SKILL.md` when you need to pick a source or know which fields a source really fills.

## Actors

| Platform | User intent | Actor ID | Tier | Notes |
|----------|-------------|----------|------|-------|
| US state and city open-data portals | List businesses registered or first licensed in a window | `plain_rows/us-business-registry` | community | Paid, built by the skill author. $0.004 per record returned. `mode: "newRegistrations"`, `states`, `daysBack` or `registeredSince`/`registeredUntil`, `cityContains`, `entityTypeContains`, `activeOnly`, `maxItems` |
| Same | Check a company by name or register ID | `plain_rows/us-business-registry` | community | `mode: "search"`, `searchTerms`, `matchType` (`contains`, `startsWith`, `exact`), `entityIds` (`CO:20031299565`), `maxResultsPerQuery` (default 25, max 5000). Florida is skipped in this mode |
| Company websites | Email, phone, address, social links a company publishes | `plain_rows/website-contact-details` | community | Paid, built by the skill author. $0.001 per website with an email or phone found; other outcomes free. `websites`, `maxPagesPerWebsite` (1 to 15, default 4), `roleAddressesOnly`, `includeNamedPeople`, `checkMailServers`, `defaultCountry`, `datasetId` + `datasetUrlField` |
| Google Maps | Find the website of a named business at a known address | `compass/crawler-google-places` | community | Not the author's. Optional bridge for Step 5 only. `searchStringsArray`, `locationQuery`, `maxCrawledPlacesPerSearch`. Fetch its schema and pricing before use |

`datasetId` on `plain_rows/website-contact-details` cannot be pointed at a `plain_rows/us-business-registry` dataset to chain the two: registry rows have no website field. Pass `websites` explicitly.

## Sources and what each one fills

Counts are rows with the field present, from local runs on 2026-12-15 with `daysBack: 14` (20 rows per source unless a different n is given). Fields not listed for a source were empty on every row. Every row from every source has `source`, `sourceName`, `state`, `entityId`, `name`, `entityType`, `formationDate`, `sourceDataset`, `retrievedAt`.

| Code | Source | Address fields | Also filled | Empty | Newest record seen |
|---|---|---|---|---|---|
| `CO` | Colorado registry | principal 20/20, mailing 3/20 | `status`, `isActive`, `jurisdiction`, `agentName` + agent address 20/20 | industry, phone | 2026-12-15 |
| `CT` | Connecticut registry | principal 20/20 | `status`, `isActive`, `naicsCode` 20/20, agent 20/20 | industry text, phone | 2026-12-14 |
| `FL` | Florida daily new filings | principal 20/20, mailing 20/20 | `status`, `isActive`, `jurisdiction` | agent (0/20 in this sample), industry, phone | 2026-12-15 |
| `NY` | New York registry | **mailing only** 20/20 (service-of-process address) | `county` 20/20, `status`, agent 11/20 | principal address, industry, phone | 2026-12-14 |
| `OR` | Oregon registry | principal 20/20, mailing 16/20 | `detailsUrl` 20/20, agent 16/20, `status` | industry, phone | 2026-12-15 |
| `PA` | Pennsylvania registry | principal 20/20 | `county` 20/20 | **`status` and `isActive`**, agent, industry, phone | 2026-12-01 |
| `TX` | Texas franchise-tax register | **mailing only** 20/20 | `status`, `isActive`, `naicsCode` 1/20 | principal address, agent, industry text, phone | 2026-12-15 |
| `CHI` | Chicago business licences | principal 20/20 | `legalName`, `industry` (business activity), `county`, `status` | phone, NAICS | 2026-12-14 |
| `NYC` | New York City licences (n=30, `daysBack: 60`) | principal 30/30 | `legalName`, `industry`, **`phone` 29/30**, `county` 29/30 | NAICS | 2026-11-20 |
| `LA` | Los Angeles registrations | principal 20/20, mailing 9/20 | `legalName`, `industry`, `naicsCode` 20/20 | phone | 2026-12-15 |
| `SEA` | Seattle licences (n=46, `daysBack: 7`) | principal 46/46 | `legalName`, `industry`, `naicsCode`, **`phone` 46/46** | county | 2026-12-15 |
| `NOLA` | New Orleans occupational licences (n=8) | principal 8/8, mailing 8/8 | `legalName`, `industry`, **`phone` 8/8** | NAICS | 2026-12-07 |
| `BTR` | Baton Rouge parish registrations | principal 20/20, mailing 20/20 | `legalName`, `industry` 18/20, `naicsCode` 18/20 | phone | 2026-12-15 |
| `NFK` | Norfolk, Virginia licences | principal 20/20 | `industry` 20/20, `county` | `legalName`, phone, NAICS | 2026-12-15 |
| `EVT` | Everett, Washington licences | principal 20/20 | `legalName`, `naicsCode` 20/20 | industry text, phone | 2026-12-11 |

How `entityType` reads per source, which is what `entityTypeContains` matches against:

- State registries: the legal form in the state's wording. Seen: `Domestic Limited Liability Company`, `Domestic Profit Corporation`, `Domestic Nonprofit Corporation` (CO); `LLC` (CT); `DOMESTIC LIMITED LIABILITY COMPANY`, `DOMESTIC BUSINESS CORPORATION` (NY, OR); `Texas Limited Liability Company`, `Foreign Profit Corporation` (TX); `Florida Limited Liability Company`, `Florida Profit Corporation` (FL). Oregon also lists `ASSUMED BUSINESS NAME` (a trading name, not a new company: 4 of 20 rows).
- Chicago: the licence name, for example `Limited Business License`, `Retail Food Establishment`, `Regulated Business License`, `Consumption on Premises - Incidental Activity`. Filter by trade here, or post-filter on `industry`.
- Seattle and Baton Rouge: ownership type (`LLC - Single Member`, `LLC - Multi Member`, `Corporation`, `LLC`).
- New York City, Los Angeles, New Orleans, Norfolk, Everett: one fixed label per source (`Licensed business premises`, `Registered business location`, `Occupational licence`, `Business licence`, `City business licence`). `entityTypeContains` cannot narrow these; filter the returned rows on `industry` or `naicsCode` instead.

## How to extend

1. Search for candidates: `apify actors search "KEYWORDS" --json --limit 20 --user-agent apify-awesome-skills/apify-new-business-registrations 2>/dev/null`
2. Fetch the input schema: `apify actors info "ACTOR_ID" --input --user-agent apify-awesome-skills/apify-new-business-registrations 2>/dev/null`
3. Add a row to the Actors table with the user intent that should trigger it, and say who built it.
