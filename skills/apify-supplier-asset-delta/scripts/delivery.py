"""Fixed-host Apify transport. Uses no third-party packages or automatic retries."""

import argparse
import ipaddress
import json
import os
import re
import socket
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

SKILL = "apify-supplier-asset-delta"
BASE = "https://api.apify.com/v2/"


class Stop(Exception):
    """An error safe to show without input content or secrets."""


def require(accepted, message):
    if not accepted:
        raise Stop(message)


def source(url):
    require(isinstance(url, str) and len(url) <= 2048, "Expected a direct HTTPS URL.")
    require(not any(ord(c) < 33 or ord(c) == 127 for c in url), "Remove URL whitespace or controls.")
    parts = urlsplit(url)
    host = parts.hostname or ""
    require(parts.scheme == "https" and parts.port in (None, 443)
            and not parts.query and not parts.fragment and parts.username is None
            and "\\" not in url and "." in host and ":" not in host
            and not host.rstrip(".").endswith((".local", ".internal", ".localhost")),
            "Use a direct public HTTPS file on port 443 without credentials, query or fragment.")
    try:
        addr = ipaddress.ip_address(host)
    except ValueError:
        require(re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,63}", host), "Use a public DNS hostname.")
    else:
        require(addr.is_global and not addr.is_multicast, "Use a public file host.")
    return url


def save(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2, allow_nan=False)
        file.write("\n")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request(path, *, payload=None, public=False, binary=False, max_bytes=16 * 1024 * 1024):
    headers = {"User-Agent": "apify-awesome-skills/" + SKILL}
    if not public:
        token = os.getenv("APIFY_TOKEN", "")
        require(token and token.isascii() and not re.search(r"\s", token),
                "Set APIFY_TOKEN privately in the runtime environment.")
        headers["Authorization"] = "Bearer " + token
    body = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(payload, allow_nan=False).encode()
    req = Request(BASE + path, data=body, headers=headers)
    try:
        with build_opener(NoRedirect).open(req, timeout=85) as response:
            raw = response.read(max_bytes + 1)
    except HTTPError as exc:
        raise Stop(f"Apify HTTP {exc.code}. Check access and run history before retrying.") from None
    except (OSError, socket.timeout):
        raise Stop("Connection interrupted. Inspect Apify run history before any new POST.") from None
    require(len(raw) <= max_bytes, "Response too large. Review the existing run in Apify Console.")
    return raw if binary else json.loads(raw)


def checked_id(value):
    require(isinstance(value, str) and re.fullmatch("[A-Za-z0-9]{17}", value), "Unexpected Apify ID.")
    return value


class Actor:
    def __init__(self, slug, event, usd):
        self.slug = slug
        self.event = event
        self.rate = Decimal(usd)
        self.endpoint = "actors/mndgns~" + slug

    def check(self, payload):
        info = request(self.endpoint, public=True)["data"]
        require(info["isPublic"] and info["username"] == "mndgns" and info["name"] == self.slug,
                "Actor identity or availability changed.")
        pricing = info["pricingInfos"][-1]
        events = pricing["pricingPerEvent"]["actorChargeEvents"]
        require(pricing["pricingModel"] == "PAY_PER_EVENT" and set(events) == {self.event}
                and events[self.event].get("eventPriceUsd") == float(self.rate)
                and not pricing.get("isPPEPlatformUsagePaidByUser"),
                "Pricing changed. Stop and review the current Store price.")
        build = request(self.endpoint + "/builds/default", public=True)["data"]
        schema = build["inputSchema"]
        if isinstance(schema, str):
            schema = json.loads(schema)
        require(build["actId"] == info["id"] and set(payload) <= set(schema["properties"])
                and set(schema.get("required", [])) <= set(payload),
                "Actor input schema changed. Review it before running.")
        self.actor_id = checked_id(info["id"])

    def run(self, payload, limit, folder):
        require(limit > 0, "No billable operation requested.")
        cap = self.rate * limit
        result = request(self.endpoint + "/runs?maxTotalChargeUsd=" + format(cap, "f"),
                         payload=payload)["data"]
        run_id = checked_id(result["id"])
        save(folder / (self.slug + "-run.json"), {"id": run_id, "eventCapUsd": str(cap)})
        print(f"{self.slug} run {run_id}, event cap USD {cap}")
        for _ in range(7):
            if result["status"] not in ("READY", "RUNNING"):
                break
            result = request("actor-runs/" + run_id + "?waitForFinish=60")["data"]
        require(result["status"] == "SUCCEEDED" and result["actId"] == self.actor_id
                and result["id"] == run_id,
                "No confirmed successful completion. Check the saved run ID. Do not start a replacement.")
        self.store = "key-value-stores/" + checked_id(result["defaultKeyValueStoreId"]) + "/records/"
        dataset = checked_id(result["defaultDatasetId"])
        output = request(self.store + "OUTPUT")
        rows = request("datasets/" + dataset + "/items?format=json&limit=1000")
        require(isinstance(output, dict) and isinstance(rows, list), "Unexpected Actor output format.")
        return output, rows

    def download(self, folder, key, magic, max_mib):
        data = request(self.store + key, binary=True, max_bytes=max_mib * 1024 * 1024)
        require(data.startswith(magic), "Unexpected storage record format.")
        with (folder / key).open("xb") as dest:
            dest.write(data)


def workflow(prepare):
    parser = argparse.ArgumentParser(description="Preview by default. An explicit event budget enables paid execution.")
    parser.add_argument("input", type=Path, help="Local task JSON")
    parser.add_argument("--out", type=Path, help="New directory for private results")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="Read public schema and pricing only")
    group.add_argument("--approve-usd", help="Approved total event budget in USD")
    args = parser.parse_args()
    try:
        require(args.input.is_file() and args.input.stat().st_size <= 2 * 1024 * 1024, "Expected a JSON file up to 2 MiB.")
        task = json.loads(args.input.read_bytes())
        require(isinstance(task, dict), "The input must be a JSON object.")
        plan, execute = prepare(task)
        total = sum(actor.rate * count for actor, _, count in plan)
        print("Paid community Actors by mndgns. The author earns from usage.")
        for actor, _, count in plan:
            print(f"{actor.slug} up to {count} {actor.event} events, USD {actor.rate * count}")
        print(f"Total event cap USD {total}")
        if args.approve_usd is None and not args.check:
            print("Offline preview. No request sent.")
            return
        if not args.check:
            args.approve_usd = Decimal(args.approve_usd)
            require(args.approve_usd.is_finite() and args.approve_usd >= total,
                    "Approval does not cover the task. Reduce the scope or obtain new authorization.")
            require(args.out is not None and not args.out.exists(), "Choose a fresh --out directory.")
        for actor, payload, _ in plan:
            actor.check(payload)
        if args.check:
            print("Public input fields and event prices checked. No Actor started.")
            return
        args.out.mkdir(mode=0o700)
        execute(args.out)
        print("Finished. Review the local report for skipped or incomplete results.")
    except Stop as exc:
        sys.exit(str(exc))
    except (ValueError, TypeError, KeyError, IndexError, OSError, InvalidOperation, OverflowError):
        sys.exit("Invalid input, output or file access. Check existing run IDs before retrying.")
