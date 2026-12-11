# Output: one dataset item per unique TikTok video

A keyword with no matches adds no rows; it isn't stored as a placeholder. The build has no typed
dataset schema, so the fields below follow the README's sample item, which the README calls
illustrative rather than captured output. Check a small run before relying on a field marked
undescribed. In Console, the dataset's Overview shows the ID, URL, Description, Author, Likes, Plays,
Shares and Published columns.

| Field | Meaning |
|---|---|
| `id`, `url` | The video ID and its URL, `https://www.tiktok.com/@<handle>/video/<id>`. |
| `description` | The video's description. |
| `createTime`, `createDate` | The publish time as a number, and the publish date as `YYYY-MM-DD`. The README states neither the unit nor the time zone; in its sample, `createTime` reads as Unix seconds. |
| `authorMeta` | The creator: handle (`name`, as in the URL), display name (`nickname`), `id`, `secUid`, `verified` flag, `followerCount` and an `avatar` URL. `heartCount` and `videoCount` may be `0` for every item. |
| `statistics` | `likeCount`, `commentCount`, `shareCount`, `playCount` and `collectCount`. |
| `videoMeta` | `width`, `height`, `duration` (unit not stated), `coverUrl`, `dynamicCoverUrl`, and a signed `playUrl` that expires within about 24 hours. The files themselves aren't downloaded. |
| `musicMeta` | The sound's `id`, `title`, `author` and `playUrl`. |
| `hashtags` | The video's hashtags as a flat array of strings without `#`, taken from its challenge list. |
| `searchKeyword`, `inputKeyword` | The keyword that returned the video. |
| `region` | Scoped by the `region` input; it isn't the creator's country. The search endpoint doesn't reliably return it, so it may be `null`. |
| `descriptionLanguage`, `awemeType`, `isAiGenerated`, `authorMeta.followingCount`, `videoMeta.ratio` | Undescribed: they appear in the README's sample only. Check a run of your own before relying on them. |

## Example item (made-up values)

```json
{
  "id": "0000000000000000001",
  "url": "https://www.tiktok.com/@example_creator/video/0000000000000000001",
  "description": "Three ways to make cold brew at home #coffee #coldbrew",
  "descriptionLanguage": "en",
  "createTime": 1796482800,
  "createDate": "2026-12-05",
  "awemeType": 0,
  "isAiGenerated": false,
  "region": null,
  "authorMeta": {
    "id": "0000000000000000002",
    "secUid": "MS4wLjABAAAAexample",
    "name": "example_creator",
    "nickname": "Example Creator",
    "followerCount": 12400,
    "followingCount": 180,
    "heartCount": 0,
    "videoCount": 0,
    "verified": false,
    "avatar": "https://p16-sign.tiktokcdn-us.com/…"
  },
  "videoMeta": {
    "width": 1080,
    "height": 1920,
    "ratio": "540p",
    "duration": 38,
    "coverUrl": "https://p16-sign.tiktokcdn-us.com/…",
    "dynamicCoverUrl": "https://p16-sign.tiktokcdn-us.com/…",
    "playUrl": "https://v19-webapp.tiktok.com/…"
  },
  "statistics": {
    "likeCount": 3400,
    "commentCount": 120,
    "shareCount": 85,
    "playCount": 48000,
    "collectCount": 410
  },
  "musicMeta": {
    "id": "0000000000000000003",
    "title": "Example Sound",
    "author": "Example Artist",
    "playUrl": "https://sf16-ies-music.tiktokcdn.com/…"
  },
  "hashtags": ["coffee", "coldbrew"],
  "searchKeyword": "cold brew",
  "inputKeyword": "cold brew"
}
```

## Numbers worth deriving

- **Engagement per video:** `likeCount + commentCount + shareCount + collectCount`. The Actor
  computes no engagement rate; divide by `playCount` for engagement per play.
- **Brand or keyword comparisons:** per `searchKeyword`, the video count and the median plays and
  engagement. Use the median, because one viral video skews the mean. A video that two keywords
  found counts under only one of them.
- **Creator discovery:** group by `authorMeta.name` for each creator's matching videos,
  `followerCount`, `verified` flag and median engagement.
- **Trend:** videos per `createDate` inside the window.
- **What to reuse:** the `hashtags` and sounds (`musicMeta.title` by `musicMeta.author`) that recur.
