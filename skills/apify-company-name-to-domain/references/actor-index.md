# Actor routing table: company name to domain, then contacts

| Job | Actor | Key inputs | Row returned |
|-----|-------|-----------|--------------|
| Names to websites | `datagleaner/company-domain-finder` | `companies` (array), or `datasetId` + `datasetNameField`, or `csvUrl` + `csvNameColumn` for a public file; optional `country`, `city`, `industry`, `minConfidence` (default 0.5) | one per name: `found`, `domain`, `website`, `confidence`, `evidence`, `logoUrl`, `linkedinUrl`, `alternatives` |
| Names to websites and contacts, one run | `datagleaner/company-domain-finder` | the above plus `findContacts: true`, `maxContactSites` (default 50, at most 500) | the same row plus `bestEmail`, `emailList`, `phoneList`, `contactSocials`, `contactsNote` |
| Contacts for a finished domain run | `datagleaner/website-contact-details-scraper` | `datasetId`, `maxDatasetItems` (default 1,000); optional `maxPagesPerSite` (default 8, does not change the price), `euRoleOnly` | one per website: `status`, `failureReason`, `bestEmail`, `emails[]` with `foundOn`, `phones[]`, socials, `contactForms` |

## Keep the user's own columns

For a `datasetId` or `csvUrl` list, `keepColumns` copies up to 20 columns (a CRM ID, an owner) into `keptColumns`, and `oneRowPerInput: true` returns one row for every input row. Repeated companies are charged once. Sort on `inputRow` to restore the order.

## One run or two

- Up to 500 websites and the user wants contacts straight away: one run with `findContacts: true`.
- More, or the user wants to check the matches before paying for contacts: run the domain finder, show the "check these" list, then run the contacts Actor on the dataset. To leave out rejected matches, send `websites` with the approved domains instead of `datasetId`.

## Store pages

- https://apify.com/datagleaner/company-domain-finder
- https://apify.com/datagleaner/website-contact-details-scraper
