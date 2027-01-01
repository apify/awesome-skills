#!/usr/bin/env python3
"""Estimate, run, or recover a capped YouTube comment check and write a Markdown digest.

Standard library only. Default mode is a free estimate. The Actor is built by Forge Data,
the author of this skill.
"""
import argparse
import datetime as dt
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.apify.com/v2"
ACTOR = "forge-data~youtube-comments-scraper"
KNOWN = {"videoUrls", "channels", "searchQueries", "sourceListUrls", "sourceListColumn",
         "maxImportedSources", "maxCommentsPerVideo", "maxVideosPerChannelOrSearch",
         "channelContent", "includeReplies", "maxRepliesPerComment", "sortBy",
         "onlyNewSinceLastRun", "feedName", "commentsNewerThan", "keywords", "excludeKeywords",
         "minLikes", "onlyQuestions", "onlyCreatorHearted", "skipEmptyTextComments",
         "anonymizeAuthors", "deduplicate", "revisitWatchedThreads", "replyWatchlistMaxThreads",
         "replyWatchlistMaxAgeDays", "includeErrorItems"}
TERMINAL = {"SUCCEEDED", "FAILED", "TIMED-OUT", "ABORTED"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def request(path, method="GET", body=None):
    token = os.environ.get("APIFY_TOKEN") or os.environ.get("APIFY_API_TOKEN")
    headers = {"Content-Type": "application/json",
               "User-Agent": "apify-awesome-skills/apify-youtube-comment-inbox"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if method == "POST" and not token:
        sys.exit("Set APIFY_TOKEN before starting a run.")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method, headers=headers)
    try:
        with OPENER.open(req, timeout=70) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            detail = json.loads(e.read().decode("utf-8", "replace")).get("error", {})
            detail = "%s: %s" % (detail.get("type", ""), detail.get("message", ""))
        except Exception:
            detail = ""
        raise RuntimeError("Apify HTTP %s on %s %s. %s" % (method, path.split("?")[0], e.code, detail))
    except urllib.error.URLError as e:
        raise RuntimeError("Network error on %s %s: %s" % (method, path.split("?")[0], e.reason))


def positive_int(inp, key, default):
    value = inp.get(key, default)
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        sys.exit("%s must be a positive integer." % key)
    return value


def validate(inp):
    if not isinstance(inp, dict):
        sys.exit("Input must be a JSON object.")
    unknown = set(inp) - KNOWN
    if unknown:
        sys.exit("Unsupported input fields (use the primary field names): " + ", ".join(sorted(unknown)))
    for key in ("videoUrls", "channels", "searchQueries", "sourceListUrls"):
        value = inp.get(key, [])
        if not isinstance(value, list) or not all(isinstance(x, str) and x.strip() for x in value):
            sys.exit("%s must be a list of non-empty strings." % key)
    if not any(inp.get(k) for k in ("videoUrls", "channels", "searchQueries", "sourceListUrls")):
        sys.exit("Give at least one video, channel, search query or source list.")
    if inp.get("onlyNewSinceLastRun"):
        feed = inp.get("feedName")
        if not isinstance(feed, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", feed):
            sys.exit("Monitoring needs a unique feedName of 3-64 lowercase letters, digits or hyphens.")
        if feed == "demo-youtube-reply-watch":
            sys.exit("Choose your own feedName instead of the demo feed.")
    per_video = positive_int(inp, "maxCommentsPerVideo", 100)
    per_group = positive_int(inp, "maxVideosPerChannelOrSearch", 5)

    def is_playlist(u):
        parsed = urllib.parse.urlparse(u)
        return parsed.path.rstrip("/") == "/playlist"

    videos = 0
    for u in inp.get("videoUrls", []):
        videos += per_group if is_playlist(u) else 1
    videos += per_group * (len(inp.get("channels", [])) + len(inp.get("searchQueries", [])))
    if inp.get("sourceListUrls"):
        imported = positive_int(inp, "maxImportedSources", 0) if inp.get("maxImportedSources") else None
        if imported is None:
            sys.exit("Set maxImportedSources when using sourceListUrls so the cost can be estimated.")
        videos += per_group * imported
    return videos, videos * per_video


def current_price():
    actor = request("/acts/" + ACTOR)["data"]
    now = dt.datetime.now(dt.timezone.utc)
    active = []
    for p in actor.get("pricingInfos") or []:
        started = p.get("startedAt") or p.get("createdAt")
        if not started:
            continue
        when = dt.datetime.fromisoformat(started.replace("Z", "+00:00"))
        if when <= now:
            active.append((when, p))
    if not active:
        sys.exit("Could not determine the current price. Check the Actor page.")
    p = max(active, key=lambda x: x[0])[1]
    events = (p.get("pricingPerEvent") or {}).get("actorChargeEvents") or {}
    if p.get("pricingModel") != "PAY_PER_EVENT" or set(events) != {"comment"}:
        sys.exit("The Actor pricing model has changed. Check the Actor page before running.")
    e = events["comment"]
    tiers = e.get("eventTieredPricingUsd")
    if tiers:
        prices = [t["tieredEventPriceUsd"] for t in tiers.values()]
        return max(prices)
    return e["eventPriceUsd"]


def wait(run):
    deadline = time.time() + 900
    while run["status"] not in TERMINAL:
        if time.time() > deadline:
            sys.exit("Still running. Recover later with --run-id %s; do not start another run." % run["id"])
        run = request("/actor-runs/%s?waitForFinish=30" % run["id"])["data"]
    return run


def clean(value):
    # Keep scraped text as inert, single-line data in the Markdown report.
    s = re.sub(r"\s+", " ", str(value if value is not None else "")).strip()
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("[", "\\[").replace("]", "\\]").replace("\x60", "'"))


def link(row):
    for key in ("commentUrl", "threadUrl", "videoUrl"):
        u = row.get(key) or ""
        p = urllib.parse.urlparse(u)
        if p.scheme == "https" and p.netloc in ("www.youtube.com", "youtube.com", "m.youtube.com", "youtu.be"):
            return u.replace("(", "%28").replace(")", "%29").replace(" ", "%20")
    return ""


def charged_count(run, summary):
    if summary is not None and summary.get("chargedEvents") is not None:
        return summary["chargedEvents"]
    counts = run.get("chargedEventCounts") or {}
    return counts.get("comment", "not yet reported")


def build_digest(run, items, summary):
    comments = [x for x in items if x.get("commentId") and x.get("type") != "error"]
    errors = [x for x in items if x.get("type") == "error" or x.get("error")]
    creator_threads = {x.get("threadId") or x.get("parentCommentId") for x in comments if x.get("isCreatorReply")}
    unique = []
    seen = set()
    for x in comments:
        if x["commentId"] not in seen:
            seen.add(x["commentId"])
            unique.append(x)

    groups = {
        "Questions to review": [],
        "New replies on previously seen threads": [],
        "Other new comments and replies": [],
        "Messages from the creator": [],
    }
    for x in unique:
        if x.get("isCreatorReply") or x.get("authorIsChannelOwner"):
            groups["Messages from the creator"].append(x)
        elif x.get("hasQuestion") or "?" in (x.get("text") or "") or "？" in (x.get("text") or ""):
            groups["Questions to review"].append(x)
        elif x.get("isNewReply"):
            groups["New replies on previously seen threads"].append(x)
        else:
            groups["Other new comments and replies"].append(x)

    lines = [
        "# YouTube comment digest",
        "",
        "Run: %s | Status: %s | Comments and replies: %d | Charged events: %s" % (
            run["id"], run["status"], len(unique), charged_count(run, summary)),
        "",
    ]
    if run.get("statusMessage"):
        lines += ["Run message: " + clean(run["statusMessage"]), ""]
    for title, rows in groups.items():
        if not rows:
            continue
        rows.sort(key=lambda x: x.get("likeCount") if isinstance(x.get("likeCount"), (int, float)) else 0, reverse=True)
        lines += ["## %s (%d)" % (title, len(rows)), ""]
        for x in rows:
            u = link(x)
            video = clean(x.get("videoTitle") or x.get("videoId"))
            source = "[%s](%s)" % (video or "YouTube", u) if u else video
            likes = x.get("likeCount")
            lines.append("- **%s** (%s likes, %s): %s" % (
                source, clean(likes if likes is not None else x.get("likeCountText") or 0),
                clean(x.get("publishedTimeText")), clean(x.get("text"))))
            if x.get("isReply") and x.get("parentCommentText"):
                lines.append("  - In reply to: " + clean(x["parentCommentText"]))
            if title == "Questions to review":
                tid = x.get("threadId") or x.get("parentCommentId") or x.get("commentId")
                if tid in creator_threads:
                    lines.append("  - A creator reply appears in this thread among the collected rows.")
            if x.get("replyCountNote"):
                lines.append("  - Coverage: " + clean(x["replyCountNote"]))
        lines.append("")
    if not unique:
        lines += ["No comments or replies were returned. Check the run status and coverage below.", ""]
    lines += ["## Coverage", ""]
    if summary is None:
        lines.append("- Run summary was unavailable; coverage could not be confirmed.")
    else:
        lines.append("- Partial: %s" % ("yes" if summary.get("partial") else "no"))
        if summary.get("shortfallReason"):
            lines.append("- Shortfall: " + clean(summary["shortfallReason"]))
        for v in summary.get("videos") or []:
            lines.append("- %s: %s returned" % (clean(v.get("videoTitle") or v.get("videoId")), clean(v.get("returned"))))
        if summary.get("videoBreakdown"):
            lines.append("- Video breakdown: " + clean(json.dumps(summary["videoBreakdown"])))
        if summary.get("videosStoppedAtScanLimit"):
            lines.append("- Scan limit reached: " + clean(json.dumps(summary["videosStoppedAtScanLimit"])))
        if summary.get("deferredThreads"):
            lines.append("- Deferred reply threads: " + clean(summary["deferredThreads"]))
        for kind in ("errors", "warnings"):
            for entry in summary.get(kind) or []:
                text = entry if isinstance(entry, str) else json.dumps(entry, ensure_ascii=False)
                lines.append("- %s: %s" % (kind[:-1].capitalize(), clean(text)))
    for e in errors:
        lines.append("- Source error %s: %s" % (clean(e.get("error")), clean(e.get("note"))))
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--run", action="store_true", help="start one capped run (default: estimate only)")
    mode.add_argument("--run-id", help="recover an existing run without starting another")
    ap.add_argument("--input", help="path to the Actor input JSON")
    ap.add_argument("--max-cost", type=float, default=0.05, help="hard per-run charge cap in USD (default 0.05)")
    ap.add_argument("--out", default="youtube-comment-digest.md", help="Markdown digest path")
    args = ap.parse_args()

    try:
        if args.run_id:
            if not re.fullmatch(r"[A-Za-z0-9]+", args.run_id):
                sys.exit("Invalid run ID.")
            run = wait(request("/actor-runs/" + args.run_id)["data"])
        else:
            if not args.input:
                ap.error("--input is required unless --run-id is given")
            if not math.isfinite(args.max_cost) or args.max_cost <= 0:
                sys.exit("--max-cost must be a positive finite number.")
            with open(args.input, encoding="utf-8") as f:
                inp = json.load(f)
            videos, rows = validate(inp)
            price = current_price()
            print("Upper bound: videos=%d, rows per video=%d, total rows=%d; at most about $%.4f before the $%.4f run cap "
                  "(highest current tier: $%.5f per row, no start fee)." % (
                      videos, inp.get("maxCommentsPerVideo", 100), rows, rows * price, args.max_cost, price),
                  file=sys.stderr)
            if not args.run:
                print("Estimate only. Add --run to start one run.", file=sys.stderr)
                return 0
            if args.max_cost < price:
                sys.exit("--max-cost is smaller than the price of one row.")
            qs = urllib.parse.urlencode({"maxTotalChargeUsd": args.max_cost, "timeout": 600, "memory": 256})
            try:
                run = request("/acts/%s/runs?%s" % (ACTOR, qs), "POST", inp)["data"]
            except RuntimeError as e:
                sys.exit("%s\nThe run was not retried. Check Apify Console runs before starting another." % e)
            print("Started run %s" % run["id"], file=sys.stderr, flush=True)

        try:
            run = wait(run)
            items = []
            offset = 0
            while True:
                page = request("/datasets/%s/items?clean=1&format=json&offset=%d&limit=1000" % (
                    run["defaultDatasetId"], offset))
                items.extend(page)
                if len(page) < 1000:
                    break
                offset += len(page)
            try:
                summary = request("/key-value-stores/%s/records/OUTPUT_SUMMARY" % run["defaultKeyValueStoreId"])
            except RuntimeError:
                summary = None
            digest = build_digest(run, items, summary)
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(digest)
            print(digest)
            return 0 if run["status"] == "SUCCEEDED" else 1
        except RuntimeError as e:
            sys.exit("%s\nRecover without a new charge using --run-id %s." % (e, run["id"]))
    except RuntimeError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    sys.exit(main())
