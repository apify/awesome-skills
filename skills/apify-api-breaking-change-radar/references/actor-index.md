# Actor index: API Breaking-Change Impact Radar

The primary Actor for this skill. Read this after `SKILL.md` when deciding whether the user's source fits the Actor.

| Source | User intent | Actor ID | Tier | Required input | Output and boundary |
|--------|-------------|----------|------|----------------|---------------------|
| Public OpenAPI JSON | Establish a baseline and detect later breaking, non-breaking, deprecation, or security-relevant changes | `travelmonitorlab/api-breaking-change-radar` | community | `apis[]` entry with `type: "openapi"`, `name`, and raw `url` | Change events plus a run summary. The first run establishes a baseline; it is not a two-spec compatibility proof. |
| Public GitHub repository | Monitor releases for migration-relevant changes | `travelmonitorlab/api-breaking-change-radar` | community | `apis[]` entry with `type: "github"`, `name`, and `repo: "owner/repository"` | Release-based change events. Do not present these as an OpenAPI schema diff. |

## Do not route these requests here

- Comparing two arbitrary private API implementations without an authorized specification or release source.
- Load testing, uptime checks, synthetic API requests, or runtime latency monitoring.
- Guaranteeing that a client is compatible because no change event was returned.
- Automatically posting alerts to Slack or another webhook not explicitly supplied and approved by the user.

`Tier` is `community` because this is a third-party Actor published by Adaga Automation Lab, not an Apify-maintained Actor.
