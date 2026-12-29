# Actor index — Google Maps Reviews Coverage Audit

Routing and boundary reference for separating **read-only coverage auditing** of existing Google Maps review exports from **live Google Maps scraping**.

## Routing table

| Platform | User intent | Actor ID | Tier | Notes |
|----------|-------------|----------|------|-------|
| Google Maps (existing export) | Audit branch coverage, missing locations, duplicates, timestamp conflicts, and `verified_no_reviews` vs `insufficient_evidence` from an existing CSV, JSON, KVS, or Apify Dataset | `mod_anaconda/google-maps-reviews-coverage-auditor` | community (author-owned, paid) | Pay-Per-Event: `$0.01` per unique expected branch audited (`$1.00`/100 branches), `$0` start fee, `$0` per review row. Never scrapes Google Maps; strictly read-only. |
| Google Maps (live scrape — out of scope) | Extract new reviews directly from live Google Maps place URLs / Place IDs | `compass/Google-Maps-Reviews-Scraper` | community | Use **outside** this skill to collect fresh reviews or to run targeted re-extraction on `REMEDIATION_LIST` targets. |
| Google Maps (business discovery — out of scope) | Search and collect local business listings, Place IDs, and ratings | `compass/crawler-google-places` | community | Use **outside** this skill when you do not yet have a branch roster with stable Place IDs. |

> **Ownership disclosure:** `mod_anaconda/google-maps-reviews-coverage-auditor` is authored and maintained by `mod_anaconda` (Venture HQ). The boundary scraping Actors listed above (`compass/*`) are independent third-party Actors referenced solely so agents route live-scraping requests away from the auditor.

## Verified live schema summary — `mod_anaconda/google-maps-reviews-coverage-auditor`

Verified against live default build (`0.1.2`, Actor ID `avY4NgfnqLqbWuCeM`):

### Input properties
- **Expected branches (one required):** `expectedBranches` (array of objects or ID strings), `expectedBranchesCsv` (CSV text).
- **Reviews source (one required, read-only):** `reviewsDatasetId` (`LIMITED_PERMISSIONS` `READ`), `reviewsCsv` (inline ≤ 15 MB), `reviewsKvStoreKey` (+ optional `reviewsKvStoreId`), `reviewsJson` (inline array).
- **Schema & window:** `schemaMode` (`"auto"` | `"apify_compass"` | `"outscraper"`), `windowStart`, `windowEnd`, `referenceNow`.
- **Quality thresholds & caps:** `maxTemporalGapDays` (default `45`), `minReviewsForGapCheck` (default `5`), `maxDuplicateRatio` (default `0.15`), `maxAuditedBranches` (default `1000`, max `10000`), `maxReviewRows` (default `100000`, max `250000`), `maxChargeUsd`, `batchSize` (default `1000`), `outputMode` (`"all"` | `"remediationOnly"`).

### Output artifacts
- **Default Dataset:** Per-branch audit records (`branchId`, `branchName`, `canonicalBranchKey`, `matchMethod`, `coverageStatus`, `evidenceClassification`, `uniqueReviewsInWindow`, `duplicateReviewCount`, `reportedTotalReviews`, `needsAction`, `remediationAction`, `remediationPriority`, `issueCodes`).
- **Key-Value Store:** `COVERAGE_REPORT` (JSON), `REMEDIATION_LIST` (JSON), `REMEDIATION_LIST.csv` (CSV with CWE-1236 formula-injection protection), and `RUN_AUDIT` (JSON billing and resource summary).
