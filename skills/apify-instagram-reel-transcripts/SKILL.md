---
name: apify-instagram-reel-transcripts
description: Get transcripts of public Instagram Reels as text with timestamps, SRT/VTT subtitles, on-screen text and an AI hook summary, without logging in. Use when the user wants to read, summarize, quote, search or analyze what is said in Instagram Reels, build a hook swipe file, research competitors' Reels, or transcribe all Reels of a profile (list the Reels first, then transcribe them).
author: Aemon
author_url: https://apify.com/aemon
metadata:
  category: data-extraction
  keywords: "instagram, reels, transcript, subtitles, srt, hook analysis, competitor research, speech to text, whisper"
---

# Instagram Reel transcripts via Apify

Turn public Instagram Reels into text with the Apify Actor `aemon/instagram-reels-transcript-scraper`, and use Apify's own Instagram Reel Scraper (`apify/instagram-reel-scraper`) first when the user starts from a profile.

Author: [Aemon](https://apify.com/aemon). Disclosure: the transcript Actor is built by the author and is paid per result. Links carry no referral code.

## Example prompts

Prompts this skill handles:

- "Get the transcript of this Instagram Reel: https://www.instagram.com/reel/DMflZnXOKUj/"
- "Transcribe the last 20 Reels of @natgeo and list the hooks."
- "Compare how three competitors open their Reels: the hook, the call to action and the topics."

Out of scope (the boundary):

- "Transcribe a private account's Reels" or anything behind a login: only public Reels work.
- "Transcribe this TikTok or YouTube video": use `aemon/video-to-text-for-ai`, which covers TikTok, X, Facebook and YouTube.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- An API token in the environment variable `APIFY_TOKEN`, from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations). Never print the token.
- Either the Apify MCP server (tool `call-actor`) or plain HTTP.

## Workflow

1. Work out what the user has: Reel links, or a profile. The transcript Actor takes Reel links; Instagram shows a profile's posts only to logged-in users, so for a profile, list its Reels first (step 2).
2. For a profile: run `apify/instagram-reel-scraper` with the username in `username` and the number of Reels in `resultsLimit`. Keep the dataset ID of that run.
3. Run `aemon/instagram-reels-transcript-scraper` with the Reel links in `urls`, or with the dataset ID from step 2 in `datasetId` (and `maxDatasetItems` for how many to take). Before a large run, tell the user what it will cost (the Pricing tab of each Actor) and confirm.
4. Deliver the rows: how many succeeded, how many failed and why, and a link to the dataset in Apify Console.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Transcripts of public Reels, from links or from a dataset | `aemon/instagram-reels-transcript-scraper` | community | Text, timestamps, SRT/VTT, on-screen text, AI hook summary |
| List the Reels of a profile | `apify/instagram-reel-scraper` | apify | Turning a username into Reel links |
| TikTok, X, Facebook or YouTube videos | `aemon/video-to-text-for-ai` | community | The same job for other platforms |

## Calling the Actors

Python (field names checked against the Actors' input schemas; not executed here):

```python
import os
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

# Reel links the user already has
run = client.actor("aemon/instagram-reels-transcript-scraper").call(
    run_input={"urls": ["https://www.instagram.com/reel/DMflZnXOKUj/"]}
)

# or: list a profile's Reels first, then transcribe them
listing = client.actor("apify/instagram-reel-scraper").call(
    run_input={"username": ["natgeo"], "resultsLimit": 20}
)
run = client.actor("aemon/instagram-reels-transcript-scraper").call(
    run_input={"datasetId": listing["defaultDatasetId"], "maxDatasetItems": 20}
)

for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(item.get("url"), item.get("status"), (item.get("text") or "")[:80])
```

With the Apify MCP server, call the same Actors with the same inputs.

## Input (most useful fields of the transcript Actor)

| Field | Use |
|---|---|
| `urls` | Public Reel or video post links. Profile links are refused (free error `PROFILE_NOT_SUPPORTED`). |
| `datasetId` | Another run's dataset whose links to transcribe, for example the Reel Scraper's. |
| `maxDatasetItems` | How many links to take from that dataset (default 100). |
| `aiAnalysis` | `true` adds summary, opening hook, key points, call to action, topics, content type and sentiment (extra cost). |
| `extractOnScreenText` | `true` also reads the text shown in the Reel, for Reels with music instead of speech (extra cost). |
| `subtitleFormat` | `none`, `srt` or `vtt`. |
| `translateTo`, `language` | AI translation of the transcript; the spoken language if auto-detection is wrong. |

## Output

One dataset row per link: `status` (`ok` or `error`), `url`, `author`, `caption`, `publishedAt`, `durationSec`, `language`, `transcriptSource`, `hasSpeech`, `text`, `hookText` (the first 5 seconds), `likes`, `views`, `comments`, and, when asked, `segments`, `srt` or `vtt`, `onScreenText`, `aiAnalysis`. A failed link has `errorCode` and `error` and is not charged (`PRIVATE`, `UNAVAILABLE`, `PROFILE_NOT_SUPPORTED`, `NO_AUDIO` and others).

## Price and limits

- Both Actors are paid per result; the current prices are on their Pricing tabs. Failed, private and removed Reels and Reels with no audio track are free. A Reel with music and no speech is not an error: it returns `hasSpeech: false` and an empty `text` at the normal price, so turn on `extractOnScreenText` for those.
- Only public Reels. No Instagram login is used.

## Agent rules

- Quote transcripts faithfully; do not invent lines that are not in `text`.
- Respect the user's budget: start with a small `resultsLimit` or `maxDatasetItems`.
- Do not try to transcribe private accounts or anything that needs a login.
