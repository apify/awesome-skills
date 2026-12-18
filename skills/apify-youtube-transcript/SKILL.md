---
name: apify-youtube-transcript
description: Get YouTube transcripts with the Plainprobe YouTube Transcript Actor on Apify, for single videos, playlists, whole channels or search results, as clean text, timestamped segments and RAG-ready chunks with chapters and deep links. Use when the user asks for a YouTube transcript, captions or subtitles (SRT/VTT), wants to summarise, quote or index YouTube videos, asks "what did this video say about X", or wants every recent video of a channel transcribed.
author: Plainprobe
author_url: https://apify.com/plainprobe
metadata:
  category: data-extraction
  keywords: "youtube, transcript, captions, subtitles, srt, vtt, rag, chunks, playlist, channel, video summary"
---

# YouTube Transcripts

Turn YouTube videos, playlists, channels or searches into transcripts an agent can quote and cite.

Built by Plainprobe, the author of the routed Actor (a paid, pay-per-result Actor). No affiliate links.

## Example prompts

Prompts this skill handles:

- "Get the transcript of https://www.youtube.com/watch?v=jNQXAC9IVRw and summarise it"
- "Transcribe the last 5 videos of @3blue1brown and tell me where they mention linear algebra"
- "Find three tutorials about vector databases on YouTube and compare what they recommend"

Out of scope (the boundary):

- "Download this YouTube video as MP4" (no media download; this skill returns text only)
- "Scrape the comments of this video" (use a YouTube comments Actor from the Apify Store instead)

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Workflow

1. Collect the sources: video URLs or IDs, playlist URLs, channel URLs or `@handles`, or plain search queries.
2. Build the input (see below). Keep `maxVideosPerSource` small for channels and searches.
3. Run the Actor. Cost is about $0.002 per transcript returned; videos without a transcript are not charged. Confirm with the user before batches of hundreds of videos.
4. Read the dataset, check each record's `status`, then answer and cite the chunk `url` (it opens the video at that second).

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Transcripts of videos, playlists, channels or searches | `plainprobe/youtube-transcript-ai` | community | Clean text, timestamped segments, RAG chunks with chapters, keyword mentions with timestamps, SRT/VTT |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Input

| Field | Use |
|---|---|
| `videos` | Video URLs or IDs (watch, youtu.be, Shorts, live, embed), playlist URLs, channel URLs or `@handles`, search result URLs |
| `searchQueries` | Plain searches; the top results are transcribed |
| `maxVideosPerSource` | Max videos per playlist, channel or search (default 20, channels newest first) |
| `publishedAfter` | Only videos published since a date (`2026-12-01`) or an age (`7 days`) |
| `preferredLanguages` | Language codes in order of preference (`["en"]`); empty = the spoken language |
| `translateTo` | Translate with YouTube's auto-translate (`"en"`, `"es"`...) |
| `startTime` / `endTime` | Keep only part of the video (`"1:30"`, `"90"`, `"1m30s"`) |
| `searchTerms` | Words or phrases to find; output lists each mention with a link to that second |
| `includeChunks` / `chunkMaxChars` | RAG chunks (default on, 1500 chars) |
| `includeSegments` | Timestamped caption lines (default on) |
| `includeMarkdown`, `includeSrt`, `includeVtt` | Extra formats (default off) |

## Calling the Actor

### Option A: Apify CLI

    apify actors call "plainprobe/youtube-transcript-ai" \
      -i '{"videos": ["https://www.youtube.com/@3blue1brown"], "maxVideosPerSource": 5, "searchTerms": ["linear algebra"]}' \
      --json \
      --user-agent apify-awesome-skills/apify-youtube-transcript \
      2>/dev/null

Then read the results with the run's `defaultDatasetId`:

    apify datasets get-items DATASET_ID --format json \
      --user-agent apify-awesome-skills/apify-youtube-transcript 2>/dev/null

Fetch the full input schema if you need a field not listed above:

    apify actors info "plainprobe/youtube-transcript-ai" --input --json \
      --user-agent apify-awesome-skills/apify-youtube-transcript 2>/dev/null

### Option B: Apify MCP connector

Hosted MCP server at <https://mcp.apify.com>. Add the Actor `plainprobe/youtube-transcript-ai` as a tool. Documented at <https://docs.apify.com/platform/integrations/mcp>.

### Option C: MCP client of your choice (e.g. `mcpc`)

Standalone CLI client. See <https://github.com/apify/mcpc>.

## Output (one record per video)

- `status`: `ok` or a reason (`no_captions`, `private`, `unavailable`, `age_restricted`, `members_only`, `geo_restricted`, `language_unavailable`, `blocked`, `invalid_input`). Only `ok` is charged.
- `videoId`, `title`, `channelName`, `publishDate`, `durationSeconds`, `language`, `captionType` (`manual` or `auto`), `wordCount`.
- `text`: the full transcript as plain text.
- `segments`: `[{start, dur, text}]`.
- `chunks`: `[{index, start, end, chapter, text, charCount, url}]`; `url` opens the video at that second.
- `chapters`, `availableLanguages`, `viewCount`; `matches` and `matchCount` when `searchTerms` is set.

## Troubleshooting

- `status` is `no_captions` → the video has no captions in any language; tell the user, do not invent content.
- `status` is `language_unavailable` → leave `preferredLanguages` empty to get the spoken language, or set `translateTo`.
- A channel returns too many videos → lower `maxVideosPerSource` or set `publishedAfter`.
- Long videos overflow the context → work from `chunks` instead of `text`, and cite each chunk's `url`.
