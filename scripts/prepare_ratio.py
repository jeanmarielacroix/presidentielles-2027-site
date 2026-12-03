#!/usr/bin/env python3
"""Convert the official Ratio 2027 one-row-per-proposal CSV to site JSON."""
import csv, json, re, sys, unicodedata
from pathlib import Path
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
def key(s):
    s=unicodedata.normalize("NFKD", str(s or "").strip().lower())
    return re.sub(r"[^a-z0-9]+", "_", "".join(c for c in s if not unicodedata.combining(c))).strip("_")
def pick(row, *names):
    indexed={key(k):v for k,v in row.items()}
    for name in names:
        value=indexed.get(key(name), "")
        if value and str(value).strip():
            return str(value).strip()
    return ""
items=[]
with src.open(encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        candidate=pick(row,"candidat","candidate","nom_candidat","candidate_name")
        theme=pick(row,"theme","thématique","thematique","nom_theme")
        title=pick(row,"titre","title","intitule","intitulé")
        body=pick(row,"texte","text","proposition","mesure","description","contenu")
        effect=pick(row,"effet annoncé","effet_annonce","effet_citoyen","impact_citoyen")
        proposal="\n\n".join(x for x in (title,body) if x)
        if not candidate or not theme or not (proposal or effect):
            continue
        sources=pick(row,"sources","source","url_source","lien_source")
        items.append({
          "source_id":"ratio2027-programmes",
          "candidate":candidate,"theme":theme,"title":title,"text":body,
          "effect":effect,"proposal":proposal or effect,"source":sources,
          "page":pick(row,"repere_source","repere","reference","référence","page","chapitre"),
          "party":pick(row,"parti","party"),"year":pick(row,"annee_programme","année_programme","year"),
          "kind":"programme","date":pick(row,"date_controle","date_verification","date_mise_a_jour")
        })
themes={x["theme"] for x in items}; candidates={x["candidate"] for x in items}
if len(items)<5000 or len(themes)!=15 or len(candidates)<20:
    raise SystemExit(f"Ratio CSV validation failed: {len(items)} propositions, {len(candidates)} candidats, {len(themes)} thèmes")
dst.write_text(json.dumps(items,ensure_ascii=False),encoding="utf-8")
print(f"Ratio OK: {len(items)} propositions, {len(candidates)} candidats, {len(themes)} thèmes")
