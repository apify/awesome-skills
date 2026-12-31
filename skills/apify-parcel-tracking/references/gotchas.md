# Gotchas: apify-parcel-tracking

Read this when a run fails, returns fewer rows than numbers, or costs more than expected.

## Cost guardrails

- The estimate is a ceiling: one charged row per number, plus the start fee of each run.
- **Many small runs cost more.** The start fee applies per run, so send full batches: 100 GOFO numbers in one run cost at most $1.005, and in 100 runs $1.50.
- **Do not repeat delivered numbers.** Each lookup of a parcel that is found is charged again. Keep a list of the open ones.
- **Do not send a number to two Actors "to be safe".** Use a second Actor only when the first one has no answer.
- **Hard cap:** `apify actors call` has no cap flag, but the API has one. This starts the run and returns at once with `data.id`:

  ```bash
  apify api POST "acts/muhammadafzal~17track-package-tracking-scraper/runs" \
    -p '{"maxTotalChargeUsd":0.02}' -d '{"trackingNumbers":["GFUS01070717185345"],"carrier":0}' \
    --user-agent apify-awesome-skills/apify-parcel-tracking 2>/dev/null
  ```

  Wait for it with `apify runs wait RUN_ID --json --user-agent apify-awesome-skills/apify-parcel-tracking 2>/dev/null`. A cap below the start fee plus one parcel is refused.

## Failure modes

| What you see | Cause | Fix |
|---|---|---|
| The call prints nothing | The input was refused before the start: a malformed number, too many numbers, or an unknown field | Run once without `2>/dev/null`, read the error, fix the list. Not charged |
| 17TRACK `not_found` in `warnings[]` | No carrier data for the number | Check it for typing errors. For a new label, try again after the first scan |
| 17TRACK `carrier_unresolved` | Several carriers fit the number | Ask the user, then pass the carrier's code in `carrier` |
| 17TRACK `carrier_restricted` | 17TRACK does not show this carrier publicly, which is common for USPS | Give the carrier's own page. Asking again seldom helps |
| 17TRACK `skipped` or `pending` above 0 | The run reached its 120-second work budget, or the carrier data was still loading | Run only those numbers again a few minutes later |
| Run `FAILED` with outcome `BLOCKED` | The source refused the lookups | Wait a few minutes and try once more, then give the user the carrier's link |
| DHL `outcome: "empty"` | DHL does not know the number | A 10-digit number can also be Aramex: ask the user |
| Amazon `NOT_FOUND` | The parcel is a retail order, or the label is not scanned yet | Retail orders are visible only in the buyer's *Your Orders* page |
| SPX `unsupported_country` | Thailand and Taiwan are not covered | Try 17TRACK |
| Maersk `noResultsUnconfirmed` | The run ended before the last check | Run those numbers again |
| Maersk `containerNumbersWithBadCheckDigit` | The container number has a typing error | Ask the user to check it |

`warnings[]` masks part of the number (`LX1******89CN`). Match it by the visible start and end.

## Limits to tell the user about

- **USPS:** no dependable route. USPS refuses automated lookups, and 17TRACK refused 10 of 12 USPS numbers in the author's test on 28 December 2026. Do not run them unless the user asks for a try and knows this.
- **FedEx:** go through 17TRACK. The author's separate FedEx Actor is left out on purpose, because FedEx refuses most of its lookups. The scan list of an older parcel can hold only the last scan.
- **Old parcels:** carriers delete their history. Amazon keeps scans for 45 days.
- **Time:** in tests with 1 to 3 numbers, 17TRACK and DHL runs took 30 to 45 seconds and one UPS number about a minute. GOFO, SPX, Aramex and Amazon answer in a few seconds. One Maersk container took about 75 seconds; a number that Maersk does not know takes about 3 minutes.
- **Scan times** are often local to the place of the scan. Do not convert them without a time zone in the data.
