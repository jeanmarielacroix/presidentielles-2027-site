#!/usr/bin/env python3
"""Validate the static election datasets assembled for the public site.

Errors block publication. Incomplete optional metadata is reported as a warning
so that source limitations remain visible without silently fabricating values.
"""
from __future__ import annotations

import json
import math
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

DATA_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("public/data")
errors: list[str] = []
warnings: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def warn(message: str) -> None:
    warnings.append(message)


def load_json(filename: str):
    path = DATA_DIR / filename
    if not path.is_file():
        fail(f"{filename}: fichier absent")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        fail(f"{filename}: JSON illisible ({exc})")
        return None


def is_url(value) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def check_url(value, label: str, *, required: bool = True) -> None:
    if not is_url(value):
        message = f"{label}: URL HTTP(S) absente ou invalide"
        (fail if required else warn)(message)


def check_date(value, label: str, *, required: bool = False) -> None:
    if value in (None, ""):
        if required:
            fail(f"{label}: date absente")
        return
    try:
        text = str(value).strip()
        if "T" in text:
            datetime.fromisoformat(text.replace("Z", "+00:00"))
        else:
            date.fromisoformat(text[:10])
    except ValueError:
        fail(f"{label}: date invalide ({value!r})")


def check_number(value, label: str, *, allow_null: bool = False) -> None:
    if value is None and allow_null:
        return
    try:
        number = float(value)
        if not math.isfinite(number):
            raise ValueError
    except (TypeError, ValueError):
        fail(f"{label}: valeur numérique invalide ({value!r})")


sources = load_json("sources.json")
source_ids: set[str] = set()
if isinstance(sources, dict):
    check_date(sources.get("generated_at"), "sources.generated_at", required=True)
    records = sources.get("sources")
    if not isinstance(records, list) or not records:
        fail("sources.json: liste 'sources' absente ou vide")
    else:
        for i, record in enumerate(records):
            label = f"sources[{i}]"
            if not isinstance(record, dict):
                fail(f"{label}: entrée non objet")
                continue
            source_id = str(record.get("id") or "").strip()
            if not source_id:
                fail(f"{label}: identifiant stable 'id' absent")
            elif source_id in source_ids:
                fail(f"{label}: identifiant de source dupliqué ({source_id})")
            else:
                source_ids.add(source_id)
            for field in ("name", "provider", "license", "attribution", "scope", "publication_date_status", "freshness_policy", "freshness_status"):
                if not str(record.get(field) or "").strip():
                    fail(f"{label}: métadonnée {field} absente")
            check_url(record.get("dataset"), f"{label}.dataset")
            check_url(record.get("data"), f"{label}.data", required=False)
            check_url(record.get("notice"), f"{label}.notice", required=False)
            check_date(record.get("retrieved_at"), f"{label}.retrieved_at", required=True)
            check_date(record.get("publication_date"), f"{label}.publication_date")
            check_date(record.get("last_updated_at"), f"{label}.last_updated_at")
            max_age_days = record.get("max_age_days")
            if max_age_days is not None:
                check_number(max_age_days, f"{label}.max_age_days")
                if record.get("last_updated_at"):
                    try:
                        source_date = datetime.fromisoformat(str(record["last_updated_at"]).replace("Z", "+00:00"))
                        if source_date.tzinfo is None:
                            source_date = source_date.replace(tzinfo=timezone.utc)
                        age_days = (datetime.now(timezone.utc) - source_date).days
                        if age_days > float(max_age_days):
                            warn(f"{label}: source ancienne de {age_days} jours (seuil : {max_age_days} jours)")
                    except (TypeError, ValueError):
                        pass
                else:
                    warn(f"{label}: fraîcheur non vérifiable, date de mise à jour source absente")

def require_source_ref(document, label: str) -> None:
    if not isinstance(document, dict):
        return
    source_id = str(document.get("source_id") or "").strip()
    if not source_id:
        fail(f"{label}: identifiant de source absent")
    elif source_id not in source_ids:
        fail(f"{label}: source_id inconnu ({source_id})")

candidates = load_json("candidatures.json")
candidate_names: set[str] = set()
if isinstance(candidates, dict):
    require_source_ref(candidates, "candidatures.json")
    check_date(candidates.get("updated_at"), "candidatures.updated_at", required=True)
    check_url(candidates.get("source_url"), "candidatures.source_url")
    items = candidates.get("items")
    if not isinstance(items, list) or not items:
        fail("candidatures.json: aucune candidature")
    else:
        for i, item in enumerate(items):
            label = f"candidatures.items[{i}]"
            if not isinstance(item, dict):
                fail(f"{label}: entrée non objet")
                continue
            name = str(item.get("name") or "").strip()
            if not name:
                fail(f"{label}: nom absent")
            elif name.casefold() in candidate_names:
                fail(f"{label}: candidat dupliqué ({name})")
            else:
                candidate_names.add(name.casefold())
            if not str(item.get("status") or "").strip():
                fail(f"{label}: statut absent")
            check_url(item.get("source_url"), f"{label}.source_url")
            if item.get("withdrawal_date"):
                check_date(item["withdrawal_date"], f"{label}.withdrawal_date")

oral = load_json("declarations-orales.json")
if isinstance(oral, dict):
    require_source_ref(oral, "declarations-orales.json")
    check_date(oral.get("updated_at"), "declarations-orales.updated_at", required=True)
    oral_items = oral.get("items")
    if not isinstance(oral_items, list):
        fail("declarations-orales.json: 'items' doit être une liste")
    else:
        for i, item in enumerate(oral_items):
            label = f"declarations-orales.items[{i}]"
            if not isinstance(item, dict):
                fail(f"{label}: entrée non objet")
                continue
            for field in ("candidate", "source_url"):
                if not str(item.get(field) or "").strip():
                    fail(f"{label}: champ {field} absent")
            check_url(item.get("source_url"), f"{label}.source_url")
            if item.get("date"):
                check_date(item["date"], f"{label}.date")
            else:
                warn(f"{label}: date de déclaration non renseignée")
            if not (item.get("excerpt") or item.get("title") or item.get("programme")):
                fail(f"{label}: aucun contenu descriptif")

ifop = load_json("polls-ifop.json")
if isinstance(ifop, dict):
    require_source_ref(ifop, "polls-ifop.json")
    check_date(ifop.get("updated_at"), "polls-ifop.updated_at", required=True)
    check_url(ifop.get("source_url"), "polls-ifop.source_url")
    check_url(ifop.get("notice_url"), "polls-ifop.notice_url")
    for group in ("results", "series"):
        records = ifop.get(group)
        if not isinstance(records, list) or not records:
            fail(f"polls-ifop.json: '{group}' absent ou vide")
            continue
        seen = set()
        for i, record in enumerate(records):
            label = f"polls-ifop.{group}[{i}]"
            if not isinstance(record, dict) or not str(record.get("candidate") or "").strip():
                fail(f"{label}: candidat absent")
                continue
            name = record["candidate"].strip().casefold()
            if name in seen:
                fail(f"{label}: candidat dupliqué ({record['candidate']})")
            seen.add(name)
            if group == "results":
                for field in ("min", "max", "value"):
                    if field in record:
                        check_number(record[field], f"{label}.{field}", allow_null=True)
            else:
                points = record.get("points")
                if not isinstance(points, list) or not points:
                    fail(f"{label}: série sans points")
                else:
                    for j, point in enumerate(points):
                        check_date(point.get("date"), f"{label}.points[{j}].date", required=True)
                        check_number(point.get("value"), f"{label}.points[{j}].value", allow_null=True)

tracker_polls = load_json("sondages-presitracker.json")
if isinstance(tracker_polls, dict):
    require_source_ref(tracker_polls, "sondages-presitracker.json")
    check_date(tracker_polls.get("updated_at"), "sondages-presitracker.updated_at", required=True)
    items = tracker_polls.get("items")
    if not isinstance(items, list):
        fail("sondages-presitracker.json: 'items' doit être une liste")
    for i, poll in enumerate(items or []):
        label = f"sondages-presitracker.items[{i}]"
        if not isinstance(poll, dict):
            fail(f"{label}: entrée non objet")
            continue
        for field in ("institute", "hypothesis"):
            if not str(poll.get(field) or "").strip():
                fail(f"{label}: champ {field} absent")
        check_date(poll.get("published_at"), f"{label}.published_at", required=True)
        for field in ("fieldwork_start", "fieldwork_end"):
            check_date(poll.get(field), f"{label}.{field}")
        results = poll.get("results")
        if not isinstance(results, list) or not results:
            fail(f"{label}: résultats absents")
        else:
            for j, result in enumerate(results):
                if not str(result.get("candidate") or "").strip():
                    fail(f"{label}.results[{j}]: candidat absent")
                check_number(result.get("value"), f"{label}.results[{j}].value", allow_null=True)

archive = load_json("sondages-archives.json")
if isinstance(archive, dict):
    require_source_ref(archive, "sondages-archives.json")
    check_date(archive.get("updated_at"), "sondages-archives.updated_at", required=True)
    check_url(archive.get("source_url"), "sondages-archives.source_url")
    items = archive.get("items")
    if not isinstance(items, list) or not items:
        fail("sondages-archives.json: liste 'items' absente ou vide")
    else:
        for i, item in enumerate(items):
            label = f"sondages-archives.items[{i}]"
            if not isinstance(item, dict):
                fail(f"{label}: entrée non objet")
                continue
            for field in ("candidate", "institute", "hypothesis", "source_id"):
                if not str(item.get(field) or "").strip():
                    fail(f"{label}: champ {field} absent")
            if item.get("source_id") and item.get("source_id") not in source_ids:
                fail(f"{label}: source_id inconnu ({item.get('source_id')})")
            check_date(item.get("date"), f"{label}.date", required=True)
            check_date(item.get("published_at"), f"{label}.published_at", required=True)
            if item.get("value") is None:
                if not isinstance(item.get("value_display"), str) or not item["value_display"].strip():
                    fail(f"{label}.value: valeur absente ; utiliser value_display pour une valeur textuelle publiée")
                else:
                    check_number(item.get("value"), f"{label}.value", allow_null=True)
            else:
                if item.get("value_display"):
                    fail(f"{label}: ne pas renseigner simultanément une valeur numérique et value_display")
                check_number(item.get("value"), f"{label}.value")
            check_url(item.get("source_url"), f"{label}.source_url")

programmes = load_json("programmes-2027.json")
missing_programme_source = 0
invalid_programme_source = 0
if isinstance(programmes, list):
    if len(programmes) < 5000:
        fail(f"programmes-2027.json: corpus incomplet ({len(programmes)} propositions, minimum 5000)")
    themes = {str(x.get("theme") or "").strip() for x in programmes if isinstance(x, dict)}
    programme_candidates = {str(x.get("candidate") or "").strip() for x in programmes if isinstance(x, dict)}
    if len(themes) != 15:
        fail(f"programmes-2027.json: {len(themes)} thèmes détectés au lieu de 15")
    if len(programme_candidates) < 20:
        fail(f"programmes-2027.json: {len(programme_candidates)} candidats détectés, minimum 20")
    for i, item in enumerate(programmes):
        label = f"programmes-2027[{i}]"
        if not isinstance(item, dict):
            fail(f"{label}: entrée non objet")
            continue
        for field in ("candidate", "theme", "proposal", "source_id"):
            if not str(item.get(field) or "").strip():
                fail(f"{label}: champ {field} absent")
        if item.get("source_id") and item.get("source_id") not in source_ids:
            fail(f"{label}: source_id inconnu ({item.get('source_id')})")
        source = item.get("source")
        if not source:
            missing_programme_source += 1
        elif not is_url(source):
            invalid_programme_source += 1
elif programmes is not None:
    fail("programmes-2027.json: la racine doit être une liste")

if missing_programme_source:
    warn(f"{missing_programme_source} propositions Ratio sans URL source individuelle ; le corpus et sa licence restent référencés globalement.")
if invalid_programme_source:
    warn(f"{invalid_programme_source} champs source Ratio renseignés mais ne contenant pas une URL HTTP(S) exploitable.")

if warnings:
    print(f"AVERTISSEMENTS ({len(warnings)}):")
    for message in warnings[:100]:
        print(f"  - {message}")
    if len(warnings) > 100:
        print(f"  - ... {len(warnings) - 100} avertissements supplémentaires")

if errors:
    print(f"ÉCHEC : {len(errors)} erreur(s), {len(warnings)} avertissement(s)")
    for message in errors:
        print(f"  - {message}")
    sys.exit(1)

print(
    "VALIDATION OK : "
    f"{len(candidate_names)} candidatures, "
    f"{len(oral.get('items', [])) if isinstance(oral, dict) else 0} déclarations orales, "
    f"{len(programmes) if isinstance(programmes, list) else 0} propositions Ratio, "
    f"{len(tracker_polls.get('items', [])) if isinstance(tracker_polls, dict) else 0} sondages PresiTracker ; "
    f"{len(warnings)} avertissement(s)."
)
