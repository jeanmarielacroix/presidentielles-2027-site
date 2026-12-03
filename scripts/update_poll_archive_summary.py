#!/usr/bin/env python3
"""Generate or verify the current poll-archive summary embedded in the audit."""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "data" / "sondages-archives.json"
AUDIT = ROOT / "docs" / "audit-sondages-2026.md"
START = "<!-- AUTO_POLL_ARCHIVE_SUMMARY_START -->"
END = "<!-- AUTO_POLL_ARCHIVE_SUMMARY_END -->"


def format_fr(value: int) -> str:
    return f"{value:,}".replace(",", " ")


def build_block(data: dict) -> str:
    items = data.get("items", [])
    months: dict[str, dict] = defaultdict(lambda: {"sources": set(), "observations": 0})
    for item in items:
        published = item.get("published_at") or item.get("date") or "inconnu"
        month = published[:7]
        months[month]["sources"].add(item.get("source_id"))
        months[month]["observations"] += 1

    source_ids = {item.get("source_id") for item in items if item.get("source_id")}
    total_sources = len(source_ids)
    total_observations = len(items)
    updated_at = data.get("updated_at", "date non renseignée")

    rows = [
        START,
        "## Synthèse courante de l’archive des intentions de vote",
        "",
        f"État des données : **{total_sources} sources distinctes et {format_fr(total_observations)} observations** (mise à jour des données : {updated_at}).",
        "",
        "| Mois de publication | Sources distinctes | Observations |",
        "|---|---:|---:|",
    ]
    for month in sorted(months):
        entry = months[month]
        rows.append(f"| {month} | {len(entry['sources'])} | {format_fr(entry['observations'])} |")
    rows.extend([
        f"| **Total** | **{total_sources}** | **{format_fr(total_observations)}** |",
        "",
        "Les volumes sont recalculés depuis `data/sondages-archives.json` en comptant les `source_id` distincts. Les instantanés plus anciens conservés dans ce document sont historiques et ne remplacent pas cette synthèse.",
        END,
    ])
    return "\n".join(rows)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if the audit block is stale")
    args = parser.parse_args()
    data = json.loads(ARCHIVE.read_text(encoding="utf-8"))
    current = AUDIT.read_text(encoding="utf-8")
    if START not in current or END not in current:
        print("Audit summary markers are missing.", file=sys.stderr)
        return 1
    begin = current.index(START)
    finish = current.index(END, begin) + len(END)
    expected = build_block(data)
    updated = current[:begin] + expected + current[finish:]
    if args.check:
        if current != updated:
            print("Poll archive summary is stale. Run: python scripts/update_poll_archive_summary.py", file=sys.stderr)
            return 1
        print("Poll archive summary matches the JSON archive.")
        return 0
    AUDIT.write_text(updated, encoding="utf-8")
    print("Updated the poll archive summary in docs/audit-sondages-2026.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
