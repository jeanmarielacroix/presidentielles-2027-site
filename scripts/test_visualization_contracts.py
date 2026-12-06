#!/usr/bin/env python3
"""Static regression contracts for critical election visualizations.

These checks protect important data-selection and interpretation rules in the
inline browser code. They complement (but do not replace) browser-level tests.
"""
from __future__ import annotations

import html as html_lib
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
    # Quick-read card must expose the full, canonical set of fifteen comparison themes.
    expected_quick_themes = [
        "Pouvoir d'achat et travail",
        "Économie, industrie et entreprises",
        "Budget, dette et fiscalité",
        "Retraites",
        "Santé et protection sociale",
        "Éducation et jeunesse",
        "Logement",
        "Sécurité et justice",
        "Immigration",
        "Écologie et énergie",
        "Agriculture et alimentation",
        "Institutions et démocratie",
        "Europe et international",
        "Défense",
        "Numérique et recherche",
    ]
    quick_themes_match = re.search(
        r'<ol[^>]*id="quickThemes"[^>]*>(.*?)</ol>', source, flags=re.DOTALL
    )
    if not quick_themes_match:
        errors.append("lecture rapide : liste des 15 thèmes absente")
    else:
        quick_themes = [
            html_lib.unescape(re.sub(r"<[^>]+>", "", item)).strip()
            for item in re.findall(r"<li[^>]*>(.*?)</li>", quick_themes_match.group(1), flags=re.DOTALL)
        ]
        if quick_themes != expected_quick_themes:
            errors.append("lecture rapide : la liste doit contenir exactement les 15 thèmes canoniques dans l'ordre")

    # Poll-history rendering uses only documented Ipsos BVA waves; IFOP data remain withheld.
    require(
        "archives des sondages : filtres par institut, hypothèse et période",
        r'id="pollArchiveInstitute".*?id="pollArchiveHypothesis".*?id="pollArchiveFrom".*?id="pollArchiveTo"',
    )
    require(
        "archives des sondages : rendu du tableau filtré",
        r"function drawPollArchive\(\).*?POLL\.archive.*?pollArchiveCount.*?pollArchiveTable",
    )
    require(
        "archives des sondages : rendu déclenché après chargement",
        r"drawPoll\(\);drawPollArchive\(\);",
    )
    require(
        "résultats IFOP : blocage de l’affichage sans autorisation",
        r'if\(POLL\.status==="withheld"&&!\(POLL\.series\|\|\[\]\)\.length\)[\s\S]*?return;',
    )
    require(
        "historique des sondages : sélection des cinq premières séries",
        r"topFourNames=sortCandidates\(\(POLL\.results\|\|\[\]\)\.map\(r=>r\[0\]\)\).*?slice\(0,4\).*?topFiveNames=\[\.\.\.topFourNames.*?lisnardName",
    )
    require(
        "Kalman : David Lisnard ajouté depuis les observations Cluster17",
        r"lisnardRows=.*?institute===\"Cluster17\".*?POLL\.series\.push\(\{candidate:\"David Lisnard\"",
    )
    require(
        "intentions de vote : couleurs individuelles identiques au Kalman",
        r"fill=\"\'+candidateColor\(d\[0\]\)\+\'\"",
    )
    require(
        "horodatage : manifeste de génération affiché dans la page",
        r'id="pageGenerated".*?data/build-info\.json',
    )
    if "archiveDateFrom" in source or "archiveDateTo" in source:
        errors.append("Kalman : les sélecteurs de date doivent être absents")

    require(
        "historique : axe temporel commençant au 1er mai 2026",
        r'graphStart="2026-05-01".*?parse\(graphStart\)',
    )
    require(
        "historique : observations Ipsos limitées à la période historique",
        r'pts=s\.points\.filter\(.*?p\.date>=graphStart',
    )
    require(
        "historique : périmètre explicitement limité à Ipsos BVA",
        r'Historique : Ipsos BVA.*?quatre vagues officielles.*?Dernière comparaison : PrésiTrack.*?Instituts et scénarios conservés séparément',
    )
    require(
        "dernière vague PrésiTrack chargée séparément",
        r'fetch\("data/polls-presitrack\.json".*?POLL\.presitrack=d',
    )
    require(
        "PrésiTrack : trois hypothèses accessibles",
        r'id="pollScenarioSelect".*?both-centre.*?attal-centre.*?philippe-centre',
    )
    require(
        "palette des candidats stable et accessible",
        r"function candidateColor\(name\).*?marine le pen.*?eric zemmour.*?return fixed\[key\]",
    )
    require(
        "échelle Kalman adaptative avec marge",
        r"maxObserved=Math\.max.*?Math\.ceil\(\(maxObserved\+2\)/5\)\*5",
    )
    require(
        "propositions Sarah Knafo chargées dans le corpus Zemmour",
        r'fetch\("data/propositions-knafo-zemmour\.json".*?rows\.push\(\.\.\.knRows\)',
    )
    require(
        "historique : points Ipsos observés reliés entre eux",
        r'if\(pts\.length>1\)out\+=[\s\S]*?Intentions Ipsos BVA observées reliées',
    )
    require(
        "historique : filtre de Kalman recalculé sur les seules observations Ipsos",
        r'Filtre de Kalman scalaire[\s\S]*?for\(let i=1;i<pts\.length;i\+\+\).*?pts\[i\]\.margin',
    )
    require(
        "historique : traits affinés pour le lissage et la projection",
        r'stroke-width="1\.4".*?stroke-width="1\.3"',
    )

    require(
        "historique : les archives multi-instituts ne sont pas injectées dans la série Ipsos",
        r'const archivePoints=\[\];[\s\S]*?observedDates=.*?ordered\.flatMap',
    )
    require(
        "classement des candidats : score de la dernière vague PrésiTrack décroissant",
        r"function sortCandidates\(names\).*?pollScore\(a\).*?pollScore\(b\)",
    )
    require(
        "intentions de vote et Kalman : couleur commune par candidat",
        r"color=candidateColor\(r\.candidate\).*?const color=candidateColor\(s\.candidate\)",
    )
    require(
        "barres du classement : remplissage et contour utilisent la couleur du candidat",
        r"color=candidateColor\(r\.candidate\).*?fill=\"\x27\+color\+\x27\" stroke=\"\x27\+color\+\x27\"",
    )

    require(
        "Kalman : seules les cinq premières intentions de vote avec historique sont affichées",
        r"topFiveNames=sortCandidates\(\(POLL\.results\|\|\[\]\)\.map\(r=>r\[0\]\)\).*?slice\(0,5\).*?topFiveNames\.map\(name=>series\.find\(s=>candidateKey\(s\.candidate\)===candidateKey\(name\)\)\)",
    )

    require(
        "historique Kalman : hauteur accrue pour séparer les courbes",
        r"w=960,h=620,left=78,right=30,top=34,bottom=82,plotH=h-top-bottom",
    )
    require(
        "baromètre : résultats triés par valeur publiée",
        r"barResults=.*?\.sort\(\(a,b\)=>b\.value-a\.value",
    )

    require(
        "Kalman : projection en trait continu sans pointillés",
        r'forecast.map\(p=>x\(p.date\).*?stroke-width="1\.3" stroke-linecap="round"/>',
    )
    require(
        "Kalman : enveloppe d’incertitude conservée",
        r'bandUpper.*?bandLower.*?opacity="\.09"',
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
        "treemap : répartition budgétaire par candidat",
        r"data/treemap-repartition-candidats\.json",
    )
    require(
        "treemap : rubriques sans donnée affichées À définir",
        r"À définir",
    )
    require(
        "treemap : pourcentage rapporté au budget total du candidat",
        r"part de chaque rubrique dans le budget total du candidat",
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
    presitrack_file = HTML_FILE.parent / "data" / "polls-presitrack.json"
    try:
        presitrack = json.loads(presitrack_file.read_text(encoding="utf-8"))
        if presitrack["date"] != "2026-11-12":
            errors.append("PrésiTrack : date de la vague 4 incorrecte")
        if presitrack["attribution_required"] != "Sondage OpinionWay pour Les Echos et Radio classique":
            errors.append("PrésiTrack : mention d’attribution officielle absente ou incorrecte")
        scenarios = {item["id"]: item for item in presitrack["scenarios"]}
        if set(scenarios) != {"both-centre", "attal-centre", "philippe-centre"}:
            errors.append("PrésiTrack : les trois hypothèses officielles doivent être présentes")
        if len(scenarios["both-centre"]["results"]) != 12:
            errors.append("PrésiTrack : l’hypothèse 1 doit contenir les douze candidats")
        scores = {item["candidate"]: item["value"] for item in scenarios["both-centre"]["results"]}
        if scores.get("Marine Le Pen") != 34 or scores.get("Jean-Luc Mélenchon") != 17 or scores.get("David Lisnard") != 10:
            errors.append("PrésiTrack : scores de l’hypothèse 1 différents du rapport officiel")
        if presitrack["sample_size"] != 982 or presitrack["uncertainty"] != {"min": 1.4, "max": 3.1, "unit": "points", "note": presitrack["uncertainty"]["note"]}:
            errors.append("PrésiTrack : base ou marge d’incertitude non conforme au rapport")
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        errors.append(f"PrésiTrack : fichier de données absent ou invalide ({exc})")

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
