# Output: one dataset item per unique Threads post

Optional fields are missing when Threads doesn't return them. A keyword with no matches, or a
private or unavailable account, adds no rows.

| Field | Meaning |
|---|---|
| `id`, `code`, `url` | The post's ID, shortcode and public URL. |
| `text` | The post's text. |
| `createTime`, `createDate` | The publish time in Unix seconds, and the UTC date. |
| `mediaType` | The kind of post, for example `text`. |
| `authorMeta` | The author's `id`, handle (`name`), `verified` flag, avatar URL and `isPrivate` flag. Keyword results may also carry a display name (`nickname`). |
| `statistics` | `likeCount`, `replyCount`, `repostCount`, `quoteCount` and `shareCount`. |
| `topic` | The post's topic tag, when it has one. |
| `mentions`, `links`, `linkPreview` | The mentioned usernames, the outbound links and a link preview. |
| `mediaMeta` | Media dimensions, an audio flag, and image and video URLs. The URLs are signed and expire, and the files themselves aren't downloaded. |
| `isEdited`, `isReply`, `replyControl`, `replyToUsername` | Whether the post was edited, whether it is a reply, who may reply to it, and the username it replies to. |
| `searchKeyword`, `inputKeyword` | On keyword results: the term that found the post. |
| `inputUsername` | On account results: the account input that found the post. |

## Example: keyword result (made-up values)

```json
{
  "id": "3900123456789012345",
  "code": "ExamplePost",
  "url": "https://www.threads.com/@example_creator/post/ExamplePost",
  "text": "A slow morning, a fresh coffee and a new idea.",
  "createTime": 1791288000,
  "createDate": "2026-10-06",
  "mediaType": "text",
  "isEdited": false,
  "isReply": false,
  "replyControl": "everyone",
  "authorMeta": {
    "id": "123456789",
    "name": "example_creator",
    "nickname": "Example Creator",
    "verified": false,
    "isPrivate": false
  },
  "statistics": { "likeCount": 128, "replyCount": 16, "repostCount": 7, "quoteCount": 3, "shareCount": 12 },
  "topic": "Coffee",
  "mentions": [],
  "links": [],
  "searchKeyword": "coffee",
  "inputKeyword": "coffee"
}
```

## Example: account result (made-up values, trimmed)

```json
{
  "id": "3900123456789012346",
  "code": "ExampleAccountPost",
  "url": "https://www.threads.com/@example_creator/post/ExampleAccountPost",
  "text": "Notes from today's design session.",
  "createTime": 1791288000,
  "createDate": "2026-10-06",
  "mediaType": "text",
  "authorMeta": { "id": "123456789", "name": "example_creator", "verified": false, "isPrivate": false },
  "statistics": { "likeCount": 54, "replyCount": 8, "repostCount": 2, "quoteCount": 1, "shareCount": 4 },
  "inputUsername": "example_creator"
}
```

## Numbers worth deriving

- **Engagement per post:** `likeCount + replyCount + repostCount + quoteCount`. Add `shareCount`
  for a reach-like signal.
- **Account comparisons:** each author's post count and median engagement. Use the median, because
  one viral post skews the mean.
- **Trend:** posts per `createDate`. Use it to answer "is this growing?" over a keyword window.
- **What to reuse:** the `links` and `topic` values that recur, which show where a conversation
  points.
