#!/usr/bin/env python3
"""Regression checks for the State budget SMB dataset.

Checks accounting identities with a 0.002 Md€ tolerance to accommodate
rounding in source tables; it does not infer or interpolate missing months.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

DATA_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
path = DATA_DIR / "budget-etat-smb.json"
errors: list[str] = []
TOLERANCE = 0.002


def fail(message: str) -> None:
    errors.append(message)


def number(value, label: str) -> float | None:
    try:
        result = float(value)
        if not math.isfinite(result):
            raise ValueError
        return result
    except (TypeError, ValueError):
        fail(f"{label}: valeur numérique invalide ({value!r})")
        return None


try:
    doc = json.loads(path.read_text(encoding="utf-8"))
except (OSError, UnicodeError, json.JSONDecodeError) as exc:
    raise SystemExit(f"ÉCHEC : lecture de {path} impossible ({exc})")

metadata = doc.get("metadata") if isinstance(doc, dict) else None
if not isinstance(metadata, dict):
    fail("metadata absentes")
else:
    for key in ("source_name", "period", "publication_date", "source_url", "archive_url"):
        if not str(metadata.get(key) or "").strip():
            fail(f"metadata.{key}: champ obligatoire absent")
    if metadata.get("unit") != "Md€":
        fail("metadata.unit: unité attendue Md€")

snapshots = doc.get("snapshots", []) if isinstance(doc, dict) else []
snapshot_by_year = {}
for i, row in enumerate(snapshots):
    label = f"snapshots[{i}]"
    if not isinstance(row, dict):
        fail(f"{label}: entrée non objet")
        continue
    year = row.get("year")
    if year in snapshot_by_year:
        fail(f"{label}: exercice dupliqué ({year})")
    snapshot_by_year[year] = row
    if row.get("month") not in range(1, 13):
        fail(f"{label}: mois invalide")
    fields = ("total_expenses", "total_revenues", "general_budget_balance",
              "special_accounts_balance", "overall_balance")
    values = {key: number(row.get(key), f"{label}.{key}") for key in fields}
    if all(values[key] is not None for key in fields):
        net = values["total_revenues"] - values["total_expenses"]
        if abs(net - values["general_budget_balance"]) > TOLERANCE:
            fail(f"{label}: recettes - dépenses incohérent avec le solde du budget général")
        combined = values["general_budget_balance"] + values["special_accounts_balance"]
        if abs(combined - values["overall_balance"]) > TOLERANCE:
            fail(f"{label}: solde général incohérent avec budget général + comptes spéciaux")

for category_key, total_key in (("revenue_categories", "total_revenues"),
                                ("expense_categories", "total_expenses")):
    categories = doc.get(category_key, [])
    if not isinstance(categories, list) or not categories:
        fail(f"{category_key}: catégories absentes")
        continue
    for year in ("2025", "2026"):
        values = []
        for i, category in enumerate(categories):
            if not isinstance(category, dict) or not str(category.get("label") or "").strip():
                fail(f"{category_key}[{i}]: libellé absent")
                continue
            year_values = category.get("values")
            value = number(year_values.get(year) if isinstance(year_values, dict) else None,
                           f"{category_key}[{i}].values.{year}")
            if value is not None:
                if value < 0:
                    fail(f"{category_key}[{i}].values.{year}: montant négatif")
                values.append(value)
        snapshot = snapshot_by_year.get(int(year))
        if snapshot and len(values) == len(categories):
            total = number(snapshot.get(total_key), f"snapshots.{year}.{total_key}")
            if total is not None and abs(sum(values) - total) > TOLERANCE:
                fail(f"{category_key}: somme {year} ({sum(values):.3f}) différente du total publié ({total:.3f})")

history = doc.get("monthly_balance_history", {}) if isinstance(doc, dict) else {}
series = history.get("series") if isinstance(history, dict) else None
if not isinstance(series, list) or not series:
    fail("monthly_balance_history.series: série absente")
else:
    months = []
    for i, row in enumerate(series):
        label = f"monthly_balance_history.series[{i}]"
        if not isinstance(row, dict):
            fail(f"{label}: entrée non objet")
            continue
        month = row.get("month")
        if not isinstance(month, int) or month not in range(1, 13):
            fail(f"{label}: mois invalide ({month!r})")
        else:
            months.append(month)
        if not str(row.get("source_url") or "").startswith("https://www.budget.gouv.fr/"):
            fail(f"{label}: lien vers le rapport officiel absent")
        for year in ("2025", "2026"):
            value = number(row.get(year), f"{label}.{year}")
            if value is not None and value > 0:
                fail(f"{label}.{year}: un solde déficitaire attendu est positif")
    if months != sorted(set(months)):
        fail("monthly_balance_history: mois dupliqués ou non chronologiques")
    if months != list(range(1, len(months) + 1)):
        fail("monthly_balance_history: séquence mensuelle discontinue ; ne pas interpoler les mois manquants")
    if len(months) > 10:
        fail("monthly_balance_history: mois futurs inattendus sans mise à jour des contrats")

if errors:
    print(f"ÉCHEC : {len(errors)} anomalie(s) dans les données SMB")
    for error in errors:
        print(f"  - {error}")
    raise SystemExit(1)

print("BUDGET SMB OK : identités comptables, agrégats, chronologie et liens officiels contrôlés.")
