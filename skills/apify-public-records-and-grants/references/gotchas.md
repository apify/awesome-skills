# Gotchas — Public Records, Grants & Procurement

Cost guardrails, schema constraints, and error recovery for `evpp` public-record Actors.

## Cost guardrails

All eight Actors use `PAY_PER_EVENT` pricing (`~$0.00005` start fee + `$0.00225`–`$0.00375` per delivered item). Check live pricing before a large run:

```bash
apify actors info "evpp/grants-gov" --json \
  --user-agent apify-awesome-skills/apify-public-records-and-grants \
  2>/dev/null
```

### Confirmation thresholds

- Estimated cost **>$5** (~1,300+ records) → warn the user.
- Estimated cost **>$20** (~5,500+ records) → require explicit user confirmation before running.
- Present cost as a rough estimate (`maxItems × rate`), not a guarantee.

## Common errors & fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `fr-entreprises` input validation error | Empty string `""` passed for regex-constrained fields (`codePostal`, `departement`, `activitePrincipale`, `natureJuridique`) | Omit optional filter fields rather than sending `""`. |
| `sec-edgar-filings` HTTP 403 / rate-limited | Missing or generic SEC `userAgent` contact string | Provide `userAgent: "YourOrg contact@yourdomain.com"`. |
| `uk-public-tenders` returns 0 items | `updatedSince` set in the future or narrower than UK notice cadence | Set `updatedSince` 7–30 days back and omit `updatedUntil`. |
| `grants-gov` or `usaspending` slower than expected | `includeDetails: true` triggers a detail call per record | Set `includeDetails: false` while tuning filters, then re-enable. |
| `npi-registry` hits empty results | Over-constrained combination of `firstName`, `lastName`, `city`, and `postalCode` | Search by `organizationName` + `state` or `taxonomy` + `state` first. |

## Proxy discipline

All eight upstream APIs are official open public-data endpoints (`api.grants.gov`, `api.usaspending.gov`, `find-tender.service.gov.uk`, `clinicaltrials.gov`, `efts.sec.gov`, `api.company-information.service.gov.uk`, `recherche-entreprises.api.gouv.fr`, `npiregistry.cms.hhs.gov`). Leave `proxyConfiguration: { "useApifyProxy": false }` to avoid unnecessary proxy cost.
