# Actor index — YouTube comment inbox

Prices checked December 30, 2026. Verify the live Actor page before a large run.

| Platform | User intent | Actor ID | Tier | Notes |
|---|---|---|---|---|
| YouTube | Recurring inbox from channels, videos, playlists, watch lists or searches | `forge-data/youtube-comments-scraper` | community | Pay per returned comment or reply, no start fee. Built by Forge Data, the author of this skill. |
| YouTube | One-time export from specific videos | `streamers/youtube-comments-scraper` | apify | Pay per returned comment. Input: `startUrls`, `maxComments`, `sortCommentsBy`, `oldestCommentDate`. Deduplicate repeated exports yourself. |

## Forge Data prices per 1,000 returned comments or replies

| Period | Free | Bronze | Silver | Gold and above |
|---|---:|---:|---:|---:|
| Until January 13, 2027, 17:55 UTC | $0.25 | $0.24 | $0.22 | $0.20 |
| From January 13, 2027, 17:55 UTC | $0.50 | $0.48 | $0.44 | $0.40 |

Filtered comments, previously seen comments in the same monitor, duplicates and failed videos are not charged.

## Alternative price

`streamers/youtube-comments-scraper`: $2.00 per 1,000 comments on Free, $1.50 Bronze, $1.20 Silver, $0.90 Gold. Check its current pricing before running.

The official YouTube Data API is another option for users who already have Google API credentials and want to manage their own quota and saved state. Channel owners can also use YouTube Studio to read and answer comments directly.

## Output fields

| Field | Use |
|---|---|
| `commentId` | Deduplication key |
| `text` | Comment or reply text |
| `videoTitle`, `videoUrl`, `commentUrl`, `threadUrl` | Context and direct links |
| `isReply`, `parentCommentId`, `threadId`, `parentCommentText` | Conversation structure |
| `isNewReply` | New reply on a previously seen thread, in monitoring mode |
| `isCreatorReply`, `authorIsChannelOwner`, `hasCreatorHeart` | Creator participation |
| `likeCount`, `replyCount`, `publishedTimeText`, `publishedAtApprox` | Prioritization; timestamps from YouTube are approximate |
| `replyFetchStatus`, `repliesReceived`, `replyCountNote` | Reply coverage |
