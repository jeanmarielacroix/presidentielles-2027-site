# Présidentielles 2027 — Observatoire documentaire

Site statique indépendant pour comparer les propositions documentées et suivre les publications d'intentions de vote relatives à l'élection présidentielle française de 2027.

## Principes éditoriaux

- Les programmes écrits, propositions partielles et déclarations orales sont des catégories distinctes.
- Une absence de proposition vérifiée dans le corpus ne signifie pas une absence de position.
- Aucune note idéologique, aucun classement des candidats et aucune recommandation de vote.
- Les sondages sont présentés avec leur date, leur hypothèse, leur institut et leur notice technique. Ils ne sont pas des prédictions.

## Données

- **Intentions de vote récentes** : IFOP, publication du 1er décembre 2026, scénario « offre élargie », notice technique n°122961 déposée à la Commission des sondages.
- **Archives historiques 2025** : vagues IFOP (25 septembre), Cluster17 (3 octobre), Toluna Harris Interactive (8 octobre), Elabe (1er novembre), Odoxa (25 novembre) et Verian (12 décembre). Les données et leurs métadonnées sont dans data/sondages-archives.json. Trois vagues 2026 vérifiées ont été ajoutées (Cluster17 du 30 novembre, Elabe du 14 novembre, IFOP du 18 novembre). Les archives sont représentées par des marqueurs distincts, filtrables par institut et hypothèse, et n'entrent pas dans le filtre de Kalman IFOP.
- **Hypothèses** : chaque vague importée est explicitement étiquetée. Pour les enquêtes multi-scénarios, l'archive actuelle ne reprend qu'une hypothèse identifiée ; les scénarios alternatifs restent à intégrer séparément.
- **Republications** : la notice Verian du 27 novembre 2025 reprend le terrain et les résultats de la vague publiée le 12 décembre ; elle n'est pas comptée comme une seconde vague.
- **Enquêtes contextuelles** : les études de potentiel électoral, de popularité, de duel ou d'opinion sur un tandem ne sont pas des intentions de vote de premier tour. L'étude Ipsos BVA / L'Opinion du 4 décembre 2025 reste donc exclue du graphique.
- **Programmes** : flux ouvert Ratio 2027, avec attribution à la source et respect de la Licence Ouverte 2.0.
- **Déclarations orales** : registre séparé dans data/declarations-orales.json. Seules les entrées sourcées et vérifiées doivent y être ajoutées.

## Exécution du budget de l’État

La carte « Évolution du budget de l’État » présente les données des Situations mensuelles budgétaires (SMB) de la Direction du Budget. Le jeu `data/budget-etat-smb.json` compare les cumuls d’exécution à fin octobre 2024, 2025 et 2026, et détaille les principaux postes de recettes et de dépenses. Les montants sont exprimés en milliards d’euros et restent liés au rapport PDF source. Les cumuls ne doivent pas être interprétés comme des flux mensuels ; les soldes du budget général et le solde général d’exécution sont distincts. La carte présente désormais une trajectoire mensuelle du solde général cumulé pour 2025 et 2026 (jusqu’à octobre), avec un lien vers chaque rapport mensuel source.

Source : [Direction du Budget — SMB 2026](https://www.budget.gouv.fr/documentation/situation-mensuelle-budget-letat/smb-2026), [rapport au 31 octobre 2026](https://www.budget.gouv.fr/documentation/file-download/34607#page=3).

## Actualisation

Les données de sondage sont éditorialisées et doivent être vérifiées manuellement à partir du rapport de l'institut et de la notice de la Commission des sondages. Le site ne prétend pas extraire automatiquement les résultats des sondages.

## Publication

Le site est servi par GitHub Pages depuis ce dépôt public. Le dépôt de développement reste séparé et privé.

## Sources

- [IFOP — Baromètre de l'élection présidentielle, vague 8](https://www.ifopgroup.com/article/barometre-de-lelection-presidentielle-vague-8-2/)
- [Notice technique IFOP n°122961 — Commission des sondages (PDF)](https://www.commission-des-sondages.fr/notices/files/notices/2026/decembre/10405-pres-iv-ifop-1er-decembre.pdf)
- [Archives et méthodologie détaillée des sondages 2025](docs/sondages-methodologie.md)
- [Commission des sondages — notices](https://www.commission-des-sondages.fr/notices/)
- [Ratio 2027 — données ouvertes](https://www.ratio2027.fr/donnees/programmes-2027.json)
- [Direction du Budget — Situations mensuelles budgétaires (SMB)](https://www.budget.gouv.fr/documentation/situation-mensuelle-budget-letat/smb-2026)

## Suivi des candidatures

- data/candidatures.json contient le statut daté des candidatures suivies et la source de chaque statut. Les retraits ne sont datés que lorsqu'une source les atteste ; une valeur null signifie qu'aucune date de retrait vérifiée n'est renseignée.
- Les fiches affichent les intentions de vote du dernier sondage IFOP disponible et sont triées par score décroissant. Il s'agit d'intentions de vote, pas d'une prévision ni d'un résultat électoral.
- Les vignettes sont récupérées depuis les miniatures des pages Wikipédia en français via l'API MediaWiki ; les initiales remplacent le portrait si aucune miniature n'est disponible. Les statuts ne valent pas validation officielle par le Conseil constitutionnel.
- Source de référence des statuts : [Swipe Your President — candidats](https://swipeyourpresident.com/candidats), données au 30 novembre 2026 ; compléments ponctuels attribués dans le fichier JSON.

## Documentation de maintenance

- [Feuille de route](TODO.md)
- [Prompt de référence et garde-fous éditoriaux](PROMPT.md)
