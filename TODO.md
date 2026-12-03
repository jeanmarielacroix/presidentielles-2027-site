# Feuille de route — Observatoire Présidentielles 2027

Mise à jour : 4 décembre 2026

## Priorité 1 — Fiabilité des données électorales
- [x] Afficher la date et l'heure de génération du site (fuseau Europe/Paris).
- [x] Distinguer les archives de sondages des séries IFOP récentes et du filtre de Kalman.
- [x] Compléter l'enquête Verian / L'Hémicycle du 12 décembre 2025 avec les neuf personnalités testées dans l'hypothèse de référence.
- [x] Auditer l'ensemble des notices présidentielles 2027 recensées par la Commission pour septembre à décembre 2025 ; distinguer intentions de vote, enquêtes contextuelles et republications.
- [x] Ajouter cinq vagues distinctes de septembre à novembre 2025 (IFOP, Cluster17, Toluna Harris Interactive, Elabe et Odoxa), avec une hypothèse précisément identifiée par vague.
- [ ] Poursuivre l'audit exhaustif des notices 2026 (septembre à décembre) et intégrer les vagues de premier tour comparables manquantes ; l'archive vérifiée compte 49 sources et 2 017 observations (recalcul depuis `data/sondages-archives.json` au 4 décembre 2026) ; restent notamment les notices 10392 (IFOP) et 10393 (Toluna) dont la reproduction des chiffres exige une autorisation écrite ; poursuivre aussi le repérage des nouvelles notices comparables. La notice 10406 est intégrée (14 candidatures, base exprimée 578) ; 10407 est classée hors intentions de vote après lecture du PDF primaire. La notice 10400 est intégrée (15 candidatures, base exprimée 596, « <1 % » conservé en texte).
- [x] Récupérer et lire les PDF primaires 10270 (YouGov / Le HuffPost) et 10273 (Cluster17 / Politico) ; intégrer les six et trois hypothèses de premier tour avec leurs bases utiles, marges et liens par page.
- [x] Intégrer la notice OpinionWay / CNews 10260 du 11 septembre 2026 : trois hypothèses distinctes, 37 résultats publiés, base utile 690 ; tests de cohérence et registre de provenance mis à jour.
- [x] Intégrer la notice Cluster17 du 5 septembre 2026 : trois hypothèses, bases utiles distinctes et résultats redressés sourcés.
- [x] Intégrer les six hypothèses de premier tour de la notice Ipsos BVA 10250 du 5 septembre 2026 : 62 résultats, bases exprimées 1 020, 1 005, 999, 1 004, 992 et 979, marges individuelles conservées.
- [x] Intégrer les trois hypothèses de premier tour de la notice OpinionWay / JDD du 7 septembre 2026, en excluant les scénarios de second tour.
- [x] Déclarer la source Cluster17 de septembre dans le registre généré par le workflow Pages, pour assurer la traçabilité à la publication.
- [x] Première extension 2026 : ajouter trois vagues vérifiées (Cluster17 30/11, Elabe 14/11, IFOP 18/11) avec bases et hypothèses documentées.
- [x] Archiver séparément les six hypothèses alternatives de premier tour de la notice IFOP du 1er décembre 2026, sans les agréger.
- [x] Ajouter une vue d’archives filtrable par institut, hypothèse et période de publication ; conserver les liens officiels et les bases statistiques.
- [ ] Compléter les autres hypothèses multi-scénarios des notices 2025–2026 sans les agréger.
- [x] Ajouter des contrôles automatiques sur les doublons d'observations, les chronologies, les scénarios et les scores ; préserver les valeurs nulles pour les candidats non testés.
- [x] Contrôler les identifiants de source des archives, les bases statistiques et les liens vers les notices officielles.
- [ ] Étendre les contrôles de cohérence aux autres hypothèses multi-scénarios des notices 2025–2026.

## Priorité 2 — Comparabilité et visualisation
- [x] Ajouter un filtre par institut aux archives de l'historique.
- [x] Ajouter un filtre par période à la vue des archives historiques.
- [x] Ajouter un filtre par hypothèse/scénario aux archives.
- [ ] Afficher la composition complète de chaque liste de candidats et intégrer séparément les autres hypothèses des notices.
- [x] Intégrer OpinionWay PrésiTrack V3 (10318) : trois hypothèses de premier tour, 30 scores numériques publiés ; conserver « <1 % » comme valeur textuelle documentée, sans la convertir.
- [x] Distinguer visuellement les marqueurs d'archives des observations IFOP récentes.
- [x] Conserver le filtre de Kalman limité aux vagues IFOP récentes ; exclure les archives multi-instituts de son calcul.
- [ ] Afficher les marges d'incertitude dans la légende et les détails de chaque point, sans appliquer une marge générique à tous les candidats.
- [x] Distinguer mesures observées, archives ponctuelles et projections expérimentales.

## Priorité 3 — Corpus documentaire et transparence
- [ ] Ajouter une vue dédiée aux enquêtes d'opinion contextuelles (potentiel électoral, popularité, duels), distincte des intentions de vote.
- [ ] Enrichir le registre de provenance : date de consultation, licence/attribution, méthode et limites pour chaque source.
- [ ] Ajouter un indicateur de fraîcheur sans qualifier une archive historique de donnée récente.
- [x] Relier les archives aux notices officielles ; ajouter le rapport de l'institut lorsqu'il est disponible.

## Priorité 4 — Finances publiques et exécution budgétaire
- [x] Créer une carte dédiée à l’exécution du budget de l’État à partir des rapports SMB de la Direction du Budget.
- [x] Comparer les cumuls à fin octobre 2024, 2025 et 2026 pour les recettes, dépenses et solde général.
- [x] Ajouter la trajectoire mensuelle du solde général 2025–2026 à partir des valeurs exactes des rapports SMB de janvier à octobre ; relier chaque point au PDF source.
- [x] Ajouter la composition des recettes et dépenses par grands postes, avec filtres d’exercice.
- [ ] Étendre l’historique mensuel aux recettes et dépenses détaillées, puis aux exercices antérieurs, en reprenant les valeurs exactes des rapports SMB, sans interpolation des données manquantes.
- [ ] Automatiser la détection et l’import des nouveaux rapports SMB ; conserver PDF, date de publication, périmètre et contrôles de cohérence.
- [ ] Ajouter des contrôles automatiques entre le solde général, le solde du budget général et les soldes des comptes spéciaux/budgets annexes, en respectant les périmètres comptables de chaque rapport.
- [ ] Ajouter une comparaison à périmètre constant et distinguer explicitement exécution, LFI et prévision.


## Ajustements d’interface — 3 décembre 2026
- [x] Retirer les termes techniques « diagramme de Kiviat » et « treemaps » des titres, légendes et libellés visibles ; conserver les visualisations et leurs fonctions.

## Priorité 5 — Qualité et publication
- [x] Ajouter des tests automatiques de cohérence des données de sondages et du budget SMB : identités comptables, agrégats, chronologie mensuelle et liens vers les rapports officiels.
- [ ] Étendre les contrôles de cohérence aux autres hypothèses multi-scénarios et à leurs bases statistiques.
- [ ] Vérifier le rendu mobile et l'accessibilité des graphiques après chaque évolution.
- [x] Maintenir la directive noindex tant que la publication n'est pas explicitement destinée à l'indexation publique.
- [x] Exiger les validations CI (sans scan Trivy) avant fusion ; vérifier le déploiement Pages après fusion.


## Ajustement graphique — 3 décembre 2026
- [x] Graphe historique de Kalman : afficher la trajectoire projetée en trait continu et des marqueurs pleins ; conserver les enveloppes d’incertitude à 95 %.

- [x] Supprimer les sélecteurs de date du graphique historique de Kalman ; afficher toutes les observations de la période définie et conserver les filtres de candidats/événements.
- [x] Retirer les scans Trivy du workflow automatisé ; conserver les validations JavaScript, Python, structure et données.


## Audit des sondages 2026 — 3 décembre 2026
- [ ] Poursuivre l'extraction séparée des hypothèses des notices de premier tour 2025–2026 encore absentes de `data/sondages-archives.json`, en commençant par les notices connexes qualifiées.
- [x] Intégrer Ifop-Fiducial 10284 : dix hypothèses de premier tour, 105 résultats numériques ; bases exprimées et bases de certains d'aller voter conservées séparément.
- [x] Classer l'Ifop 10309 comme enquête contextuelle (étude sur Alain Soral), sans intentions de vote présidentielle ; exclure des séries de scores.
- [x] Établir l'inventaire initial des notices 2026 et comparer sa couverture à `data/sondages-archives.json` ; documenter les lacunes sans inventer de valeurs.
- [x] [instantané historique, obsolète au 03/12] Ancien état : 16 enquêtes, 365 observations ; état intermédiaire : 23 sources, 639 observations. L'état courant vérifié est de 25 sources et 710 observations.
- [x] Ajouter un contrôle automatique de couverture entre le registre des sources et les observations : aucune source orpheline ; tolérer les écarts d'arrondi explicitement publiés (jusqu'à 2,5 points pour les tableaux YouGov en pourcentages entiers), sans renormaliser les scores.
- [x] Intégrer la notice OpinionWay / CNews 10260 du 11 septembre : trois hypothèses, base utile 690, résultats publiés des pages 12 à 14.

- [x] Intégrer YouGov / Le HuffPost 10270 : six hypothèses de premier tour, 68 résultats et bases pondérées distinctes (646, 653, 641, 636, 658, 669).
- [x] Intégrer Cluster17 / Politico 10273 : trois hypothèses de premier tour, 30 résultats redressés et bases utiles 1 337, 1 342 et 1 341.
- [x] Déclarer YouGov 10270 et Cluster17 10273 dans le registre de provenance généré par `pages.yml`, afin que la validation du site reconnaisse les 98 nouvelles observations.
- [x] Intégrer les notices d'octobre 10305 (Toluna, 51 résultats) et 10310 (Odoxa, 20 résultats) ; contrôler les autres notices et hypothèses non intégrées.

- [x] Intégrer YouGov / Le HuffPost 10323 du 18 octobre 2026 : cinq hypothèses de premier tour, 55 résultats et bases pondérées distinctes (689, 680, 683, 666, 696).
- [x] Intégrer Cluster17 / Politico 10339 du 26 octobre 2026 : trois hypothèses de premier tour, 31 résultats publiés et bases utiles 1 920, 1 889 et 1 917.
- [x] Déclarer les sources 10323 et 10339 dans le registre de provenance généré par `.github/workflows/pages.yml`.

- [x] Intégrer Ipsos BVA / Le Parisien 10338 du 24 octobre 2026 : quatre configurations, 42 résultats publiés, bases exprimées 1 057, 1 060, 1 048 et 1 069, marges individuelles.

- [x] Intégrer OpinionWay / CNews 10319 du 15 octobre : une configuration publiée, 12 résultats, base de référence 731.
- [x] Intégrer Elabe 10324 du 17 octobre : six configurations Q3 à Q8, 66 résultats ; aucune base exprimée n'est inventée.
- [x] Intégrer Toluna Harris Interactive 10332 du 23 octobre : cinq configurations, 55 résultats et bases 1 372, 1 357, 1 360, 1 343 et 1 323.
- [x] Intégrer OpinionWay / CNews 10333 du 22 octobre : une configuration publiée, 13 résultats, base exprimée 680.


## Réconciliation de l'archive — 3 décembre 2026
- [x] Recalculer les volumes depuis `data/sondages-archives.json` après le déploiement #191 : 23 sources distinctes et 639 observations.
- [x] Corriger l'instantané d'octobre : sept sources, 274 observations ; les quatre hypothèses Ipsos BVA 10338 sont bien intégrées (42 observations).
- [x] Extraire les cinq hypothèses de premier tour de Toluna 10305 depuis le rapport officiel : 51 résultats intégrés ; bases utiles propres aux hypothèses laissées non renseignées faute de valeur vérifiée.
- [x] Intégrer Odoxa 10310 depuis le rapport officiel : deux hypothèses (Philippe / Attal), 20 résultats, bases utiles 7 599 et 7 374.
- [ ] Réconcilier la liste exhaustive des notices de la Commission avec les `source_id` réellement présents ; distinguer explicitement « notice repérée », « PDF vérifié », « hypothèses extraites » et « intégration validée ».
- [x] Générer automatiquement la synthèse courante du rapport d'audit depuis le JSON et vérifier sa fraîcheur en CI via `scripts/update_poll_archive_summary.py --check`.

- [x] Déclarer Toluna 10305 dans le registre de provenance généré par `.github/workflows/pages.yml`.
- [x] Déclarer Odoxa 10310 dans le registre de provenance généré par `.github/workflows/pages.yml`.

- [x] Réconcilier l'archive après intégration de Toluna 10305 et Odoxa 10310 : 25 sources et 710 observations au total ; octobre 2026 compte 9 sources et 345 observations.
- [x] Déclarer OpinionWay PrésiTrack V3 (10318) dans le registre de provenance généré par `.github/workflows/pages.yml`.
- [x] Intégrer OpinionWay PrésiTrack V3 (notice 10318) : 3 hypothèses, 30 scores numériques publiés ; 26 sources et 740 observations au total après ajout.
- [x] Intégrer Ipsos BVA 10262 : six hypothèses de premier tour, 62 résultats numériques, bases utiles et marges individuelles vérifiées dans la notice officielle.
- [x] Intégrer Ifop-Fiducial 10327 : huit hypothèses de premier tour, 85 résultats numériques et bases exprimées propres à chaque hypothèse ; le tiret publié pour Nathalie Arthaud reste absent, sans score nul.
- [x] Intégrer OpinionWay PrésiTrack V2 (10259) : trois hypothèses de premier tour, 30 scores numériques publiés, base utile 699 ; signaler sans les corriger les valeurs atypiques de l'hypothèse 1.
- [x] Déclarer Ifop-Fiducial 10284 dans le registre de provenance généré par `.github/workflows/pages.yml`.
- [x] Recalculer l'archive après l'intégration de 10284 : 30 sources distinctes et 1 022 observations ; septembre 2026 compte 9 sources et 405 observations.
- [x] Intégrer Toluna Harris Interactive 10263 (14 septembre 2026) : cinq hypothèses de premier tour, 51 résultats numériques et bases utiles distinctes ; exclure les duels de second tour.
- [x] Recalculer l'archive après l'intégration de Toluna 10263 : 31 sources distinctes et 1 073 observations ; septembre 2026 compte 10 sources et 456 observations.
- [x] Intégrer Elabe 10245 (29 août 2026) : six configurations de premier tour, 65 résultats numériques publiés ; base exprimée par scénario non renseignée dans les tableaux.
- [x] Recalculer l'archive après l'intégration d'Elabe 10245 : 32 sources distinctes et 1 138 observations ; août 2026 compte une source et 65 observations.
- [x] Intégrer Ifop-Fiducial 10242 (26 août 2026) : sept hypothèses de premier tour, 65 résultats numériques ; conserver les bases exprimées et les bases de certains d'aller voter séparément.
- [x] Recalculer l'archive après l'intégration d'Ifop 10242 : 33 sources distinctes et 1 203 observations ; août 2026 compte deux sources et 130 observations.
- [x] Intégrer Toluna Harris Interactive 10239 (24 août 2026) : cinq hypothèses de premier tour, 51 résultats numériques ; ne pas déduire les bases exprimées par scénario, absentes des tableaux.
- [x] Recalculer l'archive après l'intégration de Toluna 10239 : 34 sources distinctes et 1 254 observations ; août 2026 compte trois sources et 181 observations.


## Intégration complémentaire — 3 décembre 2026
- [x] Compléter la notice Ipsos BVA 10250 du 5 septembre : intégrer les cinq hypothèses de premier tour restantes (51 résultats), conserver les six bases exprimées (1 020, 1 005, 999, 1 004, 992 et 979) et les marges individuelles publiées ; les six scénarios totalisent chacun 100 %.
- [x] Recalculer l'archive après intégration de la notice 10250 : 34 sources distinctes et 1 305 observations ; septembre 2026 compte 10 sources et 507 observations.
- [x] Intégrer Cluster17 10246 (31 août 2026) : deux hypothèses de premier tour, 22 résultats numériques ; distinguer bases brutes exprimées (1 207 / 1 209) et effectifs utiles pondérés (1 032 / 1 052).
- [x] Recalculer l'archive après l'intégration de Cluster17 10246 : 35 sources distinctes et 1 327 observations ; août 2026 compte quatre sources et 203 observations.
- [x] Classer les notices de contexte sans intentions de vote (10246a, 10238, 10237, 10236, 10235, 10234 et 10233) hors de la série historique des scores.


## Intégration Toluna 10362 — 3 décembre 2026
- [x] Intégrer cinq hypothèses de premier tour de la notice Toluna Harris Interactive du 9 novembre : 55 résultats numériques, bases exprimées 1 370 / 1 367 / 1 351 / 1 339 / 1 336 ; marge globale publiée conservée sans inventer de marges individuelles.
- [x] Recalculer l'archive après Cluster17 10246 et Toluna 10362 : 36 sources distinctes et 1 382 observations ; août 2026 compte quatre sources et 203 observations ; novembre 2026 compte quatre sources et 97 observations.
- [x] Intégrer Verian 10225 (10 juillet 2026) : scénario de premier tour, huit scores publiés, base utile de 818 exprimés et marges officielles.
- [x] Intégrer Toluna Harris Interactive 10223 (8 juillet 2026) : cinq hypothèses de premier tour, 51 résultats numériques ; ne pas déduire les bases exprimées par scénario, absentes des tableaux.
- [x] Intégrer OpinionWay PrésiTrack 10224 (9 juillet 2026) : trois hypothèses de premier tour, 27 résultats numériques, base utile de 696 certains d'aller voter ; conserver « <1 % » sans conversion en zéro.
- [x] Intégrer OpinionWay 10205 (13 juin 2026) : trois hypothèses de premier tour, 28 résultats, base utile de 683 certains d'aller voter ; conserver le candidat RN comme catégorie alternative « Marine Le Pen ou Jordan Bardella ».
- [x] Intégrer Ifop-Fiducial 10211 (25 juin 2026) : sept hypothèses de premier tour, 67 résultats ; conserver les bases exprimées parmi les inscrits et parmi les certains d'aller voter séparément.
- [x] Intégrer Ipsos BVA 10195 (1er juin 2026) : huit hypothèses de premier tour, 84 scores et marges d'erreur individuelles publiées, bases exprimées distinctes.
- [x] Intégrer Toluna Harris Interactive 10192 (29 mai 2026) : cinq hypothèses de premier tour, 51 résultats numériques ; ne pas déduire les bases exprimées propres aux scénarios.


## Réconciliation documentaire — 4 décembre 2026
- [x] Réconcilier l'audit des notices avec l'archive réellement publiée : IFOP / LCI 10351 (3 novembre) est intégrée avec quatre hypothèses de premier tour et 43 résultats ; IFOP-Fiducial 10405 (1er décembre) est intégrée avec sept hypothèses et 71 résultats.
- [x] Mettre à jour le tableau d'audit pour distinguer les notices intégrées des notices encore à traiter ; conserver les bases propres à chaque hypothèse et ne pas assimiler une intégration partielle à une couverture exhaustive.
- [x] Qualifier les restrictions des notices 10392 (IFOP) et 10393 (Toluna) : pas de reproduction des chiffres sans autorisation écrite ; les conserver comme références documentaires uniquement.
- [x] Qualifier la notice OpinionWay 10400 : une hypothèse de premier tour seulement ; quatre scénarios de second tour exclus ; identifier la valeur textuelle « <1 % » et la distinction entre 632 certains d'aller voter et 596 exprimant un vote.
- [x] Adapter le schéma d'archive et l'affichage pour conserver les résultats textuels (par exemple « <1 % ») sans les transformer en zéro ; intégrer la première hypothèse OpinionWay 10400 avec la base exprimée 596.
- [x] Compléter les six configurations de premier tour de la notice Elabe 10375 (14 novembre) : 68 résultats, bases utiles Q3 à Q8 conservées séparément ; marges générales de la notice documentées sans extrapolation individuelle.
- [x] Compléter les cinq configurations de premier tour de la notice Cluster17 10404 (30 novembre) : 57 résultats publiés, bases utiles pondérées 1 092, 1 065, 1 031, 995 et 1 014, marges de la notice préservées par effectif et score.

- [x] Réconcilier l'audit documentaire avec l'archive : le statut IFOP 10351 était resté « à intégrer » alors que les 43 observations figuraient déjà dans les données ; statut corrigé et contrôle automatique dédié ajouté.

- [x] Ajouter les contrôles automatisés de couverture des six scénarios Elabe 10375 : effectifs, bases, sommes publiées et pages de la notice primaire.

- [x] Ajouter les contrôles automatisés de couverture des cinq scénarios Cluster17 10404 : effectifs, bases pondérées, sommes publiées, marges et liens par page.

- [x] Ajouter un test de non-régression pour les valeurs textuelles, la base 596 et l'exclusion des quatre scénarios de second tour de la notice 10400.

- [x] Qualifier les notices de décembre 10406 et 10407 sur PDF primaire : intégrer l'hypothèse de premier tour 10406 (14 résultats, base 578) et exclure 10407 (baromètre d'opinion sans intention de vote).

- [x] Dédupliquer la notice IFOP-Fiducial 10405 : supprimer 56 observations identiques des hypothèses 2 à 7 qui existaient sous un ancien identifiant ; conserver les 71 observations canoniques des sept hypothèses.

- [x] Intégrer les notices primaires 10368 Cluster17 (4 scénarios, 51 résultats), 10371 OpinionWay (2 scénarios, 27 résultats, valeur « <1 % » textuelle) et 10382 YouGov (5 scénarios, 56 résultats, marges obligatoirement mentionnées).
