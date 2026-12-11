# Output: one dataset item per unique Douyin post

A keyword with no matches adds no rows; it isn't stored as a placeholder. The README describes few
fields, so the meanings below go only as far as its real-run sample and the Console labels show. In
Apify Console, the dataset's Overview shows the Keyword, Caption, Author, Author handle, Likes,
Comments, Published and URL columns.

| Field | Meaning |
|---|---|
| `type` | The item type: `video` in the README's sample. |
| `id`, `groupId` | The post ID, and a group ID with the same value in the README's sample. |
| `url`, `shareUrl` | The post's Douyin URL, and a share link. |
| `text` | The full caption, Douyin's own `desc` field, with its trailing hashtags inline. |
| `caption` | A separate, shorter caption field. Both are genuine Douyin fields, not derived. |
| `createTime`, `createDate` | The publish time as a number, and the publish date. In the README's sample, `createTime` is Unix seconds that match `createDate`. The time zone behind `createDate` isn't documented. |
| `region` | A region code: `CN` in the README's sample. |
| `authorMeta` | The creator: `name`, handle (`username`), `id`, `secUid`, bio (`signature`), `verified`, `avatarThumb` (an avatar URL) and `followersCount`. |
| `statistics` | `diggCount` (likes), `commentCount`, `shareCount` and `collectCount` (collects, Douyin's saves). |
| `videoMeta` | `duration` (unit not documented), `width`, `height`, `format`, `hasWatermark`, the cover URLs `cover`, `originCover` and `dynamicCover`, and `playUrl` and `downloadUrl`. The Actor doesn't download the files. |
| `musicMeta` | The sound's `title`, `playUrl` and `isOriginal` flag. |
| `hashtags` | The post's hashtags, each an object with an `id` and a `name`. |
| `searchKeyword`, `inputKeyword` | The keyword that returned the post. Both hold it in the README's sample. |
| `authorMeta.followingCount`, `authorMeta.awemeCount`, `statistics.playCount` | `0` in the README's real-run sample, and not described. Check a run of your own before relying on them, and don't report views from `playCount`. |

## Example: one result (made-up values)

The caption reads "Weekend pour-over coffee"; the creator and sound are invented.

```json
{
  "type": "video",
  "id": "7500000000000000001",
  "groupId": "7500000000000000001",
  "url": "https://www.douyin.com/video/7500000000000000001",
  "shareUrl": "https://www.iesdouyin.com/share/video/7500000000000000001/?…",
  "text": "周末的手冲咖啡 #咖啡 #周末",
  "caption": "周末的手冲咖啡 #咖啡",
  "createTime": 1796731200,
  "createDate": "2026-12-08",
  "region": "CN",
  "authorMeta": {
    "id": "10000000001",
    "secUid": "MS4wLjABAAAAexample",
    "name": "示例创作者",
    "username": "example_creator",
    "signature": "每天一杯咖啡",
    "verified": false,
    "avatarThumb": "https://…",
    "followersCount": 12800,
    "followingCount": 0,
    "awemeCount": 0
  },
  "videoMeta": {
    "duration": 15230,
    "width": 1080,
    "height": 1920,
    "format": "mp4",
    "hasWatermark": true,
    "cover": "https://…",
    "originCover": "https://…",
    "dynamicCover": "https://…",
    "playUrl": "https://…",
    "downloadUrl": "https://…"
  },
  "musicMeta": { "title": "示例原声", "playUrl": "https://…", "isOriginal": true },
  "statistics": { "diggCount": 3400, "commentCount": 120, "shareCount": 45, "collectCount": 210, "playCount": 0 },
  "hashtags": [{ "id": "1000001", "name": "咖啡" }, { "id": "1000002", "name": "周末" }],
  "searchKeyword": "咖啡",
  "inputKeyword": "咖啡"
}
```

## Numbers worth deriving

- **Engagement per post:** `diggCount + commentCount + shareCount + collectCount`.
- **Engagement against audience:** engagement ÷ `authorMeta.followersCount`, which spots small
  creators whose posts outperform. Skip creators with a count of `0`.
- **Keyword or brand comparisons:** each `searchKeyword`'s post count and median engagement. Use the
  median, because one viral post skews the mean. A post that several keywords find is stored once,
  under one keyword, so overlapping keywords undercount.
- **Trend:** posts per `createDate` inside the `publishTime` window. Use it to answer "is this
  growing?"
- **What drives a topic:** the `hashtags`, creators and `musicMeta.title` values that recur.
