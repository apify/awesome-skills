"""Create an opening shot log without sending images to a vision service."""

from delivery import Actor, require, save, source, workflow


def prepare(task):
    require(set(task) <= {"videoUrl", "mode", "maxFrames", "sceneThreshold", "intervalSeconds"},
            "Unexpected field. Use one clip and settings for one sampling mode.")
    mode = task.get("mode", "scenes")
    url = task["videoUrl"]
    cap = task.get("maxFrames", 12)
    require(mode in ("scenes", "interval"), "Choose scenes for cuts or interval for sampling.")
    require(type(cap) is int and 1 <= cap <= 24, "maxFrames must be an integer from 1 to 24.")
    payload = {"videoUrl": "demo" if url == "demo" else source(url), "mode": mode, "maxFrames": cap}
    if mode == "scenes":
        threshold = task.get("sceneThreshold", 0.16)
        require("intervalSeconds" not in task and type(threshold) in (int, float)
                and 0.03 <= threshold <= 0.8, "Use a sceneThreshold from 0.03 to 0.8.")
        payload["sceneThreshold"] = threshold
    else:
        interval = task.get("intervalSeconds", 0.5)
        require("sceneThreshold" not in task and type(interval) in (int, float)
                and 0.5 <= interval <= 600, "Use intervalSeconds from 0.5 to 600.")
        payload["intervalSeconds"] = interval
    actor = Actor("video-shot-sheet", "frame", "0.002")

    def execute(folder):
        output, rows = actor.run(payload, cap, folder)
        require(output.get("frameCount") == len(rows) and 0 < len(rows) <= cap,
                "No consistent frame set. Inspect run budget, file format and duration.")
        length = output["durationSeconds"]
        require(output["mode"] == mode and 0 < length <= 180.001, "Unexpected sampling mode or duration.")
        records = []
        for i, row in enumerate(rows, 1):
            start, end, sample = row["startSeconds"], row["endSeconds"], row["sampleSeconds"]
            require(row["index"] == i and 0 <= start <= end <= length + 0.001
                    and 0 <= sample <= length + 0.001, "Unexpected frame sequence or timing.")
            records.append({
                "index": i, "timecode": row["timecode"], "startSeconds": start,
                "endSeconds": end, "sampleSeconds": sample,
                "rangeStartsInOpening": start < 3, "imageSampleInOpening": sample < 3,
            })
        metrics = output.get("sceneMetrics", {}) if mode == "scenes" else {}
        report = {
            "mode": mode, "durationSeconds": length, "coversThreeSeconds": length >= 3,
            "estimatedCutsBefore3s": metrics.get("cutsBefore3s") if length >= 3 else None,
            "estimatedShots": metrics.get("estimatedShots"),
            "budgetReducedLimit": output.get("budgetReducedLimit"),
            "openingImageIndexes": [r["index"] for r in records if r["imageSampleInOpening"]],
            "ranges": records,
        }
        save(folder / "opening.json", report)
        actor.download(folder, "contact-sheet.jpg", b"\xff\xd8", 3)
        actor.download(folder, "markers.csv", b"title,startSeconds,", 1)
        actor.download(folder, "frames.zip", b"PK\x03\x04", 12)

    return [(actor, payload, cap)], execute


if __name__ == "__main__":
    workflow(prepare)
