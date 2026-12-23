# Gotchas

## Cost

- You pay per transcript returned, whether or not a term matches. Narrow the videos, not the terms.
- A `stateKey` remembers videos, not questions. It is stored in the user's own Apify account.
- Keep `videos.json` for follow-up questions. A new run on the same videos is charged again.

## Reading results

| Field | Meaning |
|---|---|
| `status` | `ok` means a transcript was returned. Anything else is not charged, and `error` says why |
| `captionType` | `auto` means speech recognition: expect mishearings of names and jargon |
| `languageMatched` | `false` means another language than the one requested was returned |
| `matches[]` | `term`, `start` (seconds), `text`, `context`, `url` |
| `chunks[]` | Passages of up to 1,500 characters with their own `start` and `end` |

## Languages

`preferredLanguages` defaults to English. For a video in another language, set it (`["es"]`) and write the
search terms in that language too.

## Limits

- An Apify plan limits concurrent runs. Put all videos in one run instead of one run per video.
- `publishedAfter` takes a date (`2026-12-01`) or an age (`14 days`). When YouTube does not give a date,
  `publishDate` is `null` and the video is returned anyway, so an older one can slip in. Tell the user the date
  is unknown instead of calling the video new.
