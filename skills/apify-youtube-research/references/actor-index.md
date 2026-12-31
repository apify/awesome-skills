# Actor index, apify-youtube-research

Routing table for the Actors this skill uses. The five `stonebridgeapi/*` Actors are built and published by the skill author, Stonebridge API; `streamers/youtube-scraper` is maintained by Apify. All are paid per event. Prices are Store list prices at the time of writing; confirm with `apify actors info "<actor-id>" --json --user-agent apify-awesome-skills/apify-youtube-research 2>/dev/null` (look at `pricingInfos`).

| Platform | User intent | Actor ID | Tier | Notes |
|----------|-------------|----------|------|-------|
| YouTube | Transcript of videos the user names (also accepts channel and playlist links) | `stonebridgeapi/youtube-transcript-api` | community | Pay per event. `transcript` $0.002, only for `status: "ok"` rows. No start fee. `maxVideosPerSource` default 100, max 20,000. Output: text, segments, SRT, VTT, chapters. |
| YouTube | Every transcript from a channel or playlist | `stonebridgeapi/youtube-channel-transcripts` | community | Same output and price as the Transcript API, without `translateTo`. `videos` is required. `maxVideosPerSource` default 20, max 20,000. |
| YouTube | Videos for a search phrase, with optional likes, comment count, exact upload time, full description, tags, channel totals and transcript per result | `stonebridgeapi/youtube-search-scraper` | community | Pay per event. `search-result` $0.0015 per row; `transcript` $0.002 per row with `transcriptStatus: "ok"` when `includeTranscripts` is on. `includeDetails` adds no charge. Videos, Shorts or both (`videoType`). Filters: upload date, length, captions, HD, 4K, HDR, 360°, VR180, 3D, location, live, Creative Commons. `maxResultsPerQuery` default 50, max 2,000. |
| YouTube | Comments and replies on videos | `stonebridgeapi/youtube-comments-scraper` | community | Pay per event. `comment` $0.001 per comment or reply. `maxComments` per video, default 100, max 100,000, replies included. Video links only. |
| YouTube | Views, likes, exact upload time, length, description, tags, category, comment count, subscribers and channel totals (views, videos, join date); for videos or a whole channel or playlist; a channel's most viewed, oldest or recent videos | `stonebridgeapi/youtube-video-details-scraper` | community | Pay per event. `video` $0.0015 per `status: "ok"` row; `transcript` $0.002 when `includeTranscripts` is on and one comes back. `maxVideosPerSource` default 100, max 20,000. Videos left out by `publishedAfter` are not charged. |
| YouTube | Search results or channel videos with speech-to-text in the same run for the videos without captions; the channel's country on channel runs | `streamers/youtube-scraper` | apify | Pay per event. `result` $0.004 per video; `date-filter` $0.0013 more per video when a channel date range is set. It can add a video's existing captions at no extra event charge (`transcriptionAndSubtitle: "ALWAYS_SUBTITLES"`, ten languages); speech-to-text is a separate add-on, `transcribeMinute` $0.048 per started minute of video, and comes back as a link in `transcriptionUrl`. For timestamped segments as JSON, chapters, a language preference list, translation, or a charge only when a transcript comes back, use the transcript Actors above. |

## Tier prices

The list price above is the Free plan price. Higher Apify plans pay less per event:

| Event | Free | Bronze | Silver | Gold |
|---|---|---|---|---|
| `transcript` (Transcript API, Channel Transcripts) | $0.002 | $0.0019 | $0.0018 | $0.0016 |
| `transcript` (Search, Video Details) | $0.002 | $0.0015 | $0.0012 | $0.001 |
| `search-result` | $0.0015 | $0.001425 | $0.00135 | $0.0012 |
| `video` | $0.0015 | $0.001425 | $0.00135 | $0.0012 |
| `comment` | $0.001 | $0.00095 | $0.0009 | $0.0008 |
| `result` (`streamers/youtube-scraper`) | $0.004 | $0.003 | $0.0026 | $0.0024 |
| `date-filter` (`streamers/youtube-scraper`) | $0.0013 | $0.001 | $0.0008 | $0.0006 |
| `transcribeMinute` (`streamers/youtube-scraper`) | $0.048 | $0.041 | $0.033 | $0.027 |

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
- Listing a channel's videos with numbers: Video Details. Listing is free; each video row is charged. For a period, set `publishedAfter`; for the most viewed or oldest videos, set `sortBy`. Every row has the exact upload time and the channel's totals.
- Search: the Search Actor, with `includeDetails` when likes, comment counts, upload times, tags or channel totals are needed.
- Search or channel videos with captions: Search or Video Details with `includeTranscripts: true`. A row with its transcript costs $0.0035, $0.00293, $0.00255 and $0.0022 on Free, Bronze, Silver and Gold, and only the row is charged when a video has no captions. `streamers/youtube-scraper` costs $0.004, $0.003, $0.0026 and $0.0024 for every row, captions included.
- Search or channel videos where many have no captions and the words are still wanted: `streamers/youtube-scraper` with `"transcriptionAndSubtitle": "TRANSCRIPTION_AS_FALLBACK"`, charged per minute of video; confirm the estimate first. For single videos without captions, use the `apify-video-transcripts` skill.

## How to extend

1. Fetch a live input schema: `apify actors info "stonebridgeapi/youtube-video-details-scraper" --input --user-agent apify-awesome-skills/apify-youtube-research 2>/dev/null`
2. Add a row above with the user intent that should trigger it.
