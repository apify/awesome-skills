# Input mapping, apify-youtube-research

User phrasing → input fields, per Actor. Field names, defaults and limits are taken from each Actor's input schema. Fetch the live one if in doubt: `apify actors info "<actor-id>" --input --user-agent apify-awesome-skills/apify-youtube-research 2>/dev/null`.

## Transcript API and Channel Transcripts

`stonebridgeapi/youtube-transcript-api` and `stonebridgeapi/youtube-channel-transcripts` have the same fields, except that `translateTo` exists only on the Transcript API and the `maxVideosPerSource` default differs.

| Field | Type | Default | Meaning |
|---|---|---|---|
| `videos` | array of strings | (required on Channel Transcripts) | Video links or IDs, channel links, playlist links, mixed. Duplicates removed. |
| `maxVideosPerSource` | integer 1 to 20,000 | 100 (Transcript API), 20 (Channel Transcripts) | Videos taken from each channel or playlist link. Channels list newest first. |
| `language` | string | empty (video's default transcript) | `"en"`, `"pt-BR"`, or a preference list `"de, en"`. |
| `fallbackToDefault` | boolean | `true` | No requested language on the video: `true` returns the default transcript (charged, `requestedLanguageFound: false`); `false` returns `status: "no_transcript"` (free). |
| `translateTo` (Transcript API only) | string | empty | One language code, such as `"es"`. Returns the video's own captions in that language when it has them, otherwise a machine translation; no extra charge. Adds `translationStatus`, plus `originalText` and `originalLanguage` when it was translated. |
| `preferManualCaptions` | boolean | `true` | Human-made captions over auto-generated ones in the same language. |
| `outputFormat` | `segments`, `srt`, `vtt`, `text`, `all` | `segments` | `text` is always included on `ok` rows; this picks what is added. |
| `subtitleMaxChars` | integer 20 to 500 | 84 | Longest SRT/VTT cue. |
| `includeMetadata` | boolean | `true` | Adds `title`, `channelName`, `channelUrl`, `thumbnailUrl`. |
| `includeChapters` | boolean | `true` | Adds `chapters[]` when the video has chapters. |
| `maxConcurrency` | integer 1 to 32 | 8 | Videos fetched in parallel. |

| User intent | Input |
|---|---|
| "transcript of this video" | `"videos": ["<url or id>"]` |
| "with timestamps" | `"outputFormat": "segments"` (default) |
| "just the text" / summary / LLM input | `"outputFormat": "text"` |
| "as SRT" / "as subtitles" / "VTT" | `"outputFormat": "srt"` or `"vtt"`; `"subtitleMaxChars": 42` for short on-screen lines |
| "everything" | `"outputFormat": "all"` |
| "in Spanish, else English" | `"language": "es, en"` |
| "only if it exists in German" | `"language": "de", "fallbackToDefault": false` |
| "the whole channel" | `"videos": ["https://www.youtube.com/@name"], "maxVideosPerSource": <N>` |
| "only long videos" / "only Shorts" / "only streams" | append `/videos`, `/shorts` or `/streams` to the channel link |
| "this playlist" | `"videos": ["https://www.youtube.com/playlist?list=<id>"]` |

Example, a course playlist with timestamps for a RAG index:

```json
{
  "videos": ["https://www.youtube.com/playlist?list=PLAYLIST_ID"],
  "maxVideosPerSource": 200,
  "language": "en",
  "outputFormat": "segments",
  "includeChapters": true
}
```

## Search

`stonebridgeapi/youtube-search-scraper`

| Field | Type | Default | Meaning |
|---|---|---|---|
| `queries` | array of strings | (required) | One search per entry, as typed in the YouTube search box. |
| `maxResultsPerQuery` | integer 1 to 2,000 | 50 | Videos per query. |
| `includeTranscripts` | boolean | `false` | Adds each video's transcript to its row. |
| `sortBy` | `relevance`, `views` | `relevance` | There is no sort by upload date. |
| `uploadDate` | `any`, `hour`, `today`, `week`, `month`, `year` | `any` | Upload window. |
| `duration` | `any`, `short`, `medium`, `long` | `any` | Under 4 min, 4 to 20 min, over 20 min. |
| `onlyWithCaptions` | boolean | `false` | Only videos with captions. Pair with `includeTranscripts`. |
| `videoType` | `videos`, `shorts`, `all` | `videos` | What to search for. |
| `includeDetails` | boolean | `false` | Adds exact likes, comment count, exact upload time, full description, tags, category, subscribers and channel totals to every row. No extra charge. |
| `features` | array of `hd`, `4k`, `hdr`, `360`, `vr180`, `3d`, `location` | `[]` | Only videos that have all of them. |
| `onlyLive` | boolean | `false` | Only streams live right now. |
| `onlyCreativeCommons` | boolean | `false` | Only Creative Commons videos. |
| `transcriptLanguage` | string | empty | `"en"` or `"de, en"`. Always falls back to the default transcript. |
| `transcriptFormat` | `text`, `segments`, `srt`, `vtt`, `all` | `text` | What is added next to `transcript`. |
| `maxConcurrency` | integer 1 to 32 | 8 | Parallel requests. |

| User intent | Input |
|---|---|
| "search YouTube for X" | `"queries": ["X"]` |
| "what's new this week on X" | `"uploadDate": "week"` |
| "most viewed videos about X" | `"sortBy": "views"` |
| "long-form only" | `"duration": "long"` |
| "and what they say" | `"includeTranscripts": true, "onlyWithCaptions": true` |
| "with timestamps" | `"transcriptFormat": "segments"` |
| "videos I can reuse" | `"onlyCreativeCommons": true` |
| "with likes, upload times and tags" | `"includeDetails": true` |
| "only 4K" | `"features": ["4k"]` |
| "Shorts about X" | `"videoType": "shorts", "includeDetails": true` |

Example, topic research in one run:

```json
{
  "queries": ["claude code review", "cursor vs claude code"],
  "maxResultsPerQuery": 20,
  "uploadDate": "month",
  "sortBy": "views",
  "includeTranscripts": true,
  "onlyWithCaptions": true,
  "transcriptLanguage": "en"
}
```

Upper bound: 2 × 20 × ($0.0015 + $0.002) = $0.14.

## Comments

`stonebridgeapi/youtube-comments-scraper`

| Field | Type | Default | Meaning |
|---|---|---|---|
| `videos` | array of strings | (required) | Video links or IDs only. |
| `maxComments` | integer 1 to 100,000 | 100 | Per video, replies included. |
| `sortBy` | `top`, `newest` | `top` | Same order as on YouTube. |
| `includeReplies` | boolean | `false` | Replies follow their parent comment. |
| `maxRepliesPerComment` | integer 1 to 10,000 | 20 | Used when replies are on. |
| `maxConcurrency` | integer 1 to 16 | 4 | Videos processed in parallel. |

| User intent | Input |
|---|---|
| "top comments" | `"sortBy": "top"` |
| "latest comments" / moderation / monitoring | `"sortBy": "newest"` with a small `maxComments` on a schedule |
| "with replies" / "full threads" | `"includeReplies": true, "maxRepliesPerComment": <N>` |
| "every comment" | `"maxComments": 100000` (estimate first: up to $100 per video) |

Example, giveaway export with replies:

```json
{
  "videos": ["https://www.youtube.com/watch?v=VIDEO_ID"],
  "maxComments": 5000,
  "sortBy": "newest",
  "includeReplies": true,
  "maxRepliesPerComment": 50
}
```

Upper bound: 5,000 × $0.001 = $5.00.

## Video Details

`stonebridgeapi/youtube-video-details-scraper`

| Field | Type | Default | Meaning |
|---|---|---|---|
| `videos` | array of strings | (required) | Video links or IDs, channel links, playlist links. |
| `maxVideosPerSource` | integer 1 to 20,000 | 100 | Videos taken from each channel or playlist link. |
| `sortBy` | `newest`, `popular`, `oldest` | `newest` | Channel links only: which videos come first. |
| `publishedAfter` | string | empty | `"2026-12-01"` or `"30 days"`. Channel and playlist links: older videos are left out and not charged. |
| `includeTranscripts` | boolean | `false` | Adds each video's transcript to its row. |
| `transcriptLanguage` | string | empty | `"en"` or `"de, en"`. Always falls back to the default transcript. |
| `transcriptFormat` | `text`, `segments`, `srt`, `vtt`, `all` | `text` | What is added next to `transcript`. |
| `maxConcurrency` | integer 1 to 32 | 8 | Parallel requests. |

| User intent | Input |
|---|---|
| "views and likes of these videos" | `"videos": [<urls>]` |
| "every video on this channel with stats" | `"videos": ["https://www.youtube.com/@name/videos"], "maxVideosPerSource": <N>` |
| "stats and transcripts together" | `"includeTranscripts": true` |
| "this channel's best videos" | `"sortBy": "popular", "maxVideosPerSource": 10` |
| "what they posted this month" | `"publishedAfter": "30 days"` |
| "their best videos this year" | `"sortBy": "popular", "publishedAfter": "2026-01-01"` |
| "their first videos" | `"sortBy": "oldest"` |
| "clean up this spreadsheet of links" | `"videos": [<column of links>]` |

Example, channel stats for the 100 newest long-form videos:

```json
{
  "videos": ["https://www.youtube.com/@name/videos"],
  "maxVideosPerSource": 100
}
```

Upper bound: 100 × $0.0015 = $0.15.

## YouTube Scraper (maintained by Apify)

`streamers/youtube-scraper`. The fields this skill uses:

| Field | Type | Default | Meaning |
|---|---|---|---|
| `searchQueries` | array of strings | (none) | Search phrases. Ignored when `startUrls` is set. |
| `startUrls` | array of `{ "url": "..." }` | `[]` | Channel, playlist, video or search page links. |
| `maxResults` | integer | 0 | Regular videos per search phrase or channel. Set it on search and channel runs; the run fails when this and the two limits below are all 0. For only Shorts or only streams, leave it at 0 and set the matching limit below. |
| `maxResultsShorts`, `maxResultStreams` | integer | 0 | Separate caps for Shorts and streams. At 0 none are returned. |
| `oldestPostDate` | string | (none) | Channel links only: `"2026-12-15"` or `"30 days"`. Adds the `date-filter` charge. |
| `sortVideosBy` | `NEWEST`, `POPULAR`, `OLDEST` | (none) | Channel links only. |
| `dateFilter` | `hour`, `today`, `week`, `month`, `year` | (none) | Search upload window. |
| `sortingOrder` | `relevance`, `rating`, `date`, `views` | (none) | Search order. |
| `lengthFilter` | `under4`, `between420`, `plus20` | (none) | Search, video length in minutes. |
| `hasSubtitles` | boolean | (none) | Search, only videos with captions. |
| `isHD`, `is4K`, `isHDR`, `is360`, `hasLocation` | boolean | (none) | Search filters. |
| `transcriptionAndSubtitle` | `NONE`, `ALWAYS_SUBTITLES`, `TRANSCRIPTION_AS_FALLBACK`, `ALWAYS_TRANSCRIBE` | `NONE` | `ALWAYS_SUBTITLES` adds existing captions in `subtitles[]` at no extra event charge. The last two use speech-to-text at $0.048 per started minute of video; the text is a plain-text file linked in `transcriptionUrl`. |
| `subtitlesLanguage` | `any`, `en`, `de`, `es`, `fr`, `it`, `ja`, `ko`, `nl`, `pt`, `ru` | `en` | Language of the captions. |
| `subtitlesFormat` | `srt`, `vtt`, `xml`, `plaintext` | `srt` | Format of the captions. |

Example, a channel's 10 newest videos with captions, and speech-to-text where there are none:

```json
{
  "startUrls": [{ "url": "https://www.youtube.com/@name/videos" }],
  "maxResults": 10,
  "sortVideosBy": "NEWEST",
  "transcriptionAndSubtitle": "TRANSCRIPTION_AS_FALLBACK"
}
```

Rows: 10 × $0.004 = $0.04. Speech-to-text: if none of them had captions and each ran 15 minutes, 150 × $0.048 = $7.20 more. Confirm first.
