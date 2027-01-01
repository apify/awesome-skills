---
name: apify-podcast-sponsor-research
description: >-
  Find out who sponsors a podcast and what the hosts offer in the ad reads. Takes Apple Podcasts, Spotify or
  Deezer show or episode links, or RSS feeds, transcribes the newest episodes or those since a date, and
  returns per episode the sponsor brands with the offer, promo code or URL that was said, plus the second in
  the episode where each brand is named. Use when the user asks "who sponsors this podcast", "which brands
  advertise on these shows", "what promo codes do they read", wants a list of a show's advertisers before
  pitching it for a sponsorship, wants to compare which brands buy ads across several shows in a niche, or
  wants a weekly check of new sponsors on a watch list of shows. Audio podcasts only: not for YouTube videos,
  and it does not find shows by topic or report audience size.
author: Aemon
author_url: https://github.com/aemon-cz
metadata:
  category: data-extraction
  keywords: "podcast-sponsors, podcast-advertising, sponsor-research, ad-reads, promo-codes, podcast-transcript, apple-podcasts, spotify-podcasts, rss-feed, sponsorship-pitch"
---

# Podcast Sponsor Research

List the brands that advertise on a podcast, with the offer or promo code from each ad read and a
timestamp you can check.

**Author:** Aemon. **Disclosure:** `aemon/podcast-audio-to-text` is a paid, pay-per-event Actor built
and published by the author. Links carry no affiliate or referral parameters.

## Example prompts

Prompts this skill handles:

- "Which brands sponsored the last 5 episodes of these three podcasts, and what codes did the hosts read?"
- "I want to pitch this show to sponsors. Who advertises there now?"
- "Every Monday, tell me about new sponsors on these 4 shows."

Out of scope (the boundary):

- "Who sponsors this YouTube channel?" Video podcasts on YouTube go elsewhere: `apify-youtube-quote-finder`
  can search a channel's captions for "sponsored by", and `apify-video-transcripts` transcribes them.
- "Find podcasts about fintech" or "how many listeners does it have": this skill starts from show links and
  sees only what is said in the audio.

## Prerequisites

- Apify account ([sign up](https://apify.com)), Apify CLI (`npm install -g apify-cli`) and `jq`
- `apify login`, or the `APIFY_TOKEN` environment variable

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Sponsors and offers from podcast episodes | `aemon/podcast-audio-to-text` | community | Apple Podcasts, Spotify, Deezer and RSS links; whole shows or single episodes; transcript plus an AI summary that lists the sponsors |

## Workflow

### 1. Collect the shows and set the limits

| The user gives | Input |
|---|---|
| Show links (Apple Podcasts, Spotify, Deezer) or RSS feeds | `"urls": [...]`, plus `"maxEpisodesPerPodcast": 5` (default 3, the newest episodes) |
| "since October" | add `"publishedAfter": "2026-10-01"`: older episodes are skipped and not charged |
| Single episode links | `"urls": [...]`: one result per link |

Always set `"aiSummary": true`: the sponsors are in the AI summary. Keep `includeSegments` at its default
`true`: the timestamps in step 4 come from the segments.

Spotify and Deezer audio is never downloaded. The Actor finds the same episode in the show's public RSS
feed. A Spotify exclusive with no public feed comes back as `SPOTIFY_EXCLUSIVE`, uncharged.

Check the current input schema before building a larger run:

```bash
apify actors info "aemon/podcast-audio-to-text" --input --json \
  --user-agent apify-awesome-skills/apify-podcast-sponsor-research 2>/dev/null
```

### 2. Estimate the cost, then cap it

The price is per minute of audio, not per episode, so long shows cost more. Read live on 2026-12-30:

| Event | Free plan | Paid plans |
|---|---|---|
| Transcribed audio, per started minute | $0.004 | $0.00375 down to $0.00325 |
| AI summary (with the sponsors), per episode | $0.01 | $0.01 |
| Actor start, per run | $0.00005 | $0.00005 |

Estimate = shows × episodes × average minutes × the minute price + episodes × $0.01. Five shows × 3
one-hour episodes are about $3.75 on the free plan. Tell the user the estimate; ask before going above
$5. Unavailable, removed, skipped and failed episodes are free. If the AI summary fails, the transcript
is still delivered and the summary is not charged.

Three limits, all worth setting:

- `maxEpisodesPerPodcast` and `publishedAfter` (step 1);
- `maxDurationMinutes`: longer episodes are skipped and not charged (default 240);
- a hard dollar cap on the run. `apify actors call` has no cost-cap flag, so for anything larger than a
  test, start the run through the API with `maxTotalChargeUsd`:

```bash
apify api POST "acts/aemon~podcast-audio-to-text/runs" \
  -p '{"maxTotalChargeUsd":5}' \
  -d '{"urls":["https://podcasts.apple.com/us/podcast/up-first-from-npr/id1222114325"],"maxEpisodesPerPodcast":3,"aiSummary":true}' \
  --user-agent apify-awesome-skills/apify-podcast-sponsor-research
```

It answers at once with `data.id` and `data.defaultDatasetId`. Wait for the end with
`apify api GET "actor-runs/RUN_ID" -p '{"waitForFinish":60}'` until `status` is `SUCCEEDED`. If it becomes
`FAILED`, `ABORTED` or `TIMED-OUT`, stop and report that instead of starting again. If the answer to the start is
lost, look at the list of runs before you start again: the run may already be going.

Re-read the price before quoting it. The public Actor record needs no token; take the last entry of
`pricingInfos`, and check that its `startedAt` is not in the future:

```bash
curl -s "https://api.apify.com/v2/acts/aemon~podcast-audio-to-text" | jq '.data.pricingInfos[-1]'
```

### 3. Run it and save the rows

```bash
RUN=$(apify actors call "aemon/podcast-audio-to-text" \
  -i '{"urls":["https://podcasts.apple.com/us/podcast/up-first-from-npr/id1222114325"],"maxEpisodesPerPodcast":1,"aiSummary":true}' \
  --json --user-agent apify-awesome-skills/apify-podcast-sponsor-research 2>/dev/null)

apify datasets get-items "$(echo "$RUN" | jq -r '.storage.defaultDatasetId')" --format json \
  --user-agent apify-awesome-skills/apify-podcast-sponsor-research 2>/dev/null > episodes.json
```

On Apify CLI versions before 1.6.3 the dataset ID is `.defaultDatasetId`. Save the file once and work from
disk: each `get-items` call downloads the whole dataset again.

### 4. Read the sponsors and find where each one is said

`aiSummary.sponsors` is a list of `{"name", "offer"}`. `offer` holds the offer, promo code or URL that was
said, or `null` when none was.

```bash
jq -r '.[] | select(.status == "ok") | . as $e | (.aiSummary.sponsors // [])[] | .name as $n
  | ([$e.segments[]? | select(.text | ascii_downcase | contains($n | ascii_downcase))][0].start // "not found") as $at
  | [($e.podcastTitle // ""), ($e.episodeTitle // ""), ($e.publishedAt // "")[0:10], $n, (.offer // ""), ($at | tostring)] | @tsv' episodes.json
```

The last column is the second of the first segment that names the brand. "not found" means the name is
written differently in the transcript ("Angi" and "Angie"). Search `text` for a shorter form before you
report the sponsor.

### 5. Check before you answer

- The sponsor list is written by an AI from the transcript and the episode description. Report a brand only
  when its name is also in `text` or `segments`. Mark the rest "named by the summary, not found in the
  transcript".
- Addresses and promo codes are written down by ear. Check each one against the transcript, where it is
  often said twice, before you quote it.
- On long episodes the summary may miss a mid-roll read: when a transcript is too long for one prompt, the
  summary reads a thinned-out version of it. For episodes over about 90 minutes, also search `segments`
  for ad-read phrases: "sponsored by", "brought to you by", "promo code", "use code".
- Show notes often list sponsors too: `description` holds the episode description as plain text.

### 6. Answer

Group by brand across shows (which brands buy on several shows), or by show (who advertises here). For
each row give the show, the episode date, the brand, the offer or code as said, and the timestamp. Then
list every row that did not deliver, with its `errorCode`, and never count those episodes as "no sponsors".

## Follow a list of shows

There is no memory between runs, so pass the date of the last run as `publishedAfter`. Older episodes are
skipped and not charged. Save the input as an Apify **Task**, give it a weekly schedule, and update
`publishedAfter` each time. A schedule without `publishedAfter` transcribes, and charges, the same newest
episodes again on every run.

## Output fields

One row per episode: `status`, `podcastTitle`, `podcastAuthor`, `episodeTitle`, `episodeUrl`, `audioUrl`,
`publishedAt`, `durationSec`, `description`, `language`, `hasSpeech`, `text`, `wordCount`, `segments`
(`[{start, end, text}]` in seconds), and `aiSummary` with `summary`, `keyPoints`, `chapters`, `chaptersText`,
`topics`, `people`, `quotes` and `sponsors`. A failed row has `status: "error"`, an `errorCode` and an `error`
message.

## Troubleshooting

- `SPOTIFY_EXCLUSIVE`: the show has no public RSS feed. Nothing to recover; not charged.
- `EPISODE_NOT_FOUND` or `UNAVAILABLE`: the episode could not be matched or was removed. Try the show's
  Apple Podcasts link or its RSS feed instead.
- `TOO_LONG`: longer than `maxDurationMinutes`. Raise it only after re-estimating the cost.
- `NO_AUDIO`: the link has no audio to transcribe.
- An `ok` row with `aiSummary: null`: read `aiSummaryError`. Either the summary failed or the run hit its
  spending limit ("Skipped: the spending limit for this run was reached."). It was not charged. The
  transcript is there; search it with the phrases in step 5.
- An empty `sponsors` list: no ad read was found in what the summary read. On long episodes, run the
  step 5 search before you report "no sponsors".
- Auth error: `apify login`, or set `APIFY_TOKEN`.
