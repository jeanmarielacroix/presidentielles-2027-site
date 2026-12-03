#!/usr/bin/env python3
"""Regression checks for poll archives and the current IFOP series.

The checks reject duplicate observations and malformed metadata while preserving
null values for candidates who were not tested in a given hypothesis.
"""
from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path

DATA_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
errors: list[str] = []


def load(name: str):
    path = DATA_DIR / name
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        errors.append(f"{name}: lecture impossible ({exc})")
        return None


def check_date(value, label: str):
    try:
        return date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        errors.append(f"{label}: date invalide ({value!r})")
        return None


def check_score(value, label: str, *, nullable: bool = False):
    if value is None and nullable:
        return
    try:
        score = float(value)
        if not math.isfinite(score) or not 0 <= score <= 100:
            raise ValueError
    except (TypeError, ValueError):
        errors.append(f"{label}: score hors plage 0–100 ou non numérique ({value!r})")


def validate_ifop():
    doc = load("polls-ifop.json")
    if not isinstance(doc, dict):
        return
    if not str(doc.get("scenario") or "").strip():
        errors.append("polls-ifop.json: scénario absent")
    fieldwork = doc.get("fieldwork") or {}
    start = check_date(fieldwork.get("start"), "IFOP.fieldwork.start")
    end = check_date(fieldwork.get("end"), "IFOP.fieldwork.end")
    published = check_date(doc.get("publication_date"), "IFOP.publication_date")
    if start and end and start > end:
        errors.append("IFOP: début de terrain postérieur à sa fin")
    if end and published and end > published:
        errors.append("IFOP: publication antérieure à la fin du terrain")

    results = doc.get("results")
    if not isinstance(results, list) or not results:
        errors.append("IFOP: résultats absents ou non listés")
    else:
        seen = set()
        for i, row in enumerate(results):
            label = f"IFOP.results[{i}]"
            if not isinstance(row, dict):
                errors.append(f"{label}: entrée non objet")
                continue
            candidate = str(row.get("candidate") or "").strip()
            if not candidate:
                errors.append(f"{label}: candidat absent")
            elif candidate.casefold() in seen:
                errors.append(f"{label}: candidat dupliqué ({candidate})")
            seen.add(candidate.casefold())
            for key in ("min", "max", "value"):
                if key in row:
                    check_score(row[key], f"{label}.{key}", nullable=True)
            if isinstance(row.get("min"), (int, float)) and isinstance(row.get("max"), (int, float)):
                if float(row["min"]) > float(row["max"]):
                    errors.append(f"{label}: min supérieur à max")
            if all(isinstance(row.get(key), (int, float)) for key in ("min", "max", "value")):
                if not float(row["min"]) <= float(row["value"]) <= float(row["max"]):
                    errors.append(f"{label}: valeur hors de l'intervalle min/max")

    series = doc.get("series")
    if not isinstance(series, list) or not series:
        errors.append("IFOP: séries historiques absentes ou non listées")
        return
    seen_candidates = set()
    for i, row in enumerate(series):
        label = f"IFOP.series[{i}]"
        if not isinstance(row, dict):
            errors.append(f"{label}: entrée non objet")
            continue
        candidate = str(row.get("candidate") or "").strip()
        if not candidate:
            errors.append(f"{label}: candidat absent")
        elif candidate.casefold() in seen_candidates:
            errors.append(f"{label}: série candidat dupliquée ({candidate})")
        seen_candidates.add(candidate.casefold())
        points = row.get("points")
        if not isinstance(points, list) or not points:
            errors.append(f"{label}: points absents")
            continue
        seen_dates = set()
        previous = None
        for j, point in enumerate(points):
            point_label = f"{label}.points[{j}]"
            if not isinstance(point, dict):
                errors.append(f"{point_label}: entrée non objet")
                continue
            current = check_date(point.get("date"), f"{point_label}.date")
            if current:
                if current.isoformat() in seen_dates:
                    errors.append(f"{point_label}: date dupliquée ({current})")
                seen_dates.add(current.isoformat())
                if previous and current < previous:
                    errors.append(f"{point_label}: points non triés chronologiquement")
                previous = current
            if "value" not in point:
                errors.append(f"{point_label}: valeur absente ; utiliser null si non testé")
            else:
                check_score(point["value"], f"{point_label}.value", nullable=True)
            if point.get("value") is None and not point.get("hypothesis"):
                errors.append(f"{point_label}: hypothèse absente pour une valeur non testée")


def validate_archive():
    doc = load("sondages-archives.json")
    if not isinstance(doc, dict):
        return
    items = doc.get("items")
    if not isinstance(items, list) or not items:
        errors.append("sondages-archives.json: items absents ou non listés")
        return
    seen = set()
    for i, row in enumerate(items):
        label = f"archives[{i}]"
        if not isinstance(row, dict):
            errors.append(f"{label}: entrée non objet")
            continue
        required = ("candidate", "institute", "hypothesis", "source_id", "source_url")
        for key in required:
            if not str(row.get(key) or "").strip():
                errors.append(f"{label}: champ {key} absent")
        candidate = str(row.get("candidate") or "").strip().casefold()
        institute = str(row.get("institute") or "").strip().casefold()
        hypothesis = str(row.get("hypothesis") or "").strip().casefold()
        field_start = str(row.get("fieldwork_start") or row.get("date") or "")
        field_end = str(row.get("fieldwork_end") or row.get("date") or "")
        key = (institute, field_start, field_end, hypothesis, candidate)
        if key in seen:
            errors.append(f"{label}: observation dupliquée pour {row.get('candidate')} ({row.get('institute')}, {field_start}–{field_end})")
        seen.add(key)
        for date_key in ("date", "published_at", "fieldwork_start", "fieldwork_end"):
            if row.get(date_key):
                check_date(row[date_key], f"{label}.{date_key}")
        if row.get("fieldwork_start") and row.get("fieldwork_end"):
            start = check_date(row["fieldwork_start"], f"{label}.fieldwork_start")
            end = check_date(row["fieldwork_end"], f"{label}.fieldwork_end")
            if start and end and start > end:
                errors.append(f"{label}: début de terrain postérieur à sa fin")
        if row.get("value") is None:
            if not str(row.get("value_display") or "").strip():
                errors.append(f"{label}.value: valeur absente ; utiliser value_display pour une valeur textuelle publiée")
        else:
            check_score(row.get("value"), f"{label}.value")
            if row.get("value_display"):
                errors.append(f"{label}: ne pas renseigner simultanément une valeur numérique et value_display")
        for key in ("sample_size", "total_sample", "expressed_base"):
            if row.get(key) is not None and (not isinstance(row[key], int) or row[key] <= 0):
                errors.append(f"{label}.{key}: base statistique invalide")
        if row.get("expressed_base") and row.get("sample_size") and row["expressed_base"] > row["sample_size"]:
            errors.append(f"{label}: base exprimée supérieure au nombre d'inscrits")

    sources = doc.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append("sondages-archives.json: registre des sources absent")
    else:
        source_ids = set()
        for i, source in enumerate(sources):
            label = f"archives.sources[{i}]"
            if not isinstance(source, dict):
                errors.append(f"{label}: entrée non objet")
                continue
            sid = str(source.get("id") or "").strip()
            if not sid or sid in source_ids:
                errors.append(f"{label}: identifiant absent ou dupliqué")
            source_ids.add(sid)
            if not str(source.get("notice_url") or "").startswith("https://www.commission-des-sondages.fr/"):
                errors.append(f"{label}: notice officielle absente")
            for key in ("publication_date", "fieldwork_start", "fieldwork_end"):
                check_date(source.get(key), f"{label}.{key}")
            start = check_date(source.get("fieldwork_start"), f"{label}.fieldwork_start")
            end = check_date(source.get("fieldwork_end"), f"{label}.fieldwork_end")
            if start and end and start > end:
                errors.append(f"{label}: début de terrain postérieur à sa fin")
        for i, row in enumerate(items):
            if row.get("source_id") not in source_ids:
                errors.append(f"archives[{i}]: source_id absent du registre")

        source_usage = {source_id: 0 for source_id in source_ids}
        scenario_scores: dict[tuple[str, str], list[float]] = {}
        for row in items:
            source_id = str(row.get("source_id") or "")
            hypothesis = str(row.get("hypothesis") or "")
            if source_id in source_usage:
                source_usage[source_id] += 1
            if source_id and hypothesis and row.get("value") is not None:
                scenario_scores.setdefault((source_id, hypothesis), []).append(float(row["value"]))
        for source_id, count in source_usage.items():
            if count == 0:
                errors.append(f"archives.sources: source sans observation ({source_id})")
        for (source_id, hypothesis), scores in scenario_scores.items():
            total = sum(scores)
            # Published integer percentages may sum to 98–102 because of rounding.
            # Keep official values unchanged; never normalize them to force 100.
            source_tolerances = {
                str(source.get("id")): float(source.get("rounding_tolerance", 0.2))
                for source in sources
                if isinstance(source, dict)
            }
            tolerance = 2.5 if source_id.startswith("yougov-presidentielle-") else source_tolerances.get(source_id, 0.2)
            if not math.isclose(total, 100.0, abs_tol=tolerance):
                errors.append(
                    f"archives: les scores du scénario {source_id} / {hypothesis} "
                    f"totalisent {total:.2f} % (tolérance {tolerance:.1f} point(s))"
                )

        cluster_source = "cluster17-presidentielle-2026-09-05"
        cluster_items = [row for row in items if row.get("source_id") == cluster_source]
        cluster_hypotheses = {row.get("hypothesis") for row in cluster_items}
        if len(cluster_hypotheses) != 3:
            errors.append("Cluster17 5 septembre 2026 : les trois hypothèses doivent rester distinctes")
        expected_bases = {
            "Hypothèse 1 — Édouard Philippe candidat (résultats redressés, page 18)": 1150,
            "Hypothèse 2 — Gabriel Attal candidat (résultats redressés, page 19)": 1131,
            "Hypothèse 3 — François Ruffin et David Lisnard testés (résultats redressés, page 20)": 1211,
        }
        for hypothesis, base in expected_bases.items():
            hypothesis_rows = [row for row in cluster_items if row.get("hypothesis") == hypothesis]
            if not hypothesis_rows:
                errors.append(f"Cluster17 septembre 2026 : hypothèse absente ({hypothesis})")
            if any(row.get("expressed_base") != base for row in hypothesis_rows):
                errors.append(f"Cluster17 septembre 2026 : base utile incohérente ({hypothesis})")
        ipsos_source = "ipsos-bva-presidentielle-2026-09-05"
        ipsos_items = [row for row in items if row.get("source_id") == ipsos_source]
        ipsos_groups = {}
        for row in ipsos_items:
            ipsos_groups.setdefault(row.get("hypothesis"), []).append(row)
        expected_ipsos = {
            "Hypothèse 1 — Raphaël Glucksmann, Gabriel Attal et Édouard Philippe (résultats page 12)": (11, 1020),
            "Hypothèse 2 — Raphaël Glucksmann et Édouard Philippe (résultats page 10)": (10, 1005),
            "Hypothèse 3 — Raphaël Glucksmann et Gabriel Attal (résultats page 12)": (10, 999),
            "Hypothèse 4 — Olivier Faure, Gabriel Attal et Édouard Philippe (résultats page 14)": (11, 1004),
            "Hypothèse 5 — Olivier Faure et Édouard Philippe (résultats page 16)": (10, 992),
            "Hypothèse 6 — Olivier Faure et Gabriel Attal (résultats page 18)": (10, 979),
        }
        if len(ipsos_groups) != 6 or len(ipsos_items) != 62:
            errors.append("Ipsos BVA 5 septembre 2026 : six hypothèses distinctes et 62 résultats attendus")
        if set(ipsos_groups) != set(expected_ipsos):
            errors.append("Ipsos BVA 5 septembre 2026 : libellés des six hypothèses incohérents")
        for hypothesis, (expected_count, expected_base) in expected_ipsos.items():
            hypothesis_rows = ipsos_groups.get(hypothesis, [])
            if len(hypothesis_rows) != expected_count:
                errors.append(f"Ipsos BVA septembre 2026 : nombre de candidats incohérent ({hypothesis})")
            if any(row.get("expressed_base") != expected_base for row in hypothesis_rows):
                errors.append(f"Ipsos BVA septembre 2026 : base exprimée incohérente ({hypothesis})")
            if round(sum(row.get("value", 0) for row in hypothesis_rows), 1) != 100:
                errors.append(f"Ipsos BVA septembre 2026 : les scores ne totalisent pas 100 ({hypothesis})")
            if any(not row.get("margin") for row in hypothesis_rows):
                errors.append(f"Ipsos BVA septembre 2026 : marge individuelle absente ({hypothesis})")
        opinionway_source = "opinionway-presidentielle-2026-09-07"
        opinionway_items = [row for row in items if row.get("source_id") == opinionway_source]
        opinionway_hypotheses = {row.get("hypothesis") for row in opinionway_items}
        if len(opinionway_hypotheses) != 3 or len(opinionway_items) != 28:
            errors.append("OpinionWay 7 septembre 2026 : trois hypothèses distinctes et 28 résultats attendus")
        for hypothesis in opinionway_hypotheses:
            hypothesis_rows = [row for row in opinionway_items if row.get("hypothesis") == hypothesis]
            if any(row.get("expressed_base") != 680 for row in hypothesis_rows):
                errors.append(f"OpinionWay septembre 2026 : base 680 incohérente ({hypothesis})")
            if round(sum(row.get("value", 0) for row in hypothesis_rows), 1) != 100:
                errors.append(f"OpinionWay septembre 2026 : les scores ne totalisent pas 100 ({hypothesis})")
        opinionway_cnews_source = "opinionway-presidentielle-2026-09-11"
        opinionway_cnews_items = [row for row in items if row.get("source_id") == opinionway_cnews_source]
        opinionway_cnews_hypotheses = {row.get("hypothesis") for row in opinionway_cnews_items}
        if len(opinionway_cnews_hypotheses) != 3 or len(opinionway_cnews_items) != 37:
            errors.append("OpinionWay / CNews 11 septembre 2026 : trois hypothèses distinctes et 37 résultats publiés attendus")
        for hypothesis in opinionway_cnews_hypotheses:
            hypothesis_rows = [row for row in opinionway_cnews_items if row.get("hypothesis") == hypothesis]
            if any(row.get("expressed_base") != 690 for row in hypothesis_rows):
                errors.append(f"OpinionWay / CNews septembre 2026 : base 690 incohérente ({hypothesis})")
            if round(sum(row.get("value", 0) for row in hypothesis_rows), 1) != 100:
                errors.append(f"OpinionWay / CNews septembre 2026 : les scores ne totalisent pas 100 ({hypothesis})")
        yougov_source = "yougov-presidentielle-2026-09-23"
        yougov_items = [row for row in items if row.get("source_id") == yougov_source]
        yougov_groups = {}
        for row in yougov_items:
            yougov_groups.setdefault(row.get("hypothesis"), []).append(row)
        expected_yougov_bases = {646, 653, 641, 636, 658, 669}
        if len(yougov_groups) != 6 or len(yougov_items) != 68:
            errors.append("YouGov / Le HuffPost 23 septembre 2026 : six hypothèses distinctes et 68 résultats attendus")
        if {rows[0].get("expressed_base") for rows in yougov_groups.values() if rows} != expected_yougov_bases:
            errors.append("YouGov septembre 2026 : les six bases pondérées attendues sont absentes ou incohérentes")
        for hypothesis, rows in yougov_groups.items():
            if len({row.get("expressed_base") for row in rows}) != 1:
                errors.append(f"YouGov septembre 2026 : base incohérente dans {hypothesis}")
            if any("#page=" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"YouGov septembre 2026 : lien de page absent dans {hypothesis}")
            if abs(sum(row.get("value", 0) for row in rows) - 100) > 2.5:
                errors.append(f"YouGov septembre 2026 : écart d'arrondi supérieur à 2,5 points dans {hypothesis}")

        cluster_politico_source = "cluster17-presidentielle-2026-09-24"
        cluster_politico_items = [row for row in items if row.get("source_id") == cluster_politico_source]
        cluster_politico_groups = {}
        for row in cluster_politico_items:
            cluster_politico_groups.setdefault(row.get("hypothesis"), []).append(row)
        expected_cluster_bases = {1337, 1342, 1341}
        if len(cluster_politico_groups) != 3 or len(cluster_politico_items) != 30:
            errors.append("Cluster17 / Politico 24 septembre 2026 : trois hypothèses distinctes et 30 résultats attendus")
        if {rows[0].get("expressed_base") for rows in cluster_politico_groups.values() if rows} != expected_cluster_bases:
            errors.append("Cluster17 / Politico septembre 2026 : les trois bases utiles attendues sont absentes ou incohérentes")
        for hypothesis, rows in cluster_politico_groups.items():
            if len(rows) != 10 or abs(sum(row.get("value", 0) for row in rows) - 100) > 0.2:
                errors.append(f"Cluster17 / Politico septembre 2026 : groupe incomplet ou total incohérent ({hypothesis})")
            if any("#page=" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"Cluster17 / Politico septembre 2026 : lien de page absent ({hypothesis})")

        yougov_oct_source = "yougov-presidentielle-2026-10-18"
        yougov_oct_items = [row for row in items if row.get("source_id") == yougov_oct_source]
        yougov_oct_groups = {}
        for row in yougov_oct_items:
            yougov_oct_groups.setdefault(row.get("hypothesis"), []).append(row)
        expected_yougov_oct_bases = {689, 680, 683, 666, 696}
        if len(yougov_oct_groups) != 5 or len(yougov_oct_items) != 55:
            errors.append("YouGov / Le HuffPost 18 octobre 2026 : cinq hypothèses distinctes et 55 résultats attendus")
        if {rows[0].get("expressed_base") for rows in yougov_oct_groups.values() if rows} != expected_yougov_oct_bases:
            errors.append("YouGov octobre 2026 : les cinq bases pondérées attendues sont absentes ou incohérentes")
        for hypothesis, rows in yougov_oct_groups.items():
            if len({row.get("expressed_base") for row in rows}) != 1 or any("#page=" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"YouGov octobre 2026 : base ou lien de page incohérent ({hypothesis})")
            if abs(sum(row.get("value", 0) for row in rows) - 100) > 2.5:
                errors.append(f"YouGov octobre 2026 : écart d'arrondi supérieur à 2,5 points ({hypothesis})")

        cluster_oct_source = "cluster17-presidentielle-2026-10-26"
        cluster_oct_items = [row for row in items if row.get("source_id") == cluster_oct_source]
        cluster_oct_groups = {}
        for row in cluster_oct_items:
            cluster_oct_groups.setdefault(row.get("hypothesis"), []).append(row)
        expected_cluster_oct_bases = {1920, 1889, 1917}
        if len(cluster_oct_groups) != 3 or len(cluster_oct_items) != 31:
            errors.append("Cluster17 / Politico 26 octobre 2026 : trois hypothèses distinctes et 31 résultats attendus")
        if {rows[0].get("expressed_base") for rows in cluster_oct_groups.values() if rows} != expected_cluster_oct_bases:
            errors.append("Cluster17 octobre 2026 : les trois bases utiles attendues sont absentes ou incohérentes")
        expected_cluster_oct_counts = {10, 11}
        for hypothesis, rows in cluster_oct_groups.items():
            if len(rows) not in expected_cluster_oct_counts or abs(sum(row.get("value", 0) for row in rows) - 100) > 0.2:
                errors.append(f"Cluster17 octobre 2026 : groupe incomplet ou total incohérent ({hypothesis})")
            if any("#page=" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"Cluster17 octobre 2026 : lien de page absent ({hypothesis})")

        ipsos_oct_source = "ipsos-bva-presidentielle-2026-10-24"
        ipsos_oct_items = [row for row in items if row.get("source_id") == ipsos_oct_source]
        ipsos_oct_groups = {}
        for row in ipsos_oct_items:
            ipsos_oct_groups.setdefault(row.get("hypothesis"), []).append(row)
        expected_ipsos_bases = {1057, 1060, 1048, 1069}
        if len(ipsos_oct_groups) != 4 or len(ipsos_oct_items) != 42:
            errors.append("Ipsos BVA / Le Parisien 24 octobre 2026 : quatre hypothèses distinctes et 42 résultats attendus")
        if {rows[0].get("expressed_base") for rows in ipsos_oct_groups.values() if rows} != expected_ipsos_bases:
            errors.append("Ipsos BVA octobre 2026 : bases exprimées des quatre hypothèses incohérentes")
        for hypothesis, rows in ipsos_oct_groups.items():
            if abs(sum(row.get("value", 0) for row in rows) - 100) > 0.1:
                errors.append(f"Ipsos BVA octobre 2026 : scores non totalisés à 100 ({hypothesis})")
            if any(not row.get("margin") or "#page=" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"Ipsos BVA octobre 2026 : marge individuelle ou lien de page absent ({hypothesis})")

        expected_october = {
            "opinionway-presidentielle-2026-10-15": (12, 1, {731}),
            "elabe-presidentielle-2026-10-17": (66, 6, {None}),
            "toluna-presidentielle-2026-10-23": (55, 5, {1372, 1357, 1360, 1343, 1323}),
            "opinionway-presidentielle-2026-10-22": (13, 1, {680}),
        }
        for source_id, (expected_count, expected_groups, expected_bases) in expected_october.items():
            source_rows = [row for row in items if row.get("source_id") == source_id]
            groups = {}
            for row in source_rows:
                groups.setdefault(row.get("hypothesis"), []).append(row)
            if len(source_rows) != expected_count or len(groups) != expected_groups:
                errors.append(f"Archive octobre 2026 : nombre d'observations ou d'hypothèses incorrect ({source_id})")
            if {rows[0].get("expressed_base") for rows in groups.values() if rows} != expected_bases:
                errors.append(f"Archive octobre 2026 : bases utiles incohérentes ({source_id})")
            for hypothesis, rows in groups.items():
                if abs(sum(row.get("value", 0) for row in rows) - 100) > 0.1:
                    errors.append(f"Archive octobre 2026 : scores non totalisés à 100 ({source_id} / {hypothesis})")
                if any("#page=" not in str(row.get("source_url") or "") for row in rows):
                    errors.append(f"Archive octobre 2026 : lien de page absent ({source_id} / {hypothesis})")
        toluna_nov_source = "toluna-presidentielle-2026-11-09"
        toluna_nov_items = [row for row in items if row.get("source_id") == toluna_nov_source]
        toluna_nov_groups = {}
        for row in toluna_nov_items:
            toluna_nov_groups.setdefault(row.get("hypothesis"), []).append(row)
        expected_toluna_nov = {
            "Hypothèse 1 — Édouard Philippe, Dominique de Villepin et David Lisnard (résultats publiés, page 37)": (12, 1370, 37),
            "Hypothèse 2 — Gabriel Attal, Dominique de Villepin et David Lisnard (résultats publiés, page 39)": (12, 1367, 39),
            "Hypothèse 3 — Gabriel Attal et Édouard Philippe (résultats publiés, page 41)": (11, 1351, 41),
            "Hypothèse 4 — Édouard Philippe candidat unique du centre (résultats publiés, page 44)": (10, 1339, 44),
            "Hypothèse 5 — Gabriel Attal candidat unique du centre (résultats publiés, page 47)": (10, 1336, 47),
        }
        if len(toluna_nov_groups) != 5 or len(toluna_nov_items) != 55:
            errors.append("Toluna Harris Interactive 9 novembre 2026 : cinq hypothèses distinctes et 55 résultats attendus")
        if set(toluna_nov_groups) != set(expected_toluna_nov):
            errors.append("Toluna Harris Interactive 9 novembre 2026 : libellés des cinq hypothèses incohérents")
        for hypothesis, (expected_count, expected_base, page) in expected_toluna_nov.items():
            hypothesis_rows = toluna_nov_groups.get(hypothesis, [])
            if len(hypothesis_rows) != expected_count:
                errors.append(f"Toluna novembre 2026 : nombre de candidats incohérent ({hypothesis})")
            if any(row.get("expressed_base") != expected_base for row in hypothesis_rows):
                errors.append(f"Toluna novembre 2026 : base exprimée incohérente ({hypothesis})")
            if round(sum(row.get("value", 0) for row in hypothesis_rows), 1) != 100:
                errors.append(f"Toluna novembre 2026 : les scores ne totalisent pas 100 ({hypothesis})")
            if any(not row.get("margin") or f"#page={page}" not in str(row.get("source_url") or "") for row in hypothesis_rows):
                errors.append(f"Toluna novembre 2026 : marge globale ou lien de page absent ({hypothesis})")

        elabe_nov14_source = "elabe-presidentielle-2026-11-14"
        elabe_nov14_items = [row for row in items if row.get("source_id") == elabe_nov14_source]
        elabe_nov14_groups = {}
        for row in elabe_nov14_items:
            elabe_nov14_groups.setdefault(row.get("hypothesis"), []).append(row)
        expected_elabe_nov14 = {
            "Configuration Q3 — première liste publiée (page 6)": (11, 1050, 100.0, None),
            "Hypothèse Q4 — Gabriel Attal remplace Édouard Philippe dans la liste du centre (résultats publiés, Q4, page 7)": (11, 1028, 100.0, 7),
            "Hypothèse Q5 — Édouard Philippe et Gabriel Attal tous deux candidats (résultats publiés, Q5, page 8)": (11, 1046, 100.0, 8),
            "Hypothèse Q6 — François Ruffin et David Lisnard candidats (résultats publiés, Q6, page 8)": (11, 1046, 100.0, 8),
            "Hypothèse Q7 — Édouard Philippe et David Lisnard candidats, sans Marine Tondelier (résultats publiés, Q7, page 9)": (10, 1048, 100.0, 9),
            "Hypothèse Q8 — Natacha Polony et Teddy Riner candidats avec le bloc central et la droite (résultats publiés, Q8, page 9)": (14, 1076, 100.0, 9),
        }
        if len(elabe_nov14_groups) != 6 or len(elabe_nov14_items) != 68:
            errors.append("Elabe 14 novembre 2026 : six hypothèses distinctes et 68 résultats attendus")
        if set(elabe_nov14_groups) != set(expected_elabe_nov14):
            errors.append("Elabe 14 novembre 2026 : libellés des six hypothèses incohérents")
        for hypothesis, (expected_count, expected_base, expected_total, page) in expected_elabe_nov14.items():
            rows = elabe_nov14_groups.get(hypothesis, [])
            if len(rows) != expected_count or any(row.get("expressed_base") != expected_base for row in rows):
                errors.append(f"Elabe novembre 2026 : effectif ou base incohérent ({hypothesis})")
            if abs(sum(row.get("value", 0) for row in rows) - expected_total) > 0.01:
                errors.append(f"Elabe novembre 2026 : total publié incohérent ({hypothesis})")
            if any(not row.get("margin") or "10375-pres-iv-elabe-14-novembre.pdf" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"Elabe novembre 2026 : marge générale ou notice primaire absente ({hypothesis})")
            if page is not None and any(f"#page={page}" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"Elabe novembre 2026 : lien de page absent ({hypothesis})")

        cluster17_nov30_source = "cluster17-presidentielle-2026-11-30"
        cluster17_nov30_items = [row for row in items if row.get("source_id") == cluster17_nov30_source]
        cluster17_nov30_groups = {}
        for row in cluster17_nov30_items:
            cluster17_nov30_groups.setdefault(row.get("hypothesis"), []).append(row)
        expected_cluster17_nov30 = {
            "Hypothèse 1 — scénario 1 publié (tableau des résultats, page 15)": (16, 1092, 15),
            "Hypothèse 2 — scénario 2 publié (tableau des résultats, page 16)": (13, 1065, 16),
            "Hypothèse 3 — scénario 3 publié (tableau des résultats, page 17)": (10, 1031, 17),
            "Hypothèse 4 — scénario 4 publié (tableau des résultats, page 18)": (9, 995, 18),
            "Hypothèse 5 — scénario 5 publié (tableau des résultats, page 19)": (9, 1014, 19),
        }
        if len(cluster17_nov30_groups) != 5 or len(cluster17_nov30_items) != 57:
            errors.append("Cluster17 30 novembre 2026 : cinq hypothèses distinctes et 57 résultats attendus")
        if set(cluster17_nov30_groups) != set(expected_cluster17_nov30):
            errors.append("Cluster17 30 novembre 2026 : libellés des cinq hypothèses incohérents")
        for hypothesis, (expected_count, expected_base, page) in expected_cluster17_nov30.items():
            rows = cluster17_nov30_groups.get(hypothesis, [])
            if len(rows) != expected_count or any(row.get("expressed_base") != expected_base for row in rows):
                errors.append(f"Cluster17 novembre 2026 : effectif ou base pondérée incohérent ({hypothesis})")
            if abs(sum(row.get("value", 0) for row in rows) - 100) > 0.01:
                errors.append(f"Cluster17 novembre 2026 : total publié incohérent ({hypothesis})")
            if any(not row.get("margin") or f"#page={page}" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"Cluster17 novembre 2026 : marge ou lien de page absent ({hypothesis})")

        cluster17_nov11_source = "cluster17-presidentielle-2026-11-11"
        cluster17_nov11_items = [row for row in items if row.get("source_id") == cluster17_nov11_source]
        expected_cluster17_nov11 = {
            "Hypothèse 1 — candidats traditionnels (résultats publiés, page 15)": (11, 899, 15),
            "Hypothèse 2 — Gabriel Attal (résultats publiés, page 16)": (11, 888, 16),
            "Hypothèse 3 — Christine Lagarde (résultats publiés, page 17)": (11, 883, 17),
            "Hypothèse 4 — 18 candidatures (résultats publiés, page 18)": (18, 899, 18),
        }
        grouped_cluster17_nov11 = {}
        for row in cluster17_nov11_items:
            grouped_cluster17_nov11.setdefault(row.get("hypothesis"), []).append(row)
        if len(grouped_cluster17_nov11) != 4 or len(cluster17_nov11_items) != 51:
            errors.append("Cluster17 11 novembre 2026 : quatre hypothèses et 51 résultats attendus")
        if set(grouped_cluster17_nov11) != set(expected_cluster17_nov11):
            errors.append("Cluster17 11 novembre 2026 : libellés des hypothèses incohérents")
        for hypothesis, (count, base, page) in expected_cluster17_nov11.items():
            rows = grouped_cluster17_nov11.get(hypothesis, [])
            if len(rows) != count or any(row.get("expressed_base") != base or not row.get("margin") for row in rows):
                errors.append(f"Cluster17 novembre 2026 : effectif, base ou marge incohérent ({hypothesis})")
            if abs(sum(row.get("value", 0) for row in rows) - 100) > 0.01 or any(f"#page={page}" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"Cluster17 novembre 2026 : total ou page primaire incohérent ({hypothesis})")

        opinionway_nov12_source = "opinionway-presidentielle-2026-11-12"
        opinionway_nov12_items = [row for row in items if row.get("source_id") == opinionway_nov12_source]
        opinionway_nov12_groups = {}
        for row in opinionway_nov12_items:
            opinionway_nov12_groups.setdefault(row.get("hypothesis"), []).append(row)
        if len(opinionway_nov12_groups) != 2 or len(opinionway_nov12_items) != 27:
            errors.append("OpinionWay 12 novembre 2026 : deux hypothèses de premier tour et 27 candidatures attendues")
        expected_opinionway_nov12 = {
            "Hypothèse 1 — avec Teddy Riner (résultats publiés, page 13)": (14, 611, 13),
            "Hypothèse 2 — sans Teddy Riner (résultats publiés, page 14)": (13, 600, 14),
        }
        for hypothesis, (count, base, page) in expected_opinionway_nov12.items():
            rows = opinionway_nov12_groups.get(hypothesis, [])
            if len(rows) != count or any(row.get("expressed_base") != base for row in rows):
                errors.append(f"OpinionWay novembre 2026 : effectif ou base incohérent ({hypothesis})")
            if any(f"#page={page}" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"OpinionWay novembre 2026 : lien de page absent ({hypothesis})")
        opinionway_nov12_text = [row for row in opinionway_nov12_items if row.get("value") is None]
        if len(opinionway_nov12_text) != 1 or opinionway_nov12_text[0].get("candidate") != "Karim Bouamrane" or opinionway_nov12_text[0].get("value_display") != "<1 %":
            errors.append("OpinionWay novembre 2026 : valeur « <1 % » de Karim Bouamrane doit rester textuelle")
        for hypothesis, rows in opinionway_nov12_groups.items():
            if abs(sum(row.get("value", 0) or 0 for row in rows) - 100) > 0.01:
                errors.append(f"OpinionWay novembre 2026 : total numérique incohérent ({hypothesis})")

        yougov_nov19_source = "yougov-presidentielle-2026-11-19"
        yougov_nov19_items = [row for row in items if row.get("source_id") == yougov_nov19_source]
        expected_yougov_nov19 = {
            "Hypothèse 1 — liste principale (résultats pondérés, page 21)": (12, 656, 21, 100),
            "Hypothèse 2 — Gabriel Attal (résultats pondérés, page 22)": (11, 653, 22, 101),
            "Hypothèse 3 — Édouard Philippe (résultats pondérés, page 23)": (11, 652, 23, 101),
            "Hypothèse 4 — Édouard Philippe seul (résultats pondérés, page 24)": (8, 608, 24, 100),
            "Hypothèse 5 — offre élargie (résultats pondérés, pages 25)": (14, 661, 25, 102),
        }
        grouped_yougov_nov19 = {}
        for row in yougov_nov19_items:
            grouped_yougov_nov19.setdefault(row.get("hypothesis"), []).append(row)
        if len(grouped_yougov_nov19) != 5 or len(yougov_nov19_items) != 56:
            errors.append("YouGov 19 novembre 2026 : cinq hypothèses et 56 résultats attendus")
        if set(grouped_yougov_nov19) != set(expected_yougov_nov19):
            errors.append("YouGov 19 novembre 2026 : libellés des hypothèses incohérents")
        for hypothesis, (count, base, page, total) in expected_yougov_nov19.items():
            rows = grouped_yougov_nov19.get(hypothesis, [])
            if len(rows) != count or any(row.get("expressed_base") != base or not row.get("margin") for row in rows):
                errors.append(f"YouGov novembre 2026 : effectif, base ou mention de marge absente ({hypothesis})")
            if abs(sum(row.get("value", 0) for row in rows) - total) > 0.01 or any(f"#page={page}" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"YouGov novembre 2026 : total publié ou page primaire incohérent ({hypothesis})")

        opinionway_dec2_source = "opinionway-presidentielle-2026-12-02"
        opinionway_dec2_items = [row for row in items if row.get("source_id") == opinionway_dec2_source]
        if len(opinionway_dec2_items) != 14:
            errors.append("OpinionWay / RCF-La Vie 2 décembre 2026 : 14 candidatures de premier tour attendues")
        if len({row.get("hypothesis") for row in opinionway_dec2_items}) != 1:
            errors.append("OpinionWay / RCF-La Vie 2 décembre 2026 : une seule hypothèse de premier tour attendue")
        if any(row.get("expressed_base") != 578 for row in opinionway_dec2_items):
            errors.append("OpinionWay / RCF-La Vie 2 décembre 2026 : base des votes exprimés (578) incohérente")
        if any("aucune marge pour les 578 votes exprimés" not in str(row.get("margin") or "") for row in opinionway_dec2_items):
            errors.append("OpinionWay / RCF-La Vie 2 décembre 2026 : absence de marge publiée pour la base 578 non documentée")
        if abs(sum(row.get("value", 0) for row in opinionway_dec2_items) - 100) > 0.01:
            errors.append("OpinionWay / RCF-La Vie 2 décembre 2026 : scores publiés non totalisés à 100 %")
        if any("#page=10" not in str(row.get("source_url") or "") or "10406-pres-barometre-de-l-election-vague-1-opinionway-2-decembre.pdf" not in str(row.get("source_url") or "") for row in opinionway_dec2_items):
            errors.append("OpinionWay / RCF-La Vie 2 décembre 2026 : lien vers le tableau primaire absent")

        opinionway_nov26_source = "opinionway-presidentielle-2026-11-26"
        opinionway_nov26_items = [row for row in items if row.get("source_id") == opinionway_nov26_source]
        if len(opinionway_nov26_items) != 15:
            errors.append("OpinionWay / CNews 26 novembre 2026 : 15 candidatures de premier tour attendues")
        opinionway_nov26_groups = {row.get("hypothesis") for row in opinionway_nov26_items}
        if len(opinionway_nov26_groups) != 1:
            errors.append("OpinionWay 26 novembre 2026 : une seule hypothèse de premier tour attendue")
        if any(row.get("expressed_base") != 596 for row in opinionway_nov26_items):
            errors.append("OpinionWay 26 novembre 2026 : base des votes exprimés (596) incohérente")
        numeric_rows = [row for row in opinionway_nov26_items if isinstance(row.get("value"), (int, float))]
        display_rows = [row for row in opinionway_nov26_items if row.get("value") is None]
        if len(numeric_rows) != 14 or round(sum(row.get("value", 0) for row in numeric_rows), 1) != 100:
            errors.append("OpinionWay 26 novembre 2026 : 14 scores numériques attendus, totalisant 100 %")
        if len(display_rows) != 1 or display_rows[0].get("candidate") != "Karim Bouamrane" or display_rows[0].get("value_display") != "<1 %":
            errors.append("OpinionWay 26 novembre 2026 : Karim Bouamrane doit rester affiché textuellement « <1 % »")
        if any("#page=12" not in str(row.get("source_url") or "") or "10400-pres-iv-vague-5-opinionway-26-novembre.pdf" not in str(row.get("source_url") or "") for row in opinionway_nov26_items):
            errors.append("OpinionWay 26 novembre 2026 : lien vers le tableau primaire de premier tour absent")

        ifop_nov3_source = "ifop-presidentielle-2026-11-03"
        ifop_nov3_items = [row for row in items if row.get("source_id") == ifop_nov3_source]
        ifop_nov3_groups = {}
        for row in ifop_nov3_items:
            ifop_nov3_groups.setdefault(row.get("hypothesis"), []).append(row)
        expected_ifop_nov3 = {
            "Hypothèse 1 — Gabriel Attal, Édouard Philippe, Bruno Retailleau et David Lisnard candidats": (12, 956, 100.0),
            "Hypothèse 2 — Gabriel Attal candidat du bloc central, Bruno Retailleau candidat des Républicains et David Lisnard candidat": (11, 943, 100.0),
            "Hypothèse 3 — Édouard Philippe candidat du bloc central et Bruno Retailleau seul candidat à droite": (10, 944, 100.0),
            "Hypothèse 4 — Édouard Philippe candidat du bloc central et David Lisnard seul candidat de droite": (10, 955, 99.5),
        }
        if len(ifop_nov3_groups) != 4 or len(ifop_nov3_items) != 43:
            errors.append("IFOP / LCI 3 novembre 2026 : quatre hypothèses distinctes et 43 résultats attendus")
        if set(ifop_nov3_groups) != set(expected_ifop_nov3):
            errors.append("IFOP / LCI 3 novembre 2026 : libellés des hypothèses incohérents")
        for hypothesis, (expected_count, expected_base, expected_total) in expected_ifop_nov3.items():
            rows = ifop_nov3_groups.get(hypothesis, [])
            if len(rows) != expected_count or any(row.get("expressed_base") != expected_base for row in rows):
                errors.append(f"IFOP novembre 2026 : effectif ou base incohérent ({hypothesis})")
            if abs(sum(row.get("value", 0) for row in rows) - expected_total) > 0.01:
                errors.append(f"IFOP novembre 2026 : total publié incohérent ({hypothesis})")
            if any(not row.get("margin") or "10351-pres-iv-ifop-lci-3-novembre.pdf" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"IFOP novembre 2026 : notice primaire ou information d'incertitude absente ({hypothesis})")

        scenario_source = "ifop-presidentielle-2027-v8"
        scenario_items = [row for row in items if row.get("source_id") == scenario_source]
        expected_ifop_dec1 = {
            "Hypothèse 1 — Offre élargie": (15, 1089, 9),
            "Hypothèse 2 — Quatre candidats de la droite et du centre": (13, 1096, 9),
            "Hypothèse 3 — Édouard Philippe et David Lisnard": (11, 1086, 11),
            "Hypothèse 4 — Gabriel Attal candidat unique de la droite et du centre": (8, 1013, 12),
            "Hypothèse 5 — Édouard Philippe candidat unique de la droite et du centre": (8, 1036, 13),
            "Hypothèse 6 — Bruno Retailleau candidat unique de la droite et du centre": (8, 1010, 14),
            "Hypothèse 7 — David Lisnard candidat unique de la droite et du centre": (8, 1030, 15),
        }
        grouped_ifop_dec1 = {}
        for row in scenario_items:
            grouped_ifop_dec1.setdefault(row.get("hypothesis"), []).append(row)
        if len(grouped_ifop_dec1) != 7 or len(scenario_items) != 71:
            errors.append("IFOP 1er décembre 2026 : sept hypothèses distinctes et 71 résultats attendus")
        if set(grouped_ifop_dec1) != set(expected_ifop_dec1):
            errors.append("IFOP 1er décembre 2026 : libellés des hypothèses incohérents")
        for hypothesis, (expected_count, expected_base, page) in expected_ifop_dec1.items():
            rows = grouped_ifop_dec1.get(hypothesis, [])
            if len(rows) != expected_count or any(row.get("expressed_base") != expected_base or not row.get("margin") for row in rows):
                errors.append(f"IFOP décembre 2026 : effectif, base ou marge incohérent ({hypothesis})")
            if any(f"#page={page}" not in str(row.get("source_url") or "") for row in rows):
                errors.append(f"IFOP décembre 2026 : lien vers la page de l'hypothèse absent ({hypothesis})")


validate_ifop()
validate_archive()

if errors:
    print(f"ÉCHEC : {len(errors)} anomalie(s) dans les données de sondages")
    for error in errors:
        print(f"  - {error}")
    raise SystemExit(1)

print("SONDAGES OK : doublons, chronologie, scénarios et scores contrôlés ; les valeurs textuelles sont conservées hors calcul numérique.")
