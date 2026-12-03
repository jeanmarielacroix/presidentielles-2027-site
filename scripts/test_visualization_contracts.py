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

if errors:
    print(f"ÉCHEC : {len(errors)} contrat(s) de visualisation rompu(s)")
    for error in errors:
        print(f"  - {error}")
    raise SystemExit(1)

print("VISUALISATIONS OK : 20 contrats de non-régression vérifiés.")
