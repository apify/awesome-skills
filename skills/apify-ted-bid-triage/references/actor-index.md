# Check a short list of TED references

For a fresh lookup use `apifmcpfactory/eu-procurement-lead-review` on the [Apify Store](https://apify.com/apifmcpfactory/eu-procurement-lead-review). The studio that wrote this guide sells this Actor.

## Free exercise with an existing dataset

A managed GPU provider handles integration but has no installation crew. The following three rows are from a studio check on 26 December 2026. Dates can change and this exercise does not imply the notices are still open.

- [851756-2026](https://ted.europa.eu/en/notice/851756-2026/html) has CPV 39130000, a furniture category. The excerpt says “montaža pohištva”.
- [893438-2026](https://ted.europa.eu/en/notice/893438-2026/html) has CPV 48820000. The excerpt includes “Installation, Inbetriebnahme”. For LOT-0001, the clarification time was 13 January 2027 at 23:59:59 +01:00 and the bid time was 29 January at 10:00 +01:00.
- [868566-2026](https://ted.europa.eu/en/notice/868566-2026/html) has CPV 72000000. Its excerpt asks for “GPU as a Service”. The bid time recorded for LOT-0000 was 8 March 2027 at 12:00 +01:00.

Try assigning a reviewer before reading on. The source is TED, Supplement to the Official Journal of the European Union. The studio selected and interpreted these examples under the [TED reuse terms](https://ted.europa.eu/en/legal-notice).

## Expected reasoning

Set aside 851756 for this supplier. The code and the wording concern furniture. Hand 893438 to an integrator who can install and commission equipment. Reconsider if the supplier can demonstrate a permitted delivery arrangement. Give 868566 to the managed services team first. Pause if the provider cannot cover the full service or the terms in restricted documents remain unknown.

## Live input

Choose the Opportunities view. Use current public TED competition references separated by commas. Leave other sources and identifiers empty. The dated input below illustrates the format. Replace the numbers for a current review and set `maxNotices` to the number supplied.

```json
{"view":"opportunities","tedReferences":"868566-2026,893438-2026,851756-2026","documentLimit":0,"details":0,"maxNotices":3}
```

With approval, paste the input in the Actor's JSON editor and use the default dataset after success. An agent can instead use an existing authenticated [Apify MCP connection](https://docs.apify.com/mcp) with this Actor enabled, passing the same arguments once. Inspect the returned run status and dataset before deciding whether any records are missing. See [costs and recovery](gotchas.md).
