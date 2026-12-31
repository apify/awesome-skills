"""Compare complete SKU snapshots and archive the selected assets once."""

import math
import re
from delivery import Actor, require, save, source, workflow


def snapshot(rows, expected):
    require(isinstance(rows, list) and type(expected) is int and 1 <= len(rows) == expected <= 500,
            "Supply 1–500 rows per snapshot and independent, matching counts.")
    indexed = {}
    for row in rows:
        require(isinstance(row, dict) and set(row) == {"sku", "price", "url"},
                "Every row must have exactly sku, price and url.")
        sku, price = row["sku"], row["price"]
        require(isinstance(sku, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,79}", sku)
                and sku not in indexed, "Duplicate or invalid SKU. Use short ASCII identifiers.")
        require(type(price) in (int, float) and 0 <= price <= 10**12 and math.isfinite(price),
                "Each price must be a finite, nonnegative JSON number in the same currency.")
        indexed[sku] = {"price": price, "url": source(row["url"])}
    return indexed


def prepare(task):
    require(set(task) <= {"previous", "current", "previousCount", "currentCount", "knownHashes", "recheckAll"},
            "Unexpected field. See the sample snapshots.")
    previous = snapshot(task["previous"], task["previousCount"])
    current = snapshot(task["current"], task["currentCount"])
    known = task.get("knownHashes", [])
    require(isinstance(known, list) and len(known) <= 10000
            and all(isinstance(h, str) and re.fullmatch("[0-9a-f]{64}", h) for h in known),
            "Supply up to 10,000 lowercase SHA-256 file digests.")
    recheck = task.get("recheckAll", False)
    require(type(recheck) is bool, "recheckAll must be a JSON boolean.")

    # Match by file identity without submitting source URLs to the comparison Actor.
    asset_ids = {}

    def compact(catalog):
        return [{"sku": sku, "price": item["price"],
                 "asset": asset_ids.setdefault(item["url"], len(asset_ids) + 1)}
                for sku, item in catalog.items()]

    max_rows = len(previous.keys() | current.keys())
    diff = Actor("dataset-diff-price-changes", "row", "0.0004")
    data = {"previousRows": compact(previous), "currentRows": compact(current),
            "keyFields": ["sku"], "numericFields": ["price"], "duplicates": "error",
            "includeUnchanged": False, "maxResults": max_rows}
    candidates = [sku for sku in current if sku not in previous
                  or previous[sku]["url"] != current[sku]["url"]]
    selected = list(current) if recheck else candidates
    archive = Actor("bulk-file-downloader-delta-zip", "file", "0.002")
    batch = {"urls": [current[sku]["url"] for sku in selected], "knownHashes": known,
             "naming": "hash", "maxFileMiB": 8, "maxTotalMiB": 64, "allowHtml": False}
    plan = [(diff, data, max_rows)]
    if selected:
        plan.append((archive, batch, len(selected)))

    def execute(folder):
        summary, rows = diff.run(data, max_rows, folder)
        require(summary["offset"] == 0 and not summary["truncated"] and not summary["budgetLimited"]
                and len(rows) == summary["eligible"] == summary["emitted"]
                and sum(summary["totals"].values()) == max_rows, "Partial comparison. Archive stopped.")
        changes, found, seen = [], set(), set()
        for row in rows:
            before, after = row["before"] or {}, row["after"] or {}
            sku = (after or before)["sku"]
            state = row["status"]
            require(sku not in seen and (sku in previous or sku in current)
                    and state in ("added", "removed", "changed"), "Unexpected comparison row.")
            seen.add(sku)
            if state == "added" or "asset" in row["changedFields"]:
                found.add(sku)
            changes.append({"sku": sku, "status": state, "oldPrice": before.get("price"),
                            "newPrice": after.get("price"), "assetChanged": sku in found,
                            "priceDelta": row["deltas"].get("price")})
        require(found == set(candidates), "Asset candidates differ from the comparison. Archive stopped.")
        save(folder / "changes.json", {"totals": summary["totals"], "changes": changes})

        hashes = set(known)
        manifest = []
        if selected:
            output, files = archive.run(batch, len(selected), folder)
            require(output["requested"] == len(files) == len(selected)
                    and output["saved"] == sum(row["status"] == "saved" for row in files),
                    "Archive report incomplete. Recover it from the existing run.")
            for i, row in enumerate(files, 1):
                require(row["index"] == i, "Unexpected file index. Check the stored manifest.")
                state = row["status"]
                if state in ("saved", "unchanged"):
                    require(re.fullmatch("[a-f0-9]{64}", row["sha256"]), "Missing file digest.")
                    hashes.add(row["sha256"])
                duplicate = row.get("duplicateOf")
                original = row
                if duplicate is not None:
                    require(type(duplicate) is int and 1 <= duplicate < i, "Unexpected duplicate reference.")
                    original = files[duplicate - 1]
                manifest.append({"sku": selected[i - 1], "status": state,
                                 "sameAsSku": selected[duplicate - 1] if duplicate else None,
                                 "entry": original.get("entry"), "sha256": original.get("sha256"),
                                 "review": original["status"] not in ("saved", "unchanged", "duplicate_content")})
            if output["saved"]:
                archive.download(folder, "archive.zip", b"PK\x03\x04", 70)
        save(folder / "assets.json", {"requested": len(selected), "files": manifest,
                                      "needsReview": [m["sku"] for m in manifest if m["review"]],
                                      "historyOverLimit": len(hashes) > 10000})
        save(folder / "next-hashes.json", sorted(hashes))

    return plan, execute


if __name__ == "__main__":
    workflow(prepare)
