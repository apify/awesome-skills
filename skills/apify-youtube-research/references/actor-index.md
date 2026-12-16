# Actor index, apify-youtube-research

Routing table for the five Actors this skill uses. All five are built and published by the skill author, Stonebridge API, and are paid per event. Prices are Store list prices at the time of writing; confirm with `apify actors info "<actor-id>" --json --user-agent apify-awesome-skills/apify-youtube-research 2>/dev/null` (look at `pricingInfos`).

| Platform | User intent | Actor ID | Tier | Notes |
|----------|-------------|----------|------|-------|
| YouTube | Transcript of videos the user names (also accepts channel and playlist links) | `stonebridgeapi/youtube-transcript-api` | community | Pay per event. `transcript` $0.002, only for `status: "ok"` rows. No start fee. `maxVideosPerSource` default 100, max 20,000. Output: text, segments, SRT, VTT, chapters. |
| YouTube | Every transcript from a channel or playlist | `stonebridgeapi/youtube-channel-transcripts` | community | Same code and price as the Transcript API. `videos` is required. `maxVideosPerSource` default 20, max 20,000. |
| YouTube | Videos for a search phrase, with optional transcript per result | `stonebridgeapi/youtube-search-scraper` | community | Pay per event. `search-result` $0.0015 per row; `transcript` $0.002 per row with `transcriptStatus: "ok"` when `includeTranscripts` is on. `maxResultsPerQuery` default 50, max 2,000. |
| YouTube | Comments and replies on videos | `stonebridgeapi/youtube-comments-scraper` | community | Pay per event. `comment` $0.001 per comment or reply. `maxComments` per video, default 100, max 100,000, replies included. Video links only. |
| YouTube | Views, likes, publish date, length, description, hashtags, comment count, subscribers; for videos or a whole channel or playlist | `stonebridgeapi/youtube-video-details-scraper` | community | Pay per event. `video` $0.0015 per `status: "ok"` row; `transcript` $0.002 when `includeTranscripts` is on and one comes back. `maxVideosPerSource` default 100, max 20,000. No tags, no category, no upload time. |

## Tier prices

The list price above is the Free plan price. Higher Apify plans pay less per event:

| Event | Free | Bronze | Silver | Gold |
|---|---|---|---|---|
| `transcript` | $0.002 | $0.0019 | $0.0018 | $0.0016 |
| `search-result` | $0.0015 | $0.001425 | $0.00135 | $0.0012 |
| `video` | $0.0015 | $0.001425 | $0.00135 | $0.0012 |
| `comment` | $0.001 | $0.00095 | $0.0009 | $0.0008 |

Platform compute is not billed separately on these pay-per-event Actors.

## What each Actor accepts in `videos`

| Input form | Transcript API | Channel Transcripts | Video Details | Comments |
|---|---|---|---|---|
| 11-character video ID, `watch?v=`, `youtu.be/`, `/shorts/`, `/live/`, `/embed/`, `m.` and `music.` hosts | yes | yes | yes | yes |
| Channel: `@handle`, `https://www.youtube.com/@handle`, `/channel/UC...`, `/c/...`, `/user/...`, a bare `UC...` ID | yes | yes | yes | no (error row, free) |
| Channel tab suffix `/videos`, `/shorts`, `/streams` | yes | yes | yes | no |
| Playlist: `playlist?list=...` or a bare playlist ID | yes | yes | yes | no |

Search takes `queries` (plain search phrases), not links.

## Choosing between overlapping Actors

- Transcripts for a channel: Channel Transcripts, or Video Details with `includeTranscripts: true` when the stats are wanted too. The second costs $0.0015 more per video but saves a run.
- Transcripts for search results: Search with `includeTranscripts: true` in one run, rather than Search then the Transcript API.
- Listing a channel's videos with numbers: Video Details. Listing is free; each video row is charged.

## How to extend

1. Fetch a live input schema: `apify actors info "stonebridgeapi/youtube-video-details-scraper" --input --user-agent apify-awesome-skills/apify-youtube-research 2>/dev/null`
2. Add a row above with the user intent that should trigger it.
