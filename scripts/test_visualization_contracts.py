#!/usr/bin/env python3
"""Static regression contracts for critical election visualizations.

These checks protect important data-selection and interpretation rules in the
inline browser code. They complement (but do not replace) browser-level tests.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HTML_FILE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("index.html")
source = HTML_FILE.read_text(encoding="utf-8") if HTML_FILE.is_file() else ""


def require(label: str, pattern: str) -> None:
    if not re.search(pattern, source, flags=re.DOTALL):
        errors.append(label)


errors: list[str] = []
if not source:
    errors.append(f"fichier HTML absent ou vide : {HTML_FILE}")
else:
    # Poll history: ranking remains IFOP-based and the chart is intentionally
    # limited to the five leading series, not every candidate in the corpus.
    require(
        "historique des sondages : sélection des cinq premières séries",
        r"const ordered=\[\.\.\.series\]\.sort\(.*?\)\.slice\(0,5\)",
    )
    require(
        "horodatage : manifeste de génération affiché dans la page",
        r'id="pageGenerated".*?data/build-info\.json',
    )
    require(
        "historique : filtres de période appliqués aux observations IFOP",
        r'archiveDateFrom.*?archiveDateTo.*?p\.date>=selectedDateFrom.*?p\.date<=selectedDateTo',
    )

    require(
        "historique : axe temporel commençant au 1er novembre 2026",
        r'graphStart="2026-11-01".*?parse\(graphStart\)',
    )
    require(
        "historique : observations IFOP limitées au 1er novembre 2026 et après",
        r'pts=s\.points\.filter\(.*?p\.date>="2026-11-01"',
    )
    require(
        "historique : périmètre explicitement limité à IFOP et à l’offre élargie",
        r'Institut : IFOP.*?offre élargie.*?notice IFOP, page 8',
    )
    require(
        "historique : points IFOP observés reliés entre eux",
        r'if\(pts\.length>1\)out\+=[\s\S]*?Intentions IFOP observées reliées',
    )
    require(
        "historique : filtre de Kalman recalculé sur les seules observations IFOP",
        r'Filtre de Kalman scalaire[\s\S]*?for\(let i=1;i<pts\.length;i\+\+\)',
    )
    require(
        "historique : traits affinés pour le lissage et la projection",
        r'stroke-width="1\.4".*?stroke-width="1\.3"',
    )

    require(
        "historique : les archives multi-instituts ne sont pas injectées dans la série IFOP",
        r'const archivePoints=\[\];[\s\S]*?observedDates=.*?ordered\.flatMap',
    )
    require(
        "classement des candidats : score IFOP décroissant",
        r"function sortCandidates\(names\).*?pollScore\(a\).*?pollScore\(b\)",
    )
    require(
        "baromètre : résultats triés par valeur publiée",
        r"barResults=.*?\.sort\(\(a,b\)=>b\.value-a\.value",
    )

    # Kiviat: only declared candidates, five selectors, top-five defaults,
    # and counts must be described as documentary coverage rather than quality.
    require(
        "Kiviat : candidats déclarés triés selon le baromètre",
        r"function populateKiviatCandidates\(\).*?sortCandidates\(declaredCandidateNames\)",
    )
    require(
        "Kiviat : cinq sélecteurs synchronisés",
        r'\["kiviatA","kiviatB","kiviatC","kiviatD","kiviatE"\]',
    )
    require(
        "Kiviat : sélection initiale des cinq premiers candidats",
        r"const preferred=names\[i\]\|\|\"\"",
    )
    require(
        "Kiviat : avertissement sur l'interprétation des volumes",
        r"volumes mesurent la couverture documentaire, pas la qualité des programmes",
    )

    # Budget ledger and treemap: only declared candidates, only explicitly
    # annualized amounts, and no silent inclusion of funding/unknown categories.
    require(
        "registre budgétaire : filtre des candidatures déclarées",
        r"function renderBudgetLedger\(\).*?declaredCandidates.*?return;",
    )
    require(
        "registre budgétaire : recettes et dépenses uniquement",
        r"nature!==\"Recette\"&&nature!==\"Dépense\"",
    )
    require(
        "registre budgétaire : extraction des montants annualisés",
        r"extractAnnualSpend\(r\.proposal\)",
    )
    require(
        "treemap : filtre des candidatures déclarées",
        r"window\.drawBudgetTreemap=function\(\).*?declaredCandidates.*?return;",
    )
    require(
        "treemap : surfaces triées par montant décroissant",
        r"data\.sort\(\(a,b\)=>b\.value-a\.value\)",
    )
    require(
        "treemap : extraction des montants annualisés",
        r"const vals=window\.extractAnnualSpend\(r\.proposal\)",
    )

    # Financial pie charts must retain distinct green and red palettes and
    # disclose the underlying totals rather than only showing a visual ratio.
    require(
        "camemberts : palettes distinctes recettes vertes / dépenses rouges",
        r"const greens=\[.*?\],reds=\[.*?\]",
    )
    require(
        "camemberts : valeurs des recettes et dépenses explicitées",
        r"Recettes.*?moneyFmt\(c\.recettes\).*?Dépenses.*?moneyFmt\(c\.depenses\)",
    )

    # Public-finance dashboard: official source, same-month comparisons and verified values.
    require(
        "budget de l’État : carte dédiée et source SMB officielle",
        r'id="budget-etat".*?budget-etat-smb\.json',
    )
    require(
        "budget de l’État : comparaison à date identique",
        r"Comparaison à date identique.*?cumul de janvier à octobre",
    )
    require(
        "budget de l’État : distinction entre solde général et solde du budget général",
        r"solde général.*?solde du budget général",
    )
    require(
        "budget de l’État : graphique mensuel du solde général présent et initialisé",
        r'id="budgetSmbMonthly".*?renderMonthlyBalance\(data\)',
    )
    require(
        "budget de l’État : légende et distinction des années 2025/2026",
        r"2025.*?2026.*?Solde général cumulé",
    )
    budget_file = HTML_FILE.parent / "data" / "budget-etat-smb.json"
    try:
        budget = json.loads(budget_file.read_text(encoding="utf-8"))
        snapshots = {int(row["year"]): row for row in budget["snapshots"]}
        if snapshots[2026]["overall_balance"] != -134.172:
            errors.append("SMB : solde général 2026 différent du rapport officiel")
        if snapshots[2026]["total_expenses"] != 445.398:
            errors.append("SMB : dépenses 2026 différentes du rapport officiel")
        if snapshots[2026]["total_revenues"] != 316.791:
            errors.append("SMB : recettes 2026 différentes du rapport officiel")
        if set(snapshots) != {2024, 2025, 2026}:
            errors.append("SMB : comparaison à fin octobre incomplète")
        history = budget["monthly_balance_history"]["series"]
        if len(history) != 10 or [row["month"] for row in history] != list(range(1, 11)):
            errors.append("SMB : historique mensuel janvier-octobre incomplet ou désordonné")
        if history[0]["2025"] != -17.291 or history[0]["2026"] != -9.724:
            errors.append("SMB : soldes de janvier différents des rapports officiels")
        if history[-1]["2025"] != -136.172 or history[-1]["2026"] != -134.172:
            errors.append("SMB : soldes d’octobre différents des rapports officiels")
        if any(not row.get("source_url", "").startswith("https://www.budget.gouv.fr/documentation/file-download/") for row in history):
            errors.append("SMB : rapport PDF officiel manquant pour une observation mensuelle")
        for year in ("2025", "2026"):
            revenue_sum = sum(row["values"][year] for row in budget["revenue_categories"])
            expense_sum = sum(row["values"][year] for row in budget["expense_categories"])
            if abs(revenue_sum - snapshots[int(year)]["total_revenues"]) > 0.01:
                errors.append(f"SMB : agrégats de recettes {year} incohérents")
            if abs(expense_sum - snapshots[int(year)]["total_expenses"]) > 0.01:
                errors.append(f"SMB : agrégats de dépenses {year} incohérents")
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        errors.append(f"SMB : fichier de données absent ou invalide ({exc})")

if errors:
    print(f"ÉCHEC : {len(errors)} contrat(s) de visualisation rompu(s)")
    for error in errors:
        print(f"  - {error}")
    raise SystemExit(1)

print("VISUALISATIONS OK : contrats de non-régression vérifiés.")
