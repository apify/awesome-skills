# Worked examples, one per task

Each block is a request, the call, and one returned row cut down to the fields worth reporting. The field names and values are copied from the datasets of the runs named. Read the full row with:

```bash
apify datasets get-items DATASET_ID --format json --user-agent apify-awesome-skills/apify-sec-regulatory-intelligence 2>/dev/null
```

The U.S. version of task 1 (every Apple filing) is worked through in [SKILL.md](../SKILL.md).

## 1. Filings and disclosures: "What has Tencent announced in the last 30 days?"

```bash
apify actors call "nexgendata/hkex-news-announcements" --input '{"tickers":["0700"],"lookbackDays":30,"maxResults":5}' --json --user-agent apify-awesome-skills/apify-sec-regulatory-intelligence 2>/dev/null
```

```json
{
  "ticker": "00700 80700",
  "company_name": "TENCENT TENCENT-R",
  "disclosure_date": "2026-12-18",
  "disclosure_time": "19:43 HKT",
  "headline_category": "Announcements and Notices - [Date of Board Meeting]",
  "headline": "Announcement - Board Meeting",
  "file_url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1218/2026121801473.pdf"
}
```

Three rows (run `oCSFGEKUvBYZuZkeN`, 2026-12-22). `ticker` lists both the Hong Kong dollar and renminbi counters, so match on the code inside the string. Report `disclosure_date`, `headline` and `file_url`.

## 2. Insider filings: "Which Apple or Nvidia insiders bought or sold in early January 2025?"

```bash
apify actors call "nexgendata/sec-form-4-insider-trading-scraper" --input '{"dateFrom":"2025-01-01","dateTo":"2025-01-15","tickers":["AAPL","NVDA"],"transactionTypes":["P","S"],"maxFilings":25}' --json --user-agent apify-awesome-skills/apify-sec-regulatory-intelligence 2>/dev/null
```

```json
{
  "issuer_name": "NVIDIA CORP",
  "ticker": "NVDA",
  "reporting_owner_name": "Puri Ajay K",
  "officer_title": "EVP, Worldwide Field Ops",
  "filing_date": "2025-01-08",
  "non_derivative_transactions": [
    {
      "transaction_date": "2025-01-06",
      "transaction_code": "S",
      "shares": 12500,
      "price_per_share": 150.4125,
      "value_usd": 1880156.25,
      "shares_owned_after": 3926850
    }
  ],
  "ownership_doc_url": "https://www.sec.gov/Archives/edgar/data/1045810/000104581025000002/wk-form4_1736377440.xml"
}
```

One filing matched (run `ywZx3zCG4MXasodTY`), and it holds six transactions; the first is shown. One row is one filing, so add up `non_derivative_transactions[]` for a person's total. `transaction_code` `S` is an open-market sale and `P` a purchase. State the facts; the filing does not give the reason for the trade.

## 3. New offerings: "Which companies filed a Form D this week, and how much have they sold?"

```bash
apify actors call "nexgendata/sec-form-d-tracker" --input '{"mode":"sec_edgar","daysBack":7,"minAmount":0,"includeFundsAndRealEstate":false,"maxResults":25}' --json --user-agent apify-awesome-skills/apify-sec-regulatory-intelligence 2>/dev/null
```

```json
{
  "issuer_name": "Hammad LLC",
  "form_type": "D",
  "filing_date": "2026-12-21",
  "industry_group": "Retailing",
  "total_offering_amount": 500000,
  "total_amount_sold": 50000,
  "number_of_investors": 1,
  "exemptions_claimed": [
    "506(b)"
  ],
  "event_label": "new_private_raise",
  "sourceUrl": "https://www.sec.gov/Archives/edgar/data/2171332/000217133226000001/primary_doc.xml"
}
```

Row from run `OhJq9Oo8luX1MfYsD` (same filters, larger cap). This issuer is offering $500,000 and has sold $50,000: report both numbers. `event_label` is `new_private_raise` for a new filing and `follow_on_or_update` for an amendment. Set `includeFundsAndRealEstate` to true only when the user wants investment funds and property vehicles as well.

## 4. Enforcement: "What are the newest SEC litigation releases?"

```bash
apify actors call "nexgendata/sec-litigation-releases" --input '{"yearStart":2026,"yearEnd":2026,"maxReleases":5}' --json --user-agent apify-awesome-skills/apify-sec-regulatory-intelligence 2>/dev/null
```

```json
{
  "release_number": "LR-26690",
  "date_published": "2026-11-19",
  "title": "SEC: Eight Entities Used Fake Crypto Asset Trading Platforms To Steal More Than $37 million From U.S. Investors",
  "action_type": "other",
  "source_url": "https://www.sec.gov/enforcement-litigation/litigation-releases/lr-26690"
}
```

Row from run `TfpqAfeFPCz27fhhM` (2026-11-20). `action_type` is `complaint`, `settlement`, `final-judgment` or `other`; this release announces charges and is still labelled `other`, so read the title as well. Charges are allegations: write "the SEC alleges" until a judgment is shown. Add `keywordFilter` to look for a company or person by name.

## 5. Registry: "Is UEN 199201624 registered, and to whom?"

```bash
apify actors call "nexgendata/singapore-acra-company-lookup" --input '{"queries":["199201624"],"limit":10}' --json --user-agent apify-awesome-skills/apify-sec-regulatory-intelligence 2>/dev/null
```

```json
{
  "query": "199201624",
  "uen": "199201624D",
  "entity_name": "SINGAPORE TELECOMMUNICATIONS LIMITED",
  "entity_type": "Local Company",
  "status": "Registered",
  "registration_date": "1992-03-28",
  "address": "EUNOS ROAD 8, 408600",
  "match_mode": "uen_completed",
  "source": "data.gov.sg/ACRA"
}
```

Row from run `r64e5ym5ghNc5UKeh` (2026-12-22), which also searched the name "SINGTE". The user left off the last letter of the UEN; `match_mode` `uen_completed` shows that the Actor filled it in, so show the full number back to them. Searching the partial name in the same run returned ten other companies: look up by UEN when there is one.
