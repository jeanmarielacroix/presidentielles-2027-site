#!/usr/bin/env python3
"""Static regression checks for the public site's document structure and accessibility hooks."""
from __future__ import annotations

import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

HTML_FILE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("index.html")
REQUIRED_IDS = {
    "sondages", "pollArchivePanel", "pollArchiveInstitute", "pollArchiveHypothesis", "pollArchiveFrom", "pollArchiveTo", "pollArchiveCount", "pollArchiveTable", "candidats", "comparateur", "kiviat", "expenses",
    "budget-table", "budget-etat", "treemaps", "liste-propositions", "declarations",
    "methode", "sources", "sourceFreshness", "proofBreakdown", "candidateCards", "matrix",
    "oralStatements", "pollChart", "pollBarChart", "kiviatChart",
    "expenseChart", "budgetTreemap", "budgetSmbCompare", "budgetSmbMonthly", "budgetSmbRevenue", "budgetSmbExpense", "pageGenerated",
}
ACCESSIBLE_SVGS = {
    "pollChart", "pollBarChart", "kiviatChart", "expenseChart", "budgetTreemap",
    "budgetSmbCompare", "budgetSmbMonthly", "budgetSmbRevenue", "budgetSmbExpense",
}


class DocumentAudit(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.fragments: list[str] = []
        self.svg_attributes: dict[str, dict[str, str]] = {}
        self.errors: list[str] = []
        self.has_noindex = False

    def handle_starttag(self, tag: str, attrs) -> None:
        values = {key: value or "" for key, value in attrs}
        element_id = values.get("id", "").strip()
        if element_id:
            self.ids.append(element_id)

        href = values.get("href", "").strip()
        if href.startswith("#") and len(href) > 1:
            self.fragments.append(unquote(href[1:]))

        if tag == "svg" and element_id in ACCESSIBLE_SVGS:
            self.svg_attributes[element_id] = values

        if tag == "meta" and values.get("name", "").lower() == "robots":
            content = values.get("content", "").lower().replace(" ", "")
            if "noindex" in content and "nofollow" in content:
                self.has_noindex = True


def main() -> int:
    if not HTML_FILE.is_file():
        print(f"ERREUR : fichier HTML absent : {HTML_FILE}")
        return 1

    parser = DocumentAudit()
    try:
        parser.feed(HTML_FILE.read_text(encoding="utf-8"))
        parser.close()
    except (OSError, UnicodeError) as exc:
        print(f"ERREUR : lecture HTML impossible : {exc}")
        return 1

    counts = Counter(parser.ids)
    duplicates = sorted(name for name, count in counts.items() if count > 1)
    missing = sorted(REQUIRED_IDS - set(parser.ids))
    broken = sorted(set(parser.fragments) - set(parser.ids))

    if duplicates:
        parser.errors.append("identifiants HTML dupliqués : " + ", ".join(duplicates))
    if missing:
        parser.errors.append("éléments fonctionnels absents : " + ", ".join(missing))
    if broken:
        parser.errors.append("ancres internes sans cible : " + ", ".join(broken))

    for element_id in sorted(ACCESSIBLE_SVGS):
        attrs = parser.svg_attributes.get(element_id)
        if attrs is None:
            parser.errors.append(f"{element_id}: graphique SVG absent")
        elif attrs.get("role") != "img" or not attrs.get("aria-label", "").strip():
            parser.errors.append(f"{element_id}: rôle image ou aria-label absent")

    if not parser.has_noindex:
        parser.errors.append("directive meta robots noindex, nofollow absente")

    if parser.errors:
        print(f"ÉCHEC : {len(parser.errors)} problème(s) de structure/accessibilité")
        for error in parser.errors:
            print(f"  - {error}")
        return 1

    print(
        f"STRUCTURE OK : {len(parser.ids)} identifiants uniques, "
        f"{len(parser.fragments)} ancres internes, "
        f"{len(ACCESSIBLE_SVGS)} graphiques SVG accessibles ; noindex confirmé."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
