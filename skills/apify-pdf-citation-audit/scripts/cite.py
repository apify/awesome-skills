"""Build a page-by-page evidence file and mark gaps in the selected range."""

import re
from delivery import Actor, require, save, source, workflow


def page_numbers(value):
    require(isinstance(value, str) and 0 < len(value) <= 300, "Provide a page selection, for example 1,3-5.")
    numbers = set()
    for part in value.split(","):
        match = re.fullmatch(r"([1-9][0-9]{0,3})(?:-([1-9][0-9]{0,3}))?", part.strip())
        require(match, "Use comma-separated page numbers or ascending ranges.")
        lo = int(match[1])
        hi = int(match[2] or lo)
        require(lo <= hi <= 2000, "Pages must be ascending within each range and at most 2000.")
        numbers.update(range(lo, hi + 1))
    require(len(numbers) <= 50, "Select at most 50 pages per run.")
    return sorted(numbers)


def prepare(task):
    require(set(task) <= {"pdfUrl", "pages", "language", "mode", "documentId", "find"},
            "Unexpected field. See the example for the supported inputs.")
    label = task["documentId"]
    require(isinstance(label, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", label),
            "Use a short documentId with letters, digits, dashes or underscores.")
    term = task.get("find", "")
    require(isinstance(term, str) and len(term) <= 200, "Use a short local search phrase.")
    term = " ".join(term.split()).casefold()
    selected = page_numbers(task["pages"])
    url = task["pdfUrl"]
    payload = {
        "pdfUrl": "demo" if url == "demo" else source(url),
        "pages": ",".join(str(p) for p in selected),
        "language": task.get("language", "eng+rus"), "mode": task.get("mode", "auto"),
    }
    require(payload["mode"] in ("auto", "native", "ocr")
            and payload["language"] in ("eng", "rus", "eng+rus"), "Invalid extraction mode or OCR language.")
    actor = Actor("pdf-text-ocr-pages", "page", "0.003")

    def execute(folder):
        summary, rows = actor.run(payload, len(selected), folder)
        require(summary["extractedPages"] == len(rows), "Page count differs from the summary.")
        pages = {}
        for row in rows:
            page, text, method = row["page"], row["text"], row["method"]
            require(type(page) is int and page in selected and page not in pages
                    and method in ("native", "ocr") and isinstance(text, str) and text.strip(),
                    "Wrong, duplicate or empty page in results. Check the existing run.")
            pages[page] = {
                "citation": f"[{label} p. {page}, {method}]", "method": method,
                "page": page, "text": text, "matches": term in " ".join(text.split()).casefold() if term else None,
            }
        missing = sorted(set(selected) - set(pages))
        results = [pages[n] for n in sorted(pages)]
        complete = not missing and summary["stopReason"] == "complete" and not summary["pendingPages"]
        report = {
            "documentId": label, "requested": selected, "unavailable": missing,
            "completeSelection": complete, "stopReason": summary["stopReason"],
            "pendingPages": summary["pendingPages"], "skipped": summary["skipped"],
            "matchingCitations": [r["citation"] for r in results if r["matches"]] if term else None,
            "pages": results,
        }
        save(folder / "evidence.json", report)
        lines = ["# " + label, "", "Complete selection" if complete else "Partial selection"]
        if missing:
            lines.extend(["", "Unavailable pages " + ", ".join(map(str, missing))])
        for item in results:
            lines.extend(["", f"## Page {item['page']} ({item['method']})", ""])
            lines.extend("    " + line for line in item["text"].splitlines())
        (folder / "evidence.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    return [(actor, payload, len(selected))], execute


if __name__ == "__main__":
    workflow(prepare)
