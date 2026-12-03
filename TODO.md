# Feuille de route — Observatoire Présidentielles 2027

Mise à jour : 3 décembre 2026

## Priorité 1 — Fiabilité des données électorales
- [x] Afficher la date et l'heure de génération du site (fuseau Europe/Paris).
- [x] Distinguer les archives de sondages des séries IFOP récentes et du filtre de Kalman.
- [x] Compléter l'enquête Verian / L'Hémicycle du 12 décembre 2025 avec les neuf personnalités testées dans l'hypothèse de référence.
- [x] Auditer l'ensemble des notices présidentielles 2027 recensées par la Commission pour septembre à décembre 2025 ; distinguer intentions de vote, enquêtes contextuelles et republications.
- [x] Ajouter cinq vagues distinctes de septembre à novembre 2025 (IFOP, Cluster17, Toluna Harris Interactive, Elabe et Odoxa), avec une hypothèse précisément identifiée par vague.
- [ ] Étendre l'audit aux notices de 2026 et intégrer les vagues de premier tour comparables manquantes.
- [ ] Compléter les autres hypothèses des enquêtes multi-scénarios sans les agréger ; permettre leur sélection indépendante dans l'interface.
- [ ] Contrôler automatiquement les doublons, les candidats non testés, les valeurs nulles et la cohérence des métadonnées ; ne jamais convertir une absence de test en zéro.

## Priorité 2 — Comparabilité et visualisation
- [ ] Ajouter un filtre par institut et par période à l'historique.
- [ ] Ajouter un filtre par hypothèse/scénario et afficher clairement la composition de chaque liste de candidats.
- [x] Distinguer visuellement les marqueurs d'archives des observations IFOP récentes.
- [x] Conserver le filtre de Kalman limité aux vagues IFOP récentes ; exclure les archives multi-instituts de son calcul.
- [ ] Afficher les marges d'incertitude dans la légende et les détails de chaque point, sans appliquer une marge générique à tous les candidats.
- [x] Distinguer mesures observées, archives ponctuelles et projections expérimentales.

## Priorité 3 — Corpus documentaire et transparence
- [ ] Ajouter une vue dédiée aux enquêtes d'opinion contextuelles (potentiel électoral, popularité, duels), distincte des intentions de vote.
- [ ] Enrichir le registre de provenance : date de consultation, licence/attribution, méthode et limites pour chaque source.
- [ ] Ajouter un indicateur de fraîcheur sans qualifier une archive historique de donnée récente.
- [x] Relier les archives aux notices officielles ; ajouter le rapport de l'institut lorsqu'il est disponible.

## Priorité 4 — Qualité et publication
- [ ] Renforcer les tests automatiques de cohérence des données historiques : identifiants de sources, doublons, dates, bases, valeurs et scénarios.
- [ ] Vérifier le rendu mobile et l'accessibilité des graphiques après chaque évolution.
- [x] Maintenir la directive noindex tant que la publication n'est pas explicitement destinée à l'indexation publique.
- [x] Exiger les validations CI et Trivy avant fusion ; vérifier le déploiement Pages après fusion.
