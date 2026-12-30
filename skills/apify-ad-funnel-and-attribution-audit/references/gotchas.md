# Cost Guardrails & Troubleshooting Gotchas

## Cost Guardrails

1. **Always separate qualification from deep creative audits**:
   - Do not run `resultType: "ads"` across 200 prospect domains just to see who advertises. Run `resultType: "advertisers"` first to filter down to `hasActiveGoogleAds: true` or `hasActiveLinkedInAds: true`, then run `resultType: "ads"` only on top-priority targets.
2. **Isolate `monitorStoreName` per watchlist**:
   - When using Watch Mode (`onlyNewAds: true`), assign a unique `monitorStoreName` per client or competitor group (for example `"acme-gads-watch"`). Sharing the default store name across unrelated runs can skip creatives expected by another workflow.
3. **Keep `maxAdsPerTarget` bounded on exploratory runs**:
   - Start with `10`–`25` ads per target and `compact: true`. Large enterprise brands (`shopify.com`, `hubspot.com`) can have tens of thousands of active creatives; uncapped runs waste compute and flood LLM context windows.
4. **Never pass `APIFY_TOKEN` in URL query parameters**:
   - If calling Actor Standby HTTP endpoints directly (`https://adpulse--*.apify.actor/run`), send `Authorization: Bearer $APIFY_TOKEN` as an HTTP header so secrets never land in proxy logs, access logs, or shell history.

## Common Failure Modes & Fixes

| Symptom | Likely Cause | Fix |
|---|---|---|
| Google Ads `advertisers` returns `advertiserLegalName: null` and `hasActiveGoogleAds: false` | Target domain is an alias, regional domain, or brand runs ads under a parent entity | Query both the root domain (`"brand.com"`) and legal/brand name (`"Brand Inc"`) with `maxAdvertisersPerQuery: 3` and `region: "ANY"`. |
| Google Ads returns `euTotalImpressionsLower: null` | Google only discloses impression ranges and Search/Shopping/Maps surface breakdowns for EU/EEA regions under DSA | Set `region` to an EU country (for example `"DE"` or `"FR"`) and `includeDetails: true` when EU reach data is needed. |
| Google Ads returns `cleanLandingUrl: null` on some creatives | `includeAdText: false`, or Google served a non-interactive image/video creative without embedded `adurl=` click redirects | Ensure `includeAdText: true`; for YouTube ads, inspect `youtubeUrl` and `youtubeTitle` alongside `transparencyUrl`. |
| LinkedIn Ads returns agencies or resellers instead of the target company | Fuzzy `accountOwners` text match (for example `"HubSpot"` also matches partner agencies) | Pass the exact numeric LinkedIn organization ID in `companyIds` (for example `["68529"]`) or the full `https://www.linkedin.com/company/<id>` URL in `startUrls`. |
| LinkedIn Ads returns `0` results for a narrow `adFormat` + `countries` combination | Advertiser does not currently run that exact format in that country within `dateOption` | Relax `adFormat` to `"ALL"` and `dateOption` to `"all-time"` to verify baseline activity first. |
| `onlyNewAds: true` returns `0` items | No new creatives launched since the last run recorded in `monitorStoreName` | Normal on quiet days. To inspect the current baseline without resetting state, run once with `onlyNewAds: false`. |
| `401` / `402` / `400` error from Apify CLI | Missing/invalid `APIFY_TOKEN`, exhausted Apify account credit, or invalid input enum | Re-authenticate via `apify login`, verify `apify actors info ... --input --json` field names, and do not blindly retry invalid inputs. |
