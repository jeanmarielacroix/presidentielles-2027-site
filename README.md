# Présidentielles 2027 — Observatoire documentaire

Site statique indépendant pour comparer les propositions documentées et suivre les publications d'intentions de vote relatives à l'élection présidentielle française de 2027.

## Principes éditoriaux

- Les programmes écrits, propositions partielles et déclarations orales sont des catégories distinctes.
- Une absence de proposition vérifiée dans le corpus ne signifie pas une absence de position.
- Aucune note idéologique, aucun classement des candidats et aucune recommandation de vote.
- Les sondages sont présentés avec leur date, leur hypothèse, leur institut et leur notice technique. Ils ne sont pas des prédictions.

## Données

- **Intentions de vote récentes** : IFOP, publication du 1er décembre 2026, scénario « offre élargie », notice technique n°122961 déposée à la Commission des sondages.
- **Archive historique** : Verian pour L’Hémicycle, publication du 12 décembre 2025, hypothèse de référence. Les neuf personnalités testées dans cette hypothèse sont conservées dans `data/sondages-archives.json`. Le marqueur d’archive est distinct des observations IFOP et n’entre pas dans le filtre de Kalman.
- **Enquêtes contextuelles** : les études de potentiel électoral, de popularité, de duel ou d’opinion sur un tandem ne sont pas des intentions de vote de premier tour. Elles ne doivent pas être injectées dans le graphique des intentions de vote.
- **Programmes** : flux ouvert Ratio 2027, avec attribution à la source et respect de la Licence Ouverte 2.0.
- **Déclarations orales** : registre séparé dans data/declarations-orales.json. Seules les entrées sourcées et vérifiées doivent y être ajoutées.

## Actualisation

Les données de sondage sont éditorialisées et doivent être vérifiées manuellement à partir du rapport de l'institut et de la notice de la Commission des sondages. Le site ne prétend pas extraire automatiquement les résultats des sondages.

## Publication

Le site est servi par GitHub Pages depuis ce dépôt public. Le dépôt de développement reste séparé et privé.

## Sources

- [IFOP — Baromètre de l'élection présidentielle, vague 8](https://www.ifopgroup.com/article/barometre-de-lelection-presidentielle-vague-8-2/)
- [Notice technique IFOP n°122961 — Commission des sondages (PDF)](https://www.commission-des-sondages.fr/notices/files/notices/2026/decembre/10405-pres-iv-ifop-1er-decembre.pdf)
- [Verian / L’Hémicycle — notice officielle du 12 décembre 2025 (PDF)](https://www.commission-des-sondages.fr/notices/files/notices/2025/decembre/10035-pres-verian-lhemicycle-12-decembre.pdf)
- [Ipsos BVA / L’Opinion — étude sur le tandem Bardella–Le Pen (PDF)](https://www.commission-des-sondages.fr/notices/files/notices/2025/decembre/10027-pres-rn-ipsos-bva-lopinion-4-decembre.pdf) — étude de potentiel électoral, exclue du graphique d'intentions de vote.
- [Commission des sondages — notices](https://www.commission-des-sondages.fr/notices/)
- [Ratio 2027 — données ouvertes](https://www.ratio2027.fr/donnees/programmes-2027.json)

## Suivi des candidatures

- `data/candidatures.json` contient le statut daté des candidatures suivies et la source de chaque statut. Les retraits ne sont datés que lorsqu'une source les atteste ; une valeur `null` signifie qu'aucune date de retrait vérifiée n'est renseignée.
- Les fiches affichent les intentions de vote du dernier sondage IFOP disponible et sont triées par score décroissant. Il s'agit d'intentions de vote, pas d'une prévision ni d'un résultat électoral.
- Les vignettes sont récupérées depuis les miniatures des pages Wikipédia en français via l'API MediaWiki ; les initiales remplacent le portrait si aucune miniature n'est disponible. Les statuts ne valent pas validation officielle par le Conseil constitutionnel.
- Source de référence des statuts : [Swipe Your President — candidats](https://swipeyourpresident.com/candidats), données au 30 novembre 2026 ; compléments ponctuels attribués dans le fichier JSON.

## Documentation de maintenance

- [Feuille de route](TODO.md)
- [Prompt de référence et garde-fous éditoriaux](PROMPT.md)
