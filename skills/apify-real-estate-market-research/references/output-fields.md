# Output: one dataset item per unique Realtor.com property

`includeDetails` sets an item's shape: a full property record by default, or a lighter summary.
Missing values are `null` rather than absent, so every item of one shape has the same keys. A
location with no matches adds no rows. A property whose full details can't be loaded comes back as a
summary even in a full-details run, so check `includeDetails` on each item.

The fields below come from the Actor's documented sample, a for-sale condo. Rental and sold records
aren't documented field by field, so check a small sample before relying on a field in those modes.

## Full property record (`includeDetails: true`)

| Field | Meaning |
|---|---|
| `inputSource` | The location or URL from the input that found the property. |
| `includeDetails` | `true` on a full record, `false` on a summary. |
| `id`, `listingId` | The property ID and the listing ID. |
| `permalink`, `url` | The Realtor.com permalink and the full page URL. |
| `status` | The listing status, such as `for_sale`. |
| `listPrice`, `priceReducedAmount` | The list price and the price cut. |
| `listDate` | When the property was listed, in ISO 8601. |
| `lastSoldPrice`, `soldOn` | The last sale price and its date (`YYYY-MM-DD`). The price is often `null`, even for sold homes, because many states, such as Texas, don't disclose sale prices. |
| `name` | A community's name; `null` in the documented condo sample. |
| `type`, `subType` | The property type and sub-type, such as `condos` and `condo`. These aren't the same strings as the `type` input values. |
| `beds`, `baths`, `bathsFull`, `bathsHalf` | Bedrooms, and bathrooms in total, full and half. |
| `sqft`, `lotSqft` | Interior and lot size in square feet. |
| `garage`, `stories`, `yearBuilt` | The garage and stories counts, and the year built. |
| `description` | The listing description. |
| `address` | `street`, `locality` (city), `region` (state), `postalCode`, `county` and `countyFipsCode`. |
| `coordinates` | `latitude` and `longitude`. |
| `photoCount`, `photos` | How many photos the listing has, and their URLs (`href`) with room `tags` such as `exterior`. Image files aren't downloaded. |
| `streetViewUrl` | A signed Street View URL. |
| `flags` | `isNewListing`, `isPriceReduced`, `isPending`, `isContingent`, `isForeclosure`, `isNewConstruction` and `isComingSoon`. |
| `hoaFee` | The HOA fee. |
| `history` | Price and sale events, each with a `date`, an `eventName` such as `Price Changed`, a `price` and a `sourceName`. |
| `taxHistory` | One entry per tax year: the `year`, the `tax`, and an `assessment` with `building`, `land` and `total`. |
| `nearbySchools` | Each with a `name`, `rating`, `levels`, `distance` in miles and `fundingType`. |
| `details` | Detail groups, each with a `category`, a `parentCategory` and `text` lines such as `Bedrooms: 1`. |
| `advertisers` | Listing agents and offices, each with a `name`, `type`, `email`, `href`, `office` and `phones`. |
| `branding` | Listing branding, each with a `type`, `name` and `photo`. |
| `estimates` | Value estimates, each with a `source`, an `estimate` and a `date`. |
| `mls` | The MLS that supplied the listing: `id`, `name`, `listingId` and `type`. |
| `local` | `noise.score`, `flood.score` and `flood.severity`, such as `minimal`. |
| `floorplans` | Floor plans, with `includeFloorplans` on. Only community rentals have them. |
| `units` | Not described in the Actor's documentation, and `null` in its sample. Check a run before relying on it. |

## Summary item (`includeDetails: false`)

| Field | Meaning |
|---|---|
| `inputSource`, `url` | As on a full record. |
| `propertyId` | The property ID, which a full record calls `id`. |
| `price`, `soldPrice` | The listing price and the sale price. `soldPrice` is often `null`, like `lastSoldPrice`, while `price` is still filled in: on a sold home, don't report `price` as the sale price. |
| `beds`, `baths`, `sqft` | Bedrooms, bathrooms and interior size. |
| `location` | `address`, `city`, `state` and `postalCode`. |
| `photos` | Up to 3 photos. |
| `name`, `priceMin`, `priceMax` | On a community rental: its name and price range. |

In Apify Console the dataset also opens in ready-made table views: Overview, Pricing, Property
details, Location, Price history, Tax history, Nearby schools, Agents and Summaries.

## Example: full record (made-up values, trimmed)

```json
{
  "inputSource": "Austin, TX",
  "includeDetails": true,
  "id": "0000000001",
  "listingId": "0000000002",
  "permalink": "123-Example-St_Austin_TX_78701_M00000-00001",
  "url": "https://www.realtor.com/realestateandhomes-detail/123-Example-St_Austin_TX_78701_M00000-00001",
  "status": "for_sale",
  "listPrice": 450000,
  "priceReducedAmount": 5000,
  "listDate": "2026-09-01T15:00:00Z",
  "lastSoldPrice": null,
  "soldOn": "2019-06-14",
  "name": null,
  "type": "condos",
  "subType": "condo",
  "beds": 2,
  "baths": 2,
  "sqft": 1100,
  "yearBuilt": 2015,
  "address": {
    "street": "123 Example St Unit 4",
    "locality": "Austin",
    "region": "TX",
    "postalCode": "78701",
    "county": "Travis"
  },
  "coordinates": { "latitude": 30.26, "longitude": -97.74 },
  "photoCount": 12,
  "photos": [{ "href": "https://example.com/photo-1.jpg", "tags": ["exterior"] }],
  "flags": { "isNewListing": false, "isPriceReduced": true, "isPending": false, "isContingent": false },
  "hoaFee": 300,
  "history": [
    { "date": "2026-09-15", "eventName": "Price Changed", "price": 450000, "sourceName": "Example MLS" }
  ],
  "taxHistory": [
    { "year": 2025, "tax": 7800, "assessment": { "building": 330000, "land": 60000, "total": 390000 } }
  ],
  "nearbySchools": [
    { "name": "Example Elementary School", "rating": 8, "levels": ["elementary"], "distance": 0.5, "fundingType": "public" }
  ],
  "advertisers": [
    {
      "name": "Example Agent",
      "type": "seller",
      "email": "agent@example.com",
      "href": "https://example.com/agent",
      "office": "Example Brokerage",
      "phones": [{ "number": "555-0100", "type": "Mobile" }]
    }
  ],
  "estimates": [{ "source": "Example Estimator", "estimate": 455000, "date": "2026-09-30" }],
  "mls": { "id": "EXMLS", "name": "Example MLS", "listingId": "0000003", "type": "mls" },
  "local": { "noise": { "score": null }, "flood": { "score": 1, "severity": "minimal" } },
  "floorplans": []
}
```

## Example: summary item (made-up values, trimmed)

```json
{
  "inputSource": "Austin, TX",
  "includeDetails": false,
  "propertyId": "0000000001",
  "url": "https://www.realtor.com/realestateandhomes-detail/123-Example-St_Austin_TX_78701_M00000-00001",
  "price": 450000,
  "soldPrice": null,
  "beds": 2,
  "baths": 2,
  "sqft": 1100,
  "location": { "address": "123 Example St Unit 4", "city": "Austin", "state": "TX", "postalCode": "78701" }
}
```

## Example: community rental summary (made-up values, trimmed)

```json
{
  "inputSource": "Austin, TX",
  "includeDetails": false,
  "propertyId": "0000000003",
  "name": "Example Apartments",
  "priceMin": 1200,
  "priceMax": 2400,
  "location": { "address": "456 Example Ave", "city": "Austin", "state": "TX", "postalCode": "78701" }
}
```

## Numbers worth deriving

- **Price per square foot:** `listPrice / sqft`, skipping items without `sqft`. Use the median,
  because a few large or luxury listings skew the mean.
- **Days on market:** today's date minus `listDate`.
- **Price cuts:** `priceReducedAmount`, and as a share of the earlier price,
  `priceReducedAmount / (listPrice + priceReducedAmount)`. `history` dates each change.
- **Sold comps:** the median `lastSoldPrice` where it isn't `null`, next to the count of `null`
  prices, for properties in the subject's bed, bath and size range.
- **Tax context:** the latest `taxHistory` entry's `tax` and `assessment.total`.
- **Area comparison:** per `inputSource`, the count, the median `listPrice` and the median price per
  square foot.
