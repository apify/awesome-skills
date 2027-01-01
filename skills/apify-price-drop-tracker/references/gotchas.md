# Gotchas: failures, costs and the reference

## What a run looks like, and what to do

Read the run's `status` and `statusMessage` before the dataset. These Actors end a run that found nothing as `FAILED` with an explicit message, so that schedules notice. Two exceptions succeed with an empty dataset: a monitored run that found no change, and on Walmart a search that Walmart itself answers with "0 results".

| What you see | What it means | Fix |
|--------------|---------------|-----|
| `SUCCEEDED`, empty dataset, scheduled run | Nothing new and no price change since the previous run | Normal: tell the user there was no change |
| `SUCCEEDED`, every row `changeType: "new"` | A reference run: first run of this input, or the input or `monitorStoreName` differs from the reference run's | Expected once. If it repeats, compare the scheduled input with the first one field by field |
| `SUCCEEDED` on the first run of a Walmart `productUrls` list, fewer rows than watched products, status like `1 products · 4 requests · 3 blocked` | Walmart blocked some product pages. The products it served became the reference; the blocked ones have none yet | On the first run, compare the row count with the watch list. Rerun the same input: the missing products come back as `new` and only they are charged; the unchanged ones stay out |
| `FAILED`, status like `0 products · 4 requests · 4 blocked` | The marketplace answered its anti-bot page to every request | Retry later and keep the default `proxyConfiguration` (Walmart switches by itself to a US connection, eBay and Etsy already use residential IPs). Only the run start was charged; the reference is unchanged |
| `FAILED`, `0 products` with nothing blocked | Nothing matched: misspelt keywords, a price range too strict, a Walmart search redirected to a department page, an Etsy query without a market page, an eBay page reserved to signed-in users | Fix the input; try it once with the monitor off to see the results |
| `FAILED`: the key-value store "…" of your account could not be opened (insufficient permissions) | `monitorStoreName` names a store created by another Actor; each Actor can open only the stores it created | Give each Actor its own `monitorStoreName` (for example `walmart-earbuds-daily`, `amazon-earbuds-daily`) |
| `FAILED`: proxy configuration error | The custom `proxyConfiguration` is refused or not available on the plan | Remove `proxyConfiguration` to use the default |
| Fewer rows than expected, log line `monitor record not updated (…)` | The search did not end cleanly (a page given up, the charge limit, `maxRequests` or the time limit): the previous prices are kept as the reference | Rerun; raise the charge cap or lower `maxResults` if a cap cut the run |
| A watched product missing from later runs | Rankings move; the product left the first `maxResults` results | Sort by price, add a price range, set `includeSponsored: false`, or watch Walmart products by item ID (`productUrls`) |

## Cost traps

- **The reference run is the expensive one**: every compared product is charged. Start with `maxResults` 20 to 50, then raise it.
- **A new input is a new reference.** Changing the keywords, country, sort or filters, or the `monitorStoreName`, recharges every product once.
- **Two schedules, one store name**: two schedules of the same search sharing a `monitorStoreName` overwrite each other's reference. One store name per schedule.
- **Charge cap**: a `maxTotalChargeUsd` below $0.05 is refused. A cap that stops a run before a search's own `maxResults` keeps that search's reference unchanged (the changes it cut are reported again by the next run).
- **AliExpress welcome deals**: rows with `attributes.newShopperDeal` show the first-order price; gaining or losing that deal reads as a price change. Filter them out to track regular prices.

## Reading the results

- Compare prices only within one currency. A currency switch is reported `unchanged` and becomes the new reference.
- To start over, delete the key-value store named by `monitorStoreName` (AliExpress: `aliexpress-monitor-<name>`) in Apify Console → Storage.
