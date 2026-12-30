# Gotchas — apify-internet-archive-wayback

Cost guardrails, error recovery, and pitfalls for `bakos_bence/internet-archive`.

## Cost guardrails

| Model | What to watch for |
|-------|-------------------|
| `PAY_PER_EVENT` | Free-plan list prices at authoring: **Actor start ~$0.005** + **~$0.00149 per dataset row**. Confirm with `apify actors info "bakos_bence/internet-archive" --json --user-agent apify-awesome-skills/apify-internet-archive-wayback 2>/dev/null`. |

### Worked estimates (Free list prices)

| Run | Approx PPE |
|-----|------------|
| 1 metadata row (Store smoke) | `$0.005 + $0.00149 ≈ $0.0065` |
| 10 CDX rows | `$0.005 + 10×$0.00149 ≈ $0.02` |
| 1 item + 15 file rows (`includeFiles`) | `$0.005 + 16×$0.00149 ≈ $0.029` |
| 100 domain CDX rows | `$0.005 + 100×$0.00149 ≈ $0.15` |

Platform compute is included in Store PPE for this Actor. The Actor forces Apify datacenter proxy; Residential transfer stays at 0. There is **no** Residential proxy line item.

### Confirmation thresholds

- Estimated cost **>$5** → warn the user.
- Estimated cost **>$20** → require explicit confirmation.
- Always present cost as a rough estimate, not a guarantee.

### Row multipliers

- `includeFiles: true` turns one item into 1 item row + N file rows (or file-only when `mode: files`).
- Search + `enrichMetadata` / `includeFiles` adds one metadata HTTP call per hit and can add file rows.
- `matchType: "domain"` on popular hosts can fill `maxItems` instantly — set a small cap and prefer `filterStatus: "200"` plus `dateFrom`/`dateTo`.
- CDX returns captures oldest first. A multi-year `dateFrom`/`dateTo` plus a small `maxItems` stays at the beginning of the start date. Use `collapseSnapshots: true` to skip identical consecutive captures, or one run per year, when the user wants change over time.

## Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| 0 snapshot rows | URL never archived, or filters too tight | Drop `filterStatus`; widen dates; try `matchType: "prefix"` or `"host"`; or use `snapshotOf:` for a single closest hit |
| History rows all from the first hours/days of `dateFrom` | CDX is oldest-first; `maxItems` filled before later years | Report the returned timestamp span. For change over years, one run per year with a small `maxItems`, optionally `collapseSnapshots: true` |
| HTTP 503 / Archive timeout | archive.org or web.archive.org briefly offline | Wait a few minutes and retry the same input once. A later success is the real answer; do not report “no capture” from the first 503 |
| `availability` with no snapshot | Wayback has no capture near that timestamp | Retry without `@date`, or try a different URL/host. When a capture is found, compare its date with the asked date and state the gap |
| `Unknown identifier` / metadata error | Typo in details id | Run a `search` first; copy `identifier` from an `item` row |
| Run succeeds but only search snippets | `enrichMetadata` left false | Set `enrichMetadata: true` when full bibliographic fields are required |
| Unexpected CDX for a “search” phrase | Phrase looked like a domain (no spaces) | Force `mode: "search"` |
| Unexpected library search for a URL | `mode: "search"` forced | Use `auto` or `snapshots` |
| Cost spike | `includeFiles` or large `maxItems` on domain CDX | Cap `maxItems`; turn files off until needed |
| Proxy toggles do nothing | Actor ignores `proxyConfiguration` and forces Apify datacenter | Leave default; do not enable Residential expecting a change |

## Actor-specific notes

### `bakos_bence/internet-archive`

- Public Archive advanced search, metadata, CDX, and Wayback “available” APIs — **no login**.
- Unofficial; not affiliated with the Internet Archive.
- `maxItems` / `maxResults` are the billing brake — set them before exploratory domain CDX.
- Prefer linking `snapshotUrl` / `downloadUrl` over pulling large binaries into the agent context.
- Empty query list is only legal when search filters alone are set (`collection`, `mediaType`, …); otherwise the Actor errors with “Provide at least one query”.

## Recovery order

1. Re-read the user’s ask → pick query shape from the skill routing table.
2. Re-fetch live schema/prices if the run is large.
3. Retry once with a smaller `maxItems` and clearer `mode`.
4. If still empty, report that Archive/Wayback simply has no public capture — do not invent rows.
