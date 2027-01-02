# Cost guardrails and error recovery: company name to domain

## Live prices

```bash
apify actors info "datagleaner/website-contact-details-scraper" --json \
  --user-agent apify-awesome-skills/apify-company-name-to-domain \
  2>/dev/null
```

Read `pricingInfos`. The last record can be a future price: use the one with the latest `startedAt` that has passed. The contacts price depends on the user's Apify plan (`eventTieredPricingUsd`).

## Guardrails

1. Test 3 to 5 names first and look at the confidence spread.
2. Send the whole list as one run. One run per name is slower and pays the start fee each time.
3. Set `maxTotalChargeUsd` on every real list. The run stops at the cap and keeps its rows.
4. The cap on a domain run does not cover the contacts run that `findContacts` starts. For a hard cap on both, use two runs, each with its own cap.
5. Keep `findContacts` off when the user only asked for domains.
6. `minConfidence` decides what is returned and charged. 0.5 is the default and finds more; 0.6 leaves out common names nobody could confirm, together with some correct ones; 0.8 is for lists where a wrong site costs more than a miss.

## Time

Plan on about 1 hour for 2,000 names. The default timeout is 3 hours, enough for a list of up to about 5,000. Split a longer list, or set a longer timeout. Contacts take roughly 25 minutes per 1,000 websites.

## Recovery

- **Timeout or cap reached:** the finished rows are in the dataset. The names not looked up were not charged and are saved as `REMAINING_INPUT` in the run's key-value store. Use that record as the next input.
- **Start response lost:** list the Actor's recent runs and pick up the existing one before starting another.
- **`status: "unreachable"` or `"blockedByRobots"` on a contacts row:** the site failed or refused. It is not retried another way and not charged.
- **A well-known company was not found:** the list may hold its legal name. Look it up by its brand name.
