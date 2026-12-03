# Feuille de route — Observatoire Présidentielles 2027

Mise à jour : 3 décembre 2026

## Priorité 1 — Fiabilité des données électorales
- [x] Afficher la date et l'heure de génération du site (fuseau Europe/Paris).
- [x] Distinguer les archives de sondages des séries IFOP récentes et du filtre de Kalman.
- [x] Compléter l'enquête Verian / L'Hémicycle du 12 décembre 2025 avec les neuf personnalités testées dans l'hypothèse de référence.
- [ ] Auditer les notices de 2025 et 2026 pour recenser exhaustivement les enquêtes de premier tour réellement comparables.
- [ ] Ajouter chaque vague dans une entrée distincte, avec institut, commanditaire, dates de terrain/publication, base, scénario et notice officielle.
- [ ] Contrôler automatiquement les doublons, les candidats non testés et les valeurs nulles ; ne jamais convertir une absence de test en zéro.

## Priorité 2 — Comparabilité et visualisation
- [ ] Ajouter un filtre par institut et par période à l'historique.
- [ ] Afficher les hypothèses de candidatures séparément ; ne pas agréger des scénarios différents.
- [ ] Montrer les marges d'incertitude lorsque la notice les fournit.
- [ ] Conserver le filtre de Kalman IFOP limité aux vagues IFOP comparables ; exclure les archives multi-instituts de son calcul.
- [ ] Distinguer clairement mesures observées, archives ponctuelles et projections expérimentales.

## Priorité 3 — Corpus documentaire et transparence
- [ ] Ajouter une vue dédiée aux enquêtes d'opinion contextuelles (potentiel électoral, popularité, duels), distincte des intentions de vote.
- [ ] Enrichir le registre de provenance : URL de notice, date de consultation, licence/attribution, méthode et limites.
- [ ] Ajouter un indicateur de fraîcheur sans qualifier une archive historique de donnée récente.

## Priorité 4 — Qualité et publication
- [ ] Renforcer les tests de cohérence des données historiques et des contrats de visualisation.
- [ ] Vérifier le rendu mobile et l'accessibilité des graphiques après chaque évolution.
- [ ] Maintenir la directive noindex tant que la publication n'est pas explicitement destinée à l'indexation publique.
- [ ] Exiger les validations CI et Trivy avant fusion ; vérifier le déploiement Pages après fusion.
