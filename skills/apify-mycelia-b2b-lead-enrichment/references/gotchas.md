# Gotchas — cost guardrails and recovery

## Cost

- **Billed per reachable domain, `$2.50` / 1,000** (`$0.0025` each). The `Actor Start` event is
  `$0.00005` and scales one event per GB of memory — the Actor is capped at **1024 MB**, so it stays
  a single event.
- **Unreachable rows are free by design.** Billing fires on `reachable`, so bot-walled and dead
  domains cost nothing. Do not warn the user about a "failed run" surcharge — there is no such thing.
- **`charged_events` is the reconciliation number.** It is the `SUMMARY` record in the run's
  **default key-value store** (id from the `--json` envelope's `storage.defaultKeyValueStoreId`),
  read with `apify key-value-stores get-value <storeId> SUMMARY`. It equals the reachable count.
  Quote it instead of estimating from the requested count.
- **Estimate before large runs.** At ~0.8 s median / ~3.7 s p90 per domain with contact crawling on,
  1,000 domains ≈ `$2.50` and a few minutes at `maxConcurrency: 15`. Say the number out loud first.
- **Crawling depth trades against time.** `crawlContactPages` fetches up to 3 extra pages per domain
  inside one per-domain budget. Lower `timeoutSecs` or `maxConcurrency` if the caller needs
  predictable p90, not just fill rate.

## Traps

- **`timeoutSecs` > 30 is rejected**, not clamped. Never retry a payload with a higher value.
- **Domain-level ≠ person-level emails.** On SMB sites, `info@`/`contact@` dominate and
  `decision_maker` may match zero rows. That is honest data; do not "fix" it by guessing names.
- **Google Maps URLs rot.** In a 100-listing Austin corpus, ~16% of listed websites were unreachable
  (404, expired domain, login wall, bot challenge). Report them as dropped rows, never as failures.
- **Headless Shopify storefronts return `null` metrics, not zeros.** `metrics_confidence:
  "headless_detected_only"` means `/products.json` is hidden. Presenting `0` SKUs would be wrong.
- **Re-running the same domain list fast** can trigger Cloudflare challenges on some hosts. Space out
  retries; do not loop.
- **Region matters.** From a residential connection, blocks and latency are markedly worse than on the
  Apify platform. If every row is unreachable locally, suspect the network before the data.

## Recovery

| Symptom | Action |
|---|---|
| All rows `reachable: false` | Retry a 10-domain subset. If the subset works, it is the network/IP, not the list |
| `HTTP 404` clusters | Google Maps listing decay — expected; report, don't retry |
| `blocked_by_waf (HTTP 403)` | Single free row; skip and continue, do not escalate to a browser Actor to "get" it |
| `unrecovered_checkout_shell` | Regional redirect trap; the domain is genuinely unresolved, report as dropped |
| Empty dataset after a big run | Check `SUMMARY` — `processed: 0` means the input shape was wrong, not that the sites are dead |
