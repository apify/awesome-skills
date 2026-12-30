---
name: apify-youtube-quote-finder
description: Find where something is said in YouTube videos and answer with quotes and links that open at that second. Searches the captions of specific videos, a playlist, a channel's latest uploads or the top results of a YouTube search, and can follow a channel without paying again for videos already read. Use when the user asks "where does she talk about X", "find the moment he says Y", "which of these videos mention Z", wants a sourced answer or fact check based on YouTube talks, interviews, lectures or podcasts, needs timestamps they can click and verify, or wants to be told when a channel mentions a brand or topic. Not for making subtitles or transcribing videos that have no captions.
author: Plainprobe
author_url: https://github.com/Plainprobe
metadata:
  category: data-extraction
  keywords: "youtube, youtube-search, quote-finder, timestamps, citations, video-research, fact-checking, channel-monitoring, mention-tracking, transcript-search"
---

# YouTube Quote Finder

Answer questions about what was said in YouTube videos, with a quote and a link that opens at the right
second for every claim.

**Author:** Plainprobe. **Disclosure:** `plainprobe/youtube-transcript-ai` is a paid, pay-per-event Actor
built and published by the author. Links carry no affiliate parameters.

## Example prompts

- "In which part of this three-hour lecture does he explain how merges are chosen?"
- "Check the last 10 videos of this channel and quote every time they mention gradient descent."
- "Every Monday, tell me if this channel talked about our product."

Out of scope:

- "Make an SRT file" or "transcribe this video, it has no captions". Use `apify-video-transcripts`, which
  has a speech-to-text fallback. This skill only reads existing captions.

## Prerequisites

- Apify account ([sign up](https://apify.com)), Apify CLI (`npm install -g apify-cli`) and `jq`
- `apify login`, or the `APIFY_TOKEN` environment variable

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Find quotes in captioned videos, playlists, channels or search results | `plainprobe/youtube-transcript-ai` | community | Term search with timestamped links, passages to read, memory between runs |

## Workflow

### 1. Pick the source and set the limit

| The user gives | Input |
|---|---|
| Video links or IDs | `"videos": ["https://www.youtube.com/watch?v=..."]` |
| A playlist or channel | same field, plus `"maxVideosPerSource": 10` |
| Only a topic | `"searchQueries": ["..."]`, plus `"maxVideosPerSource": 5` |

Each transcript returned costs $0.002 on Apify's free plan and less on paid plans (read on 2026-12-23), plus
a start fee of $0.00005 per GB of memory. Videos without captions, private or blocked are not charged. The
worst case is `sources x maxVideosPerSource x price`. The default is 20 videos per source, so always set the
limit yourself, and confirm with the user above 100 videos.

Check the current input schema before building a larger run:

```bash
apify actors info "plainprobe/youtube-transcript-ai" --input --json \
  --user-agent apify-awesome-skills/apify-youtube-quote-finder 2>/dev/null
```

### 2. Choose search terms the way captions spell them

Automatic captions write what they hear. In Andrej Karpathy's tokenizer lecture (`zduSFxRajkE`), searching
"byte pair encoding" returns 0 matches, because the captions say "bite pair". So send several forms in one
run, up to 20 at no extra cost:

- the exact phrase, then its most distinctive short part ("encoding algorithm")
- sound-alikes for names and jargon ("byte pair", "bite pair")
- the abbreviation ("BPE")

### 3. Run it and read the matches

```bash
RUN=$(apify actors call "plainprobe/youtube-transcript-ai" \
  -i '{"videos":["https://www.youtube.com/watch?v=zduSFxRajkE"],"maxVideosPerSource":1,"searchTerms":["byte pair","bite pair","BPE"],"includeSegments":false,"includeDescription":false}' \
  --json --user-agent apify-awesome-skills/apify-youtube-quote-finder 2>/dev/null)

apify datasets get-items "$(echo "$RUN" | jq -r '.storage.defaultDatasetId')" --format json \
  --user-agent apify-awesome-skills/apify-youtube-quote-finder 2>/dev/null > videos.json

jq -r '.[] | "\(.status)\t\(.matchCount // 0)\t\(.title // .url)"' videos.json
jq -r '.[] | select(.status == "ok") | .title as $t | .matches[]? | "\($t)\t\(.context)\t\(.url)"' videos.json
```

`context` is the matched line with its neighbours. `url` already contains the start time.

### 4. When there is no match, read the passages

Zero matches means the words are not in the captions. It does not mean the topic is absent. Look through
`chunks` before saying so. The transcript is already paid for, so do not run the Actor again:

```bash
jq -r '.[] | select(.status == "ok") | .chunks[] | "\(.url)\n\(.text)\n"' videos.json
```

### 5. Answer

- Give each claim its quote and its link. Copy the seconds from the data and never estimate a time.
- Quote the captions as they are, and mark obvious mishearings: "bite [byte] pair encoding".
- Captions do not say who is speaking. In an interview, do not attribute a line unless the text makes it clear.
- List the videos that could not be read, with their `status`. Never count them as "not mentioned".

## Follow a channel

Add a `stateKey` and a date limit. Videos returned under the same key are skipped next time and not charged
again:

```bash
apify actors call "plainprobe/youtube-transcript-ai" \
  -i '{"videos":["https://www.youtube.com/@3blue1brown"],"publishedAfter":"14 days","maxVideosPerSource":10,"stateKey":"3b1b-mentions","searchTerms":["gradient"],"includeSegments":false}' \
  --json --user-agent apify-awesome-skills/apify-youtube-quote-finder 2>/dev/null
```

Use one key per question. Changing `searchTerms` under an old key will not search the older videos again.

## Troubleshooting

- `status: "no_captions"`: nothing to search. Offer `apify-video-transcripts`.
- `status: "blocked"`: YouTube refused this request. Retry only those videos, a few minutes later.
- An empty dataset with a `stateKey`: no new video since the last run. This is a normal result.
- More detail: [references/gotchas.md](references/gotchas.md).
