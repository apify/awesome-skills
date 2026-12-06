# Actor index — Public Records, Grants & Government Procurement

Detailed routing and key field reference for EVP Labs public-record Actors (`evpp`). Pricing is pay-per-event (plus `$0.00005` per Actor start); no residential proxy is required.

| Platform | User intent | Actor ID | Tier | Key input flags & indicative price |
|----------|-------------|----------|------|------------------------------------|
| Grants.gov | US federal grant opportunities & ceilings | `evpp/grants-gov` | community | `keyword`, `oppStatuses`, `agencies`, `fundingCategories`, `eligibilities`, `includeDetails`, `maxItems` (~$3.00 / 1k results) |
| USAspending | US federal contracts, grants & recipient UEIs | `evpp/usaspending` | community | `recipientSearch`, `awardTypes`, `agency`, `startDate`, `endDate`, `minAmount`, `sortBy`, `includeDetails`, `maxItems` (~$3.00 / 1k results) |
| Find a Tender (UK) | UK public procurement & OCDS contract notices | `evpp/uk-public-tenders` | community | `updatedSince`, `updatedUntil`, `publishedSince`, `keyword`, `noticeTypes`, `maxItems` (~$3.75 / 1k results) |
| ClinicalTrials.gov | Recruiting trials, phases, sponsors & NCT IDs | `evpp/clinicaltrials-gov` | community | `query`, `condition`, `sponsor`, `status`, `country`, `maxItems` (~$2.50 / 1k results) |
| SEC EDGAR | 10-K, 10-Q, 8-K, Form D, 13F filings by text or CIK | `evpp/sec-edgar-filings` | community | `query`, `ticker`, `cik`, `forms`, `startDate`, `endDate`, `userAgent`, `maxItems` (~$3.00 / 1k results) |
| Companies House (UK) | UK company registration, status & SIC codes | `evpp/companies-house-uk` | community | `query`, `activeOnly`, `companyType`, `enrichProfiles`, `maxItems` (~$3.00 / 1k results) |
| French SIRENE | French companies (`siren`), NAF codes & directors | `evpp/fr-entreprises` | community | `query`, `codePostal`, `departement`, `activitePrincipale`, `etatAdministratif`, `natureJuridique`, `includeDirigeants`, `maxItems` (~$3.00 / 1k results) |
| CMS NPPES NPI | US healthcare providers, NPIs & state licenses | `evpp/npi-registry` | community | `firstName`, `lastName`, `organizationName`, `taxonomy`, `city`, `state`, `postalCode`, `enumerationType`, `maxItems` (~$2.25 / 1k results) |

## Representative output fields

- `evpp/grants-gov`: `opportunityId`, `opportunityNumber`, `title`, `agency`, `agencyCode`, `status`, `postDate`, `openDate`, `closeDate`, `awardCeiling`
- `evpp/usaspending`: `awardId`, `generatedId`, `recipientName`, `recipientUei`, `awardAmount`, `awardType`, `awardCategory`, `startDate`, `endDate`, `awardingAgency`
- `evpp/uk-public-tenders`: `ocid`, `releaseId`, `releaseDate`, `tag`, `noticeType`, `noticeUrl`, `tenderTitle`, `tenderStatus`, `category`, `cpvCodes`
- `evpp/clinicaltrials-gov`: `nctId`, `briefTitle`, `officialTitle`, `url`, `overallStatus`, `leadSponsor`, `conditions`, `phases`
- `evpp/sec-edgar-filings`: `accessionNumber`, `form`, `filingDate`, `reportDate`, `cik`, `companyNames`, `ticker`, `sic`, `url`
- `evpp/companies-house-uk`: `companyNumber`, `name`, `status`, `companyType`, `incorporatedOn`, `dissolvedOn`, `postalCode`, `sicCodes`, `registryUrl`
- `evpp/fr-entreprises`: `siren`, `nomComplet`, `etatAdministratif`, `natureJuridique`, `dateCreation`, `activitePrincipale`, `trancheEffectifSalarie`, `nombreEtablissements`
- `evpp/npi-registry`: `npi`, `entityType`, `firstName`, `lastName`, `organizationName`, `credential`, `primaryTaxonomy`, `taxonomyCode`, `license`, `licenseState`
