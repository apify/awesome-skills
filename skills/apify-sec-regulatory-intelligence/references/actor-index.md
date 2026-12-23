# Actor index, by task

Every Actor is public under `nexgendata/`. Inputs were read from the live schemas on 2026-12-22 and can change, so fetch the schema before a run:

```bash
apify actors info "nexgendata/ACTOR_NAME" --input --user-agent apify-awesome-skills/apify-sec-regulatory-intelligence 2>/dev/null
```

"Link field" is the field that holds the link to report with each row.

## 1. A company's filings and disclosures

| Actor | Use it for | Key inputs | Link field |
|---|---|---|---|
| `nexgendata/sec-edgar-filings-scraper` | U.S.: one company's filing list across all form types | `ticker` or `companyName`, `formTypes[]` (leave out for all), `maxResults` | `documentUrl` |
| `nexgendata/sec-edgar-filings-api` | U.S.: one form type per run, with that form's fields parsed | `filing_type` (e.g. `8-K`, `NT`, `NPORT`, `ADV`; Form D when left out), `ticker` or `query`, `dateFrom`, `dateTo`, `limit` | `primary_doc_url` or `filing_index_url`, by form |
| `nexgendata/sec-form-8k-material-events-scraper` | U.S.: 8-K events by item code | `dateFrom`, `dateTo` (required), `itemFilter[]` (`1.01`, `2.02`, `5.02`), `tickers[]`, `maxFilings` | `filing_detail_url` |
| `nexgendata/sec-form-nt-late-filing-tracker` | U.S.: companies that told the SEC a 10-K or 10-Q will be late | `form_type`, `days_back`, `max_filings` | `filing_url` |
| `nexgendata/sec-filings-rag-markdown` | U.S.: the text of a filing as Markdown chunks | `companies[]` (required), `formTypes[]`, `maxFilingsPerCompany`, `chunkWords` | `sourceUrl` |
| `nexgendata/japan-tdnet-timely-disclosures` | Japan: TDnet 適時開示 | `date_from`, `date_to`, `ticker_filter` or `tickers[]` (4 digits), `disclosure_type`, `max_disclosures` | `pdf_url` |
| `nexgendata/taiwan-mops-company-announcements` | Taiwan: MOPS 重大訊息 | `date_from`, `date_to`, `ticker_filter` or `tickers[]` (4 digits), `disclosure_type`, `max_disclosures` | `source_url` |
| `nexgendata/hkex-news-announcements` | Hong Kong: HKEXnews 披露易 | `tickers[]`, `categoryFilter`, `lookbackDays` (90 at most), `maxResults` | `file_url` |
| `nexgendata/sgx-company-announcements` | Singapore: SGX announcements | `tickers[]`, `category`, `lookbackDays` (90 at most), `maxResults` | `source_url` |
| `nexgendata/india-sebi-filings-tracker` | India: SEBI takeover, buyback, rights and debt documents | `filing_types[]`, `company_filter[]`, `days_back` or `start_date`/`end_date`, `max_filings` | `sebi_url`, `pdf_url` |

## 2. Insider and large-holder filings

| Actor | Use it for | Key inputs | Link field |
|---|---|---|---|
| `nexgendata/sec-form-4-insider-trading-scraper` | U.S.: Form 4, one row per filing with each transaction inside | `dateFrom`, `dateTo` (required), `tickers[]`, `transactionTypes[]` (`P` purchase, `S` sale), `maxFilings` | `ownership_doc_url` |
| `nexgendata/sec-form-144-restricted-stock-sales-tracker` | U.S.: notices of a proposed sale, before the trade is reported | `ticker_filter`, `min_intended_value`, `days_back`, `max_filings` | `filing_url` |
| `nexgendata/sec-schedule-13dg-activist-tracker` | U.S.: holders above 5% | `dateFrom`, `dateTo` (required), `formTypes[]`, `targetTickers[]`, `maxFilings` | `primary_doc_url` |
| `nexgendata/sec-form-13f-tracker-pro` | U.S.: institutional holdings as filed | `dateFrom`, `dateTo` (required), `filerCik`, `tickers[]`, `maxFilings`, `maxHoldingsPerFiling` | `infotable_url` |
| `nexgendata/13f-holdings-delta-tracker` | U.S.: change in a fund's holdings between two quarters | `fund_names[]` or `fund_ciks[]`, `delta_types[]`, `min_value_usd`, `limit` | `filing_url` |
| `nexgendata/japan-edinet-insider-filings` | Japan: EDINET 大量保有報告書 large holders and buybacks | `apiKey` (required, user's own), `date_from`, `date_to`, `doc_type`, `issuer_ticker`, `max_filings` | `doc_url` |
| `nexgendata/hkex-insider-short-tracker` | Hong Kong: director and substantial-holder dealings, short positions | `stockCode`, `disclosureType`, `startDate`, `endDate`, `limit` | `source_url` |
| `nexgendata/china-ashare-insider-trades` | China A-share: 高管增减持 executive share changes | `stockCodes[]` (6 digits), `dateRange` or `startDate`/`endDate`, `transactionType`, `maxRecords` | `filing_url` |

## 3. New offerings

| Actor | Use it for | Key inputs | Link field |
|---|---|---|---|
| `nexgendata/sec-form-d-tracker` | U.S.: Form D private raises | `searchQuery`, `minAmount`, `daysBack`, `includeFundsAndRealEstate`, `maxResults` | `sourceUrl` |
| `nexgendata/sec-reg-a-plus-crowdfunding-offerings-tracker` | U.S.: Reg A+ (Form 1-A) offerings | `form_type`, `min_offering_size`, `max_offering_size`, `days_back`, `max_filings` | `filing_url` |
| `nexgendata/sec-edgar-filings-api` | U.S.: IPO registration statements | `filing_type` = `IPO/S-1`, `query`, `dateFrom`, `dateTo`, `limit` | `documentUrl` |
| `nexgendata/india-sebi-filings-tracker` | India: IPO offer documents | `filing_types[]` = `DRHP`, `RHP`, `days_back`, `max_filings` | `sebi_url`, `pdf_url` |
| `nexgendata/apac-ipo-calendar-sweep` | Hong Kong, Singapore, Taiwan, India and Japan listings in one run | `exchanges[]`, `status`, `lookbackDays`, `lookaheadDays`, `limit` | `source_url` |
| `nexgendata/hkex-ipo-calendar` | Hong Kong: applications and new listings | `mode`, `listingBoard`, `limit` | `prospectus_or_ap_url` |
| `nexgendata/korea-ipo-pipeline-tracker` | Korea: IPO filings from DART | `stage_filter`, `market_filter`, `date_from`, `date_to`, `max_records` | `prospectus_url` |

## 4. Regulator enforcement

| Actor | Use it for | Key inputs | Link field |
|---|---|---|---|
| `nexgendata/sec-litigation-releases` | U.S.: SEC litigation releases | `yearStart`, `yearEnd`, `keywordFilter`, `maxReleases` | `source_url` |
| `nexgendata/finra-brokercheck-search` | U.S.: broker and firm registration, with a disclosure count | `query` (required: name or CRD number), `searchType`, `maxResults` | `source_url` |
| `nexgendata/finma-mas-sfc-enforcement-tracker` | Switzerland, Singapore and Hong Kong in one run | `regulator`, `action_type`, `days_back`, `min_fine_amount`, `max_actions` | `source_url` |
| `nexgendata/singapore-mas-enforcement` | Singapore only: search MAS actions by firm or person | `firm_filter`, `individual_filter`, `action_type`, `date_from`, `date_to`, `max_results` | `full_url` |
| `nexgendata/hk-sfc-enforcement-tracker` | Hong Kong only: search SFC 證監會 actions by keyword | `keyword`, `party_type`, `action_type`, `decision_date_from`, `decision_date_to`, `limit` | `press_release_url` |
| `nexgendata/australia-asic-enforcement` | Australia: ASIC actions | `firm_name`, `individual_name`, `action_type`, `date_from`, `date_to`, `max_results` | `full_release_url` |

Use the combined FINMA/MAS/SFC Actor to scan recent actions. Use the single-regulator Actors to check a named firm, because they take a name filter. SEBI enforcement orders are not covered: the SEBI Actor returns offer, takeover and buyback documents.

## 5. Company registry lookup

| Actor | Use it for | Key inputs | Link field |
|---|---|---|---|
| `nexgendata/singapore-acra-company-lookup` | Singapore: UEN, status, entity type, address. No directors or shareholders | `queries[]` (names or UENs), `exactOnly`, `limit` | none; cite `source` |
| `nexgendata/japan-houjin-bangou-corporate-registry` | Japan: 法人番号 corporate number, name, address | `nta_api_key` (required, user's own), `corporate_number` or `company_name_filter`, `max_records` | `source_url` |
| `nexgendata/ogd-india-companies-registry` | India: CIN, category, capital, registration date, address | `cins[]` or `company_name_contains`, `state`, `max_results` | none; cite the CIN |

## No match

```bash
apify actors search "KEYWORDS" --limit 10 --json --user-agent apify-awesome-skills/apify-sec-regulatory-intelligence 2>/dev/null
```
