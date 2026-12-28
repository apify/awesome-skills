# Actor index: apify-parcel-tracking

Inputs, output fields and status values of every routed Actor, read from the live Actors on 28 December 2026. All are pay-per-event, with Apify platform usage included. Fetch the live schema with `--input` before you use a field that is not listed here.

Paid plans: "same" means that the price does not change with the plan; otherwise the GOLD price is shown.

| Actor ID | Covers | Numbers per run | Price per parcel found | Paid plans | Summary record |
|---|---|---|---|---|---|
| `muhammadafzal/17track-package-tracking-scraper` | FedEx, UPS, post and cross-border carriers | 10 | $0.012 | same | `OUTPUT` |
| `muhammadafzal/dhl-package-tracking-scraper` | DHL Express, Parcel, eCommerce, Freight | 10 | $0.020 | $0.017 | `SUMMARY` |
| `muhammadafzal/ups-package-tracking-scraper` | UPS, with ship date, service and signer | 25 | $0.030 | $0.022 | `OUTPUT` |
| `muhammadafzal/amazon-shipping-tracking-scraper` | Amazon Shipping, Multi-Channel Fulfillment | 200 | $0.015 | $0.012 | `OUTPUT` |
| `muhammadafzal/gofo-package-tracking-scraper` | GOFO, GOFO Express | 1,000 | $0.010 | $0.008 | `OUTPUT` |
| `muhammadafzal/spx-express-package-tracking-scraper` | SPX Express in PH, MY, ID, VN, SG, BR | 500 | $0.005 | $0.004 | `OUTPUT` |
| `muhammadafzal/aramex-tracking-scraper` | Aramex outside Australia and New Zealand | 1,000 | $0.010 | $0.008 | `OUTPUT` |
| `muhammadafzal/aramex-australia-nz-tracking-scraper` | Aramex Australia and New Zealand, Fastway labels | 1,000 | $0.010 | $0.008 | `OUTPUT` |
| `muhammadafzal/maersk-container-tracking-scraper` | Maersk containers, bills of lading, bookings | 100 | $0.008 | $0.0064 | `OUTPUT` |
| `muhammadafzal/multi-carrier-package-tracking` | FedEx International Connect (`KOT`, `PRO`) | 25 | $0.040 | $0.032 | `OUTPUT` |

The start fee is $0.005 per run, and $0.00005 for DHL.

## Inputs

All Actors require `trackingNumbers` (array of strings). Useful optional fields:

| Actor | Field | Values |
|---|---|---|
| 17TRACK | `carrier` | `0` = automatic (default); `100003` = FedEx; `7041` = DHL Paket; other codes come from 17TRACK's carrier list |
| Multi-carrier | `carrier` | `auto`, `UPS`, `FedEx`; send `FedEx` for `KOT` and `PRO` numbers |
| Amazon Shipping | `trackerCountry` | `auto` (default), `US`, `GB`, `IN`, `FR`, `IT`, `ES` |
| SPX Express | `country` | `auto` (default) reads the prefix; `PH`, `MY`, `ID`, `BR`, `VN`, `SG` only for numbers without one |
| Aramex Australia and New Zealand | `country` | `auto` (default), `AU`, `NZ` |
| DHL | `recipientPostalCode` | only with a single number, when DHL asks for it |
| GOFO, both Aramex Actors | `includeEvents` | `false` returns the latest scan without the history, at the same price |
| Amazon Shipping | `includeScanHistory` | as above |

## Status values and what they mean

| Meaning | 17TRACK `statusCategory` | DHL `statusCode` | Amazon `status` | GOFO, Aramex `statusCategory` | SPX `status` | UPS, multi-carrier `status` |
|---|---|---|---|---|---|---|
| Label only | `info_received` | `pre-transit` | `LABEL_CREATED` | `label_created` | `PREPARING_TO_SHIP` | `pre_advice` |
| On the way | `in_transit` | `transit` | `IN_TRANSIT` | `picked_up`, `in_transit` | `IN_TRANSIT` | `accepted`, `in_transit`, `delayed` |
| Out for delivery | `out_for_delivery` | `transit`, read `description` | `OUT_FOR_DELIVERY` | `out_for_delivery` | `OUT_FOR_DELIVERY` | `out_for_delivery` |
| Attempt failed | `undelivered` | `failure`, read `description` | `DELIVERY_FAILED` | `delivery_attempted` | `DELIVERY_UNSUCCESSFUL` | `delivery_attempted` |
| Waiting for pickup | `pickup` | read `description` | `AVAILABLE_FOR_PICKUP` | `available_for_collection` | | `ready_for_pickup` |
| Delivered | `delivered` | `delivered` | `DELIVERED` | `delivered` | `DELIVERED` | `delivered` |
| Problem | `alert` | `failure` | `EXCEPTION`, `CANCELLED` | `exception` | `LOST` | `exception` |
| Returning | read `statusDescription` | read `description` | `RETURNING`, `RETURNED` | `returned` | `RETURNED_TO_SENDER` | `returned` |
| No usable answer | `expired`, `not_found`, `unknown` | `unknown` | `UNKNOWN` | `unknown` | `OTHER` | `unknown` |

Maersk uses its own event names in `shipmentStatus`, for example `Gate in`, `Load`, `Vessel departure`, `Vessel arrival`, `Discharge`, `Gate out for delivery`, `Empty container return`. Show them as they are.

## Output fields

- **17TRACK:** `trackingNumber`, `carriers[]`, `status`, `statusCategory`, `statusDescription`, `originCountry`, `destinationCountry`, `estimatedDelivery`, `latestEvent`, `events[]` (`timestamp`, `description`, `location`, `carrier`), `sourceUrl`, `isDemoData`.
- **DHL:** `trackingNumber`, `service`, `productName`, `statusCode`, `status`, `description`, `statusTimestamp`, `currentLocation`, `estimatedDelivery`, `originCity`, `originCountryCode`, `destinationCity`, `destinationCountryCode`, `totalPieces`, `events[]`, `sourceUrl`, `isDemoData`.
- **UPS:** `trackingNumber`, `status`, `statusText`, `delivered`, `deliveredAt`, `deliveredTo`, `receivedBy`, `estimatedDelivery`, `shippedDate`, `service`, `destination`, `lastEvent`, `events[]` (`text`, `location`, `date`, `time`, `dateTime`), `sourceUrl`.
- **Amazon Shipping:** one row per number, also when it is not found: `trackingNumber`, `lookupStatus` (`FOUND`, `HISTORY_EXPIRED`, `NOT_FOUND`), `status`, `isDelivered`, `deliveredAt`, `deliveryLocation`, `expectedDeliveryAt`, `isDelayed`, `lastEvent`, `lastLocation`, `events[]`, `message`, `trackingUrl`.
- **GOFO:** `trackingNumber`, `waybillNumber`, `referenceNumber`, `statusCategory`, `deliveredAt`, `estimatedDelivery`, `lastEventDescription`, `lastEventLocalTime`, `lastEventLocation`, `transitDays`, `events[]`, `sourceUrl`. A `GF` waybill and its `CR` reference are the same parcel: match on both fields.
- **SPX Express:** `trackingNumber`, `country`, `status`, `statusDescription`, `latestEventTime`, `lastKnownLocation`, `deliveredAt`, `failedDeliveryAttempts`, `lastFailureReason`, `transitDays`, `events[]`, `trackingUrl`.
- **Aramex:** `trackingNumber`, `status`, `statusCategory`, `deliveredAt`, `lastEventDescription`, `lastEventDetail`, `lastEventTime`, `lastEventLocation`, `originCity`, `destinationCity`, `returnShipmentNumber`, `events[]`, `sourceUrl`.
- **Aramex Australia and New Zealand:** `trackingNumber`, `country`, `status`, `statusDetail`, `statusCategory`, `deliveredAt`, `estimatedDeliveryDate`, `lastEventTime`, `lastEventLocation`, `callingCardNumbers[]`, `serviceDelayMessage`, `events[]`, `sourceUrl`.
- **Maersk:** `trackingNumber`, `numberType`, `shipmentStatus`, `latestEvent`, `nextEvent`, `origin`, `destination`, `departureDate`, `arrivalDate`, `containers[]` (with `plannedEvents[]`), `trackingUrl`. Event times are local and carry no time zone.
- **Multi-carrier:** `trackingNumber`, `carrier`, `status`, `statusText`, `delivered`, `delayed`, `estimatedDelivery`, `actualDelivery`, `lastEvent`, `events[]`, `sourceUrl`.

## UPS: when to use which

17TRACK is the default for UPS numbers: it costs less and mixes with other carriers. Use `muhammadafzal/ups-package-tracking-scraper` when the user needs the ship date, service, signer or the dated scan history from UPS itself.

Accept a UPS row only when `statusText` is something other than `No Information Available`. In that case UPS showed no tracking data, `status` can still read `out_for_delivery`, and the row is charged. Report the 17TRACK answer instead.
