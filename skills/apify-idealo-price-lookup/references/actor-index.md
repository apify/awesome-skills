# Actor routing — apify-idealo-price-lookup

One public Actor. Route by the user's input and the row shape they need.

| User intent | Actor ID | Tier | Input shape | Notes |
|-------------|----------|------|-------------|-------|
| Exact variant price by barcode | `stippled_starfish/idealo-de` | community | `eans`, `country` | 8–14 digit EAN / GTIN; misses come back as free `not_found` |
| Prices by product name | `stippled_starfish/idealo-de` | community | `searchQueries`, `country`, `maxProductsPerSearch` | Follows idealo's ranking; cap results |
| Prices from an idealo link | `stippled_starfish/idealo-de` | community | `productUrls` (prefer) or version-1 `startUrls` | Market is taken from the link. New runs should use `productUrls` |
| Prices from an idealo product ID | `stippled_starfish/idealo-de` | community | `productIds`, `country` | IDs are shared across the six markets |
| Flat rows for CSV / Google Sheets | `stippled_starfish/idealo-de` | community | same inputs plus `outputFormat: "offers"` | Still billed per product, not per offer row |
| Only price changes since the last run | `stippled_starfish/idealo-de` | community | `changeOnly: true`, `watchStoreName`, optional `minChangePct` | First run is `new`; unchanged products are free and omitted |
| Where is it cheaper across EU / UK markets | `stippled_starfish/idealo-de` | community | `country` plus `compareCountries` | One product row per market; do not sort `EUR` and `GBP` as the same unit |

- Store page: https://apify.com/stippled_starfish/idealo-de
- Actor ID: `stippled_starfish/idealo-de`
- Latest tagged build (verified 1 December 2026): `2.0.5`
