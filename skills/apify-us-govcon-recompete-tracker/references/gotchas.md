# Cost Guardrails & Troubleshooting (`apify-us-govcon-recompete-tracker`)

## Cost Traps to Avoid

1. **Running `enrichDetails: true` on a broad unverified query:**
   - Base `result-item` is `$0.0015` per record (`$1.50 / 1,000`), and `enrichDetails: true` adds `$0.0015` per enriched record (`$3.00 / 1,000` combined) plus extra per-award HTTP calls to USASpending or Grants.gov.
   - Always test filters with `maxItems: 20` and `enrichDetails: false` first, then run `enrichDetails: true` only on the validated agency/NAICS/expiration slice.
2. **Leaving `maxItems` high on broad Federal Register `NOTICE` sweeps:**
   - Daily Federal Register notices can exceed hundreds of routine announcements. Keep `documentTypes` restricted to `["RULE", "PRORULE"]` and set `significantOnly: true` or `openForCommentOnly: true` unless the user explicitly asks for all agency notices.
3. **Budget enforcement:**
   - Both Actors check Apify's `eventChargeLimitReached` response and stop cleanly without overspending your run budget cap.

## Common Failure Modes & Fixes

| Symptom | Cause | Fix |
|---|---|---|
| `0` rows returned from `federal-register-rules-monitor` | Passed an acronym (`"EPA"`, `"FAA"`) instead of an official slug, or combined `significantOnly: true` + `openForCommentOnly: true` on a narrow 7-day window | Use official hyphenated slugs (`"environmental-protection-agency"`, `"federal-aviation-administration"`) and widen `startDate` to 30-60 days |
| `details.numberOfOffersReceived` and `details.subcontractingPlanDescription` are `null` | `enrichDetails` defaults to `false` to save cost and runtime | Confirm the shortlist fits your NAICS/agency scope, then re-run with `"enrichDetails": true` and a capped `maxItems` |
| Grants.gov notices ignore `states` or `naicsCodes` | Grants.gov opportunities are indexed by agency, CFDA, status, and keyword rather than NAICS or state of performance | Run `mode: "grants_gov_opportunities"` with `agencies`, `keywords`, and `grantsStatuses` separately from `mode: "usaspending_contracts"` |
| `recordId` duplicates across scheduled weekly runs | Same expiring contract or open grant appears in consecutive windows | Deduplicate downstream using the deterministic `recordId` (`usaspending:...`, `grantsgov:...`, `fr:...`) |
| Upstream `.gov` API temporary `503` or timeout | Federal APIs occasionally throttle or pause during maintenance windows | Re-run with a smaller `maxItems` (`25-50`) and narrower date window rather than looping rapidly |
