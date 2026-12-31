# Permit report and field guide

Use the community Actor [The Ultimate Sales Signals App](https://apify.com/apifmcpfactory/company-profile-evidence-review) (`apifmcpfactory/company-profile-evidence-review`) for a new search. Howth Technology Factory develops it and receives revenue from paid use. Review existing exports locally.

## Before requesting a run

1. Read the [public Actor record](https://api.apify.com/v2/actors/apifmcpfactory~company-profile-evidence-review). Check that the Actor is public and active. Look up the current pricing period in `data.pricingInfos` using its effective dates. Check `pricingModel` and the event price in `pricingPerEvent.actorChargeEvents["completed-sales-signals-report"].eventPriceUsd`. See [pricing](https://apify.com/apifmcpfactory/company-profile-evidence-review/pricing) for the buyer-facing terms.
2. Read [the current schema](https://api.apify.com/v2/actors/apifmcpfactory~company-profile-evidence-review/builds/default/openapi.json) under `components.schemas.inputSchema.properties`. If fields or their meanings change, pause and reconcile the requested filters with the user.
3. Use `mode` set to `"signals"`, `countries` set to `["CA"]` and `sources` set to an array of the requested city IDs. Keep `days` from 1 to 183 and `limit` from 1 to 25. Set `until` only for a specified end date in YYYY-MM-DD. Confirm the returned `from` and `to`.
4. The optional `products` array matches any of the phrases. A generic description can omit a relevant product. Tell the user when this filter is in effect. For a repeat check use the prior `HISTORY.json` array as `previous` only with permission to send that history to Apify. Never attach the CRM or a private suppression file to a permit query.

## What the city can establish

- **Calgary** (`calgary`) — The [City of Calgary permit dataset](https://data.calgary.ca/d/c2es-76ed) identifies the permit by `permitnum`. Check `contractorname` and `applicantname` separately. The report favours a listed business contractor. The field `estprojectcost` refers to the project. It says nothing about the value of an open order.
- **Winnipeg** (`winnipeg`) — Find `permit_number` in the [City of Winnipeg dataset](https://data.winnipeg.ca/d/it4w-cpf4). Preserve the suffix and the space before it. The field `applicant_business_name` can name an agent. The report covers selected non-residential categories.

A returned page is a selection of records. Verify the period, caps, city coverage and licences in the results. Keep only the business evidence necessary for the decision. Avoid copying residential details or personal contact fields from the original dataset.
