#!/usr/bin/env python3
"""Normalize PresiTracker2027 into the static JSON consumed by the site."""
import json, sys
from pathlib import Path
from datetime import datetime, timezone

source_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
data = json.loads(source_path.read_text(encoding="utf-8"))
assert isinstance(data.get("candidates"), list) and data["candidates"], "PresiTracker candidates missing"
assert isinstance(data.get("sources"), dict), "PresiTracker sources missing"
out_dir.mkdir(parents=True, exist_ok=True)
sources = data["sources"]
updated = (data.get("updatedAt") or datetime.now(timezone.utc).isoformat())[:10]

status_labels = {
    "declare": "Candidature déclarée",
    "declared": "Candidature déclarée",
    "prospective": "Candidature pressentie",
    "potential": "Candidature pressentie",
    "official": "Candidature officielle",
    "withdrawn": "Candidature retirée",
    "retired": "Candidature retirée",
}
candidates = []
oral_items = []
for candidate in data["candidates"]:
    name = " ".join(x for x in [candidate.get("firstName"), candidate.get("lastName")] if x).strip()
    if not name:
        continue
    status = str(candidate.get("status", "unknown")).lower()
    history = candidate.get("statusHistory") or []
    withdrawn = [h.get("date") for h in history if str(h.get("status", "")).lower() in ("withdrawn", "retired") and h.get("date")]
    status_sources = [sources.get(sid, {}) for sid in candidate.get("statusSourceIds", [])]
    status_source = next((s.get("url") for s in status_sources if s.get("url")), "")
    candidates.append({
        "name": name,
        "status": status_labels.get(status, "Statut à vérifier"),
        "withdrawal_date": max(withdrawn) if withdrawn else None,
        "status_date": candidate.get("statusDate"),
        "party": candidate.get("party"),
        "source_url": status_source or "https://presitracker2027.fr/",
    })
    for measure in candidate.get("measures", []) or []:
        if str(measure.get("status", "active")).lower() not in ("active", "current", ""):
            continue
        source_records = [sources.get(sid, {}) for sid in measure.get("sourceIds", [])]
        for src in source_records:
            kind = str(src.get("kind", "")).lower()
            if kind not in ("discours", "entretien", "interview", "débat", "debat", "radio", "tv", "émission", "emission", "réseau social", "reseau-social"):
                continue
            oral_items.append({
                "candidate": name,
                "media": src.get("publisher") or kind or "Source publique",
                "programme": measure.get("title") or "Déclaration",
                "date": src.get("date") or measure.get("firstSeen") or "",
                "timestamp": "",
                "excerpt": measure.get("detail") or measure.get("title") or "",
                "source_url": src.get("url") or "",
                "theme": measure.get("themeKey") or "",
            })

candidates.sort(key=lambda x: (x["status"] == "Candidature retirée", x["name"].casefold()))
(out_dir / "candidatures.json").write_text(json.dumps({
    "updated_at": updated,
    "source_id": "presitracker2027",
    "source_name": "PresiTracker2027 — candidatures et statuts sourcés",
    "source_url": "https://www.data.gouv.fr/datasets/presidentielle-2027-candidatures-programmes-mesure-par-mesure-et-sondages-presitracker2027",
    "methodology": "Statuts éditoriaux sourcés ; ils ne constituent pas la liste officielle du Conseil constitutionnel. Les dates de retrait ne sont renseignées que si l'historique les documente.",
    "items": candidates,
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(out_dir / "declarations-orales.json").write_text(json.dumps({
    "updated_at": updated,
    "source_id": "presitracker2027",
    "source_name": "PresiTracker2027",
    "source_url": "https://www.data.gouv.fr/datasets/presidentielle-2027-candidatures-programmes-mesure-par-mesure-et-sondages-presitracker2027",
    "items": oral_items,
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

polls = []
excluded_results_without_candidate = 0
candidate_names = {
    c.get("id"): " ".join(x for x in [c.get("firstName"), c.get("lastName")] if x).strip()
    for c in data["candidates"]
}
for poll in data.get("polls", []) or []:
    for hypothesis in poll.get("hypotheses", []) or []:
        results = []
        for result in hypothesis.get("results", []) or []:
            candidate = (
                candidate_names.get(result.get("candidateId"))
                or result.get("label")
                or result.get("candidateId")
            )
            if not candidate or not str(candidate).strip():
                excluded_results_without_candidate += 1
                continue
            results.append({"candidate": str(candidate).strip(), "value": result.get("value")})
        polls.append({
            "id": poll.get("id"),
            "institute": poll.get("institute"),
            "sponsors": poll.get("sponsors", []),
            "fieldwork_start": poll.get("fieldworkStart"),
            "fieldwork_end": poll.get("fieldworkEnd"),
            "published_at": poll.get("publishedAt"),
            "round": poll.get("round"),
            "hypothesis": hypothesis.get("label"),
            "results": results,
            "notice_url": poll.get("noticeUrl"),
            "report_url": poll.get("reportUrl"),
        })
(out_dir / "sondages-presitracker.json").write_text(json.dumps({
    "updated_at": updated,
    "source_id": "presitracker2027",
    "source_name": "PresiTracker2027 — sondages publiés, hypothèses séparées",
    "source_url": "https://www.data.gouv.fr/datasets/presidentielle-2027-candidatures-programmes-mesure-par-mesure-et-sondages-presitracker2027",
    "methodology": (
        "Chaque hypothèse de candidature est conservée séparément ; les sondages ne sont ni moyennés ni transformés en prévisions. "
        f"{excluded_results_without_candidate} résultat(s) dépourvu(s) d'identifiant ou de libellé candidat ont été exclus, "
        "sans attribution artificielle."
    ),
    "excluded_results_without_candidate": excluded_results_without_candidate,
    "items": polls,
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

assert len(candidates) > 0
assert (out_dir / "candidatures.json").stat().st_size > 100
