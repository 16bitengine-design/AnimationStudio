#!/usr/bin/env python3
"""Collect public RSS headlines as research leads; never auto-promote them to topics."""
from __future__ import annotations

import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES_PATH = ROOT / "research" / "sources.json"
OUTPUT_PATH = ROOT / "research" / "inbox.json"
MAX_PER_FEED = 30
TIMEOUT_SECONDS = 20
USER_AGENT = "AnimationStudioResearchBot/1.0 (public RSS metadata collector)"


def clean(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def child_text(node: ET.Element, names: tuple[str, ...]) -> str:
    for child in list(node):
        tag = child.tag.rsplit("}", 1)[-1].lower()
        if tag in names:
            return clean(" ".join(child.itertext()))
    return ""


def parse_feed(xml_bytes: bytes, source: dict) -> list[dict]:
    root = ET.fromstring(xml_bytes)
    entries = [n for n in root.iter() if n.tag.rsplit("}", 1)[-1].lower() in {"item", "entry"}]
    output = []
    for entry in entries[:MAX_PER_FEED]:
        title = child_text(entry, ("title",))
        link = ""
        for node in list(entry):
            if node.tag.rsplit("}", 1)[-1].lower() == "link":
                link = clean(node.attrib.get("href") or "".join(node.itertext()))
                if link:
                    break
        if not link:
            link = child_text(entry, ("link",))
        summary = child_text(entry, ("description", "summary", "content"))
        published = child_text(entry, ("pubdate", "published", "updated", "date"))
        if not title or not link:
            continue
        key = hashlib.sha256((source["id"] + "|" + link).encode("utf-8")).hexdigest()[:16]
        output.append({
            "lead_id": key,
            "source_id": source["id"],
            "publisher": source["publisher"],
            "title": title,
            "url": link,
            "summary": summary[:1200],
            "published": published,
            "collected_at": datetime.now(timezone.utc).isoformat(),
            "suggested_channels": source["channel_tags"],
            "status": "unreviewed",
            "review_note": "Research lead only. Verify the linked source and develop an original premise before creating a topic."
        })
    return output


def main() -> int:
    try:
        config = json.loads(SOURCES_PATH.read_text(encoding="utf-8"))
        previous = json.loads(OUTPUT_PATH.read_text(encoding="utf-8")) if OUTPUT_PATH.exists() else {"leads": []}
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Research configuration error: {exc}")
        return 2

    by_id = {lead["lead_id"]: lead for lead in previous.get("leads", [])}
    failures = []
    for source in config["sources"]:
        request = urllib.request.Request(source["feed_url"], headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
                if response.status != 200:
                    raise urllib.error.HTTPError(source["feed_url"], response.status, "Non-200 response", response.headers, None)
                data = response.read(2_000_000)
            leads = parse_feed(data, source)
            for lead in leads:
                # Preserve human review state and notes on previously collected items.
                if lead["lead_id"] in by_id:
                    old = by_id[lead["lead_id"]]
                    lead["status"] = old.get("status", "unreviewed")
                    lead["review_note"] = old.get("review_note", lead["review_note"])
                by_id[lead["lead_id"]] = lead
            print(f"{source['id']}: collected {len(leads)} feed entries")
        except (OSError, ET.ParseError, urllib.error.URLError, TimeoutError) as exc:
            failures.append(f"{source['id']}: {exc}")
            print(f"WARNING {source['id']}: {exc}")

    leads = sorted(by_id.values(), key=lambda x: x.get("collected_at", ""), reverse=True)[:500]
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "purpose": "Research leads only; not approved topics or scripts.",
        "sources_checked": len(config["sources"]),
        "source_failures": failures,
        "leads": leads
    }
    OUTPUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved {len(leads)} unique research leads.")
    # One feed outage should not erase good data or fail the entire scheduled run.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
