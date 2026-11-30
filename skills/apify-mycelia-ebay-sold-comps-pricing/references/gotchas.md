# Gotchas — eBay sold-comps pricing

Cost guardrails, error recovery, and the one upstream access problem you will hit first.

## Cost guardrails

`mycelia/ebay-sold-comps-intelligence` is pay-per-event: `$0.002` per emitted sold row
(**$2.00 / 1,000 rows**) plus `$0.00005` per Actor start. A 3-query valuation run at the default
`maxSoldItemsPerQuery: 60` costs about `$0.36` if every row is emitted.

Estimate before running and cap the run:

- Sold rows ≈ `queries × maxSoldItemsPerQuery` (10–240 per query). Set `maxSoldItemsPerQuery` to the
  lowest number that still gives ~30 comparable rows; quartiles are useless below that, and free
  precision costs money above it.
- `onlyCleanComps: true` drops purity-flagged rows **before** the dataset write **and before billing**,
  so a dirty category is cheaper than a clean one — never pay to be sent noise.
- Blocked or failed queries are never billed: `blocked_by_challenge: true` means 0 rows and `$0`.
- The invariant `push_data` before `charge` is asserted in the Actor's tests, and
  `SUMMARY.charged_events == items_pushed` — a billing failure cannot cost a customer data they paid for.

Confirm pricing model before the first run of any Actor in this skill:

```bash
apify actors info "mycelia/ebay-sold-comps-intelligence" --json \
  --user-agent apify-awesome-skills/apify-mycelia-ebay-sold-comps-pricing 2>/dev/null
```

## The eBay edge refuses every route we have reached (measured 2026-12-01)

Every `/sch/` search request we could send returns a **`403` "Error Page | eBay"** (~1.9 KB Akamai
`reference-id` page), from every one of these routes:

1. a residential ISP exit (`182.52.237.99`, `AS23969 TOT`, Thailand) — refused even at
   `https://www.ebay.com/`, so it is **not** a datacenter-only rule;
2. Apify cloud with no proxy;
3. the Apify Proxy pool at `BASIC`, `EXTENDED` and `RESIDENTIAL` — every measured exit was a
   datacenter range (`AS49532 Eonix` Frankfurt, `AS36352 ColoCrossing` Los Angeles/Dallas,
   `AS264850 TODAS LAS REDES` New York);
4. a third-party US server-side fetcher.

`https://ipinfo.io/json` fetched through the *same* proxy returned `200`, so the proxy path works —
eBay simply refuses those ASNs.

Two traps while chasing this. `proxyConfiguration.proxyCountries` pining is **not honoured** — a
`GB`-pinned run exited on a US IP — and asking for the `RESIDENTIAL` tier on an account where it is
not enabled produces **no error**, it just uses the datacenter pool. So verify the exit ASN (fetch
`https://ipinfo.io/json` with `debugSaveRawHtml: true`), never the tier name. A **US/UK residential
exit is the one configuration still untested**; until one is available, accept
`blocked_by_challenge: true` and never report "no data" as a parser bug.

If eBay's official Browse API is available to the account, `soldItems` requests are the better route
for production quote engines — this Actor exists for the scraping-shaped case.

## Diagnosing an empty or short run

Turn the raw page into evidence instead of guessing — `debugSaveRawHtml: true` stores each fetched
catalog page in the run's key-value store as `RAW_HTML_<queryIndex>_<pageIndex>_<stage>`
(e.g. `RAW_HTML_00_0_sold_p1`), with `status`, `interstitial` and the body:

```bash
apify api GET "key-value-stores/<defaultKeyValueStoreId>/records/RAW_HTML_00_0_sold_p1" \
  --user-agent apify-awesome-skills/apify-mycelia-ebay-sold-comps-pricing 2>/dev/null
```

List what the run stored, then read the run's `SUMMARY` first — it is the authoritative outcome record:

```bash
apify api GET "key-value-stores/<defaultKeyValueStoreId>/keys" \
  --user-agent apify-awesome-skills/apify-mycelia-ebay-sold-comps-pricing 2>/dev/null
apify api GET "key-value-stores/<defaultKeyValueStoreId>/records/SUMMARY" \
  --user-agent apify-awesome-skills/apify-mycelia-ebay-sold-comps-pricing 2>/dev/null
```

| Symptom | Cause | Fix |
|---|---|---|
| `SUMMARY.blocked_queries ≥ 1`, `items_pushed: 0`, run SUCCEEDED in 1–4 s | eBay edge refused the exit IP | Residential proxy tier; verify with the `RAW_HTML_*` record (`status: 403`, `interstitial: true`) |
| Rows exist but the median looks absurd | Purity noise (box-only, parts, lots) | Re-run with `onlyCleanComps: true`; check `purity_breakdown` |
| `final_price_known: false` rows dominate | Best-Offer/price-range listings | Treat those numbers as asks, not sales |
| `active_supply_count: null` while sold rows exist | The parallel active-listing request failed | Sell-through is unavailable; quote the price bands only |
| `liquidity_grade: UNKNOWN` | Fewer than ~10 clean inliers in the window | Widen the query or say volume is unknown |
| Sold prices look wrong for a non-US marketplace | Locale currency formatting | Confirm `marketplace` and `currency` in the row; the parser handles `1.234,56` and `$1,234.56` |

## Timing

A blocked run is fast (1.3–3.6 s for 1–3 queries). A real run is dominated by eBay's page fetches, not
by parsing — keep `maxConcurrency` at 1–3 to stay polite, and expect latency from a **cloud** run, not
from a local development machine.
