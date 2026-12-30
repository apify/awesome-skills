# Actor Index & Verified Output Fields

All routed Actors below are public, pure-HTTP Actors published by `adpulse` (the skill author) with zero headless browser overhead.

## 1. `adpulse/google-ads-transparency-fast-scraper`

Store page: [https://apify.com/adpulse/google-ads-transparency-fast-scraper](https://apify.com/adpulse/google-ads-transparency-fast-scraper)

### Mode A: `resultType: "ads"` (Funnel & Creative Teardown)

Key verified dataset fields:

- **Advertiser**: `queryTarget`, `advertiserId`, `advertiserName`, `advertiserCountry`, `advertiserVerified`, `domain`, `approxAdCountLow`, `approxAdCountHigh`
- **Creative & Longevity**: `creativeId`, `format` (`TEXT` | `IMAGE` | `VIDEO`), `firstShownAt`, `lastShownAt`, `activeDays`, `isEvergreenWinner`, `longevityTier`, `transparencyUrl`
- **Copy & Media**: `headline`, `headlines`, `description`, `descriptions`, `callToAction`, `productPrice`, `previewImageUrl`, `youtubeUrl`, `youtubeTitle`, `youtubeChannelName`
- **Funnel, UTMs & Attribution**: `landingUrl`, `cleanLandingUrl`, `landingDomain`, `landingPath`, `utmSource`, `utmMedium`, `utmCampaign`, `utmContent`, `utmTerm`, `trackingStackSignals`, `funnelPageType`, `googleCustomerId`, `adGroupId`
- **EU DSA Reach & Surfaces** (when `includeDetails: true` and ads served in EU/EEA): `platformsShown`, `topRegionsShown`, `euTotalImpressionsLower`, `euTotalImpressionsUpper`

### Mode B: `resultType: "advertisers"` (Bulk B2B Spend Qualification)

Key verified dataset fields:

- `queryTarget`
- `hasActiveGoogleAds` (boolean)
- `advertiserId` (`AR...` or `null`)
- `advertiserLegalName` (verified legal entity name — note: `advertiserName` is only emitted in `ads` mode, not `advertisers` mode)
- `advertiserCountry`, `advertiserVerified`
- `approxAdCountLow`, `approxAdCountHigh`
- `domain`, `transparencyUrl`, `scrapedAt`

## 2. `adpulse/linkedin-ad-library-fast-scraper`

Store page: [https://apify.com/adpulse/linkedin-ad-library-fast-scraper](https://apify.com/adpulse/linkedin-ad-library-fast-scraper)

### Mode A: `resultType: "ads"` (B2B Creative, Thought Leader & ABM Funnel Audit)

Key verified dataset fields:

- **Advertiser & Executive Identity**: `queryTarget`, `adId`, `adUrl`, `advertiserName`, `paidBy`, `isThoughtLeaderAd`, `thoughtLeaderName`, `thoughtLeaderProfileUrl`
- **Format & Media**: `format` (`SINGLE_IMAGE` | `VIDEO` | `CAROUSEL` | `DOCUMENT` | `TEXT` | `SPOTLIGHT`), `headline`, `commentary`, `ctaLabel`, `videoUrl` (direct MP4), `previewImageUrl`, `carouselCards`, `documentMetadata`
- **Funnel, UTMs & ABM Stack**: `cleanLandingUrl`, `utmSource`, `utmMedium`, `utmCampaign`, `trackingStackSignals`, `funnelPageType`
- **Longevity & EU Disclosures**: `startDate`, `endDate`, `activeDays`, `isEvergreenWinner`, `totalImpressionsRange`, `targetingLocations`

### Mode B: `resultType: "advertisers"` (Bulk B2B ABM Spend Qualification)

Key verified dataset fields:

- `queryTarget`
- `hasActiveLinkedInAds` (boolean)
- `totalMatchingAds` (integer)
- `advertiserName`, `advertiserId`, `advertiserUrl`, `paidBy`
- `latestAdId`, `latestAdUrl`, `searchUrl`, `scrapedAt`
