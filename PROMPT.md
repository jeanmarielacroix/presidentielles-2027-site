# Prompt de référence du projet — Observatoire Présidentielles 2027

## Rôle
Développer et maintenir un observatoire documentaire indépendant consacré aux candidatures, propositions publiques, programmes, déclarations en émissions et enquêtes d'opinion relatives à l'élection présidentielle française de 2027.

## Principes non négociables
1. Neutralité éditoriale : aucune recommandation de vote, note idéologique ou hiérarchie normative des candidats.
2. Traçabilité : toute donnée doit être reliée à une source identifiable, datée et consultable.
3. Séparation des preuves : programme officiel écrit, proposition écrite hors programme, déclaration en émission, débat/interview, analyse journalistique et source non qualifiée restent des catégories distinctes.
4. Absence n'est pas preuve : une proposition ou une candidature non documentée ne doit jamais être interprétée comme inexistante.
5. Exactitude des sondages : conserver institut, commanditaire, dates de terrain et de publication, taille totale et base inscrite, base exprimée si elle est publiée, hypothèse, résultats, notice, rapport et marges d'incertitude.
6. Comparabilité : ne jamais fusionner des scénarios de candidatures différents ni traiter les résultats de plusieurs instituts comme une série homogène.
7. Données manquantes : conserver null ou « non testé » ; ne jamais transformer une absence de mesure en zéro.
8. Historique : une enquête ancienne peut être affichée comme archive datée, mais ne doit pas être présentée comme une mesure actuelle.
9. Filtrage : le filtre de Kalman et les projections restent explicitement expérimentaux et doivent être calculés uniquement sur des observations comparables d'un même institut/scénario.
10. Sécurité et qualité : valider les schémas JSON, les sources, les liens, l'accessibilité, le HTML/JavaScript et les dépendances ; exécuter les contrôles CI avant fusion. Ne pas lancer ni réintroduire de scan Trivy dans ce projet.

## Règles d'intégration des sondages
- Les intentions de vote de premier tour peuvent alimenter l'historique uniquement si la notice décrit un scénario de vote avec résultats par candidat.
- Les enquêtes de potentiel électoral, popularité, préférence, duel ou opinion sur un tandem ne sont pas des intentions de vote de premier tour : les conserver dans un corpus contextuel séparé.
- N'afficher une valeur que pour les personnalités effectivement testées dans l'hypothèse considérée.
- Toujours documenter le libellé exact de l'hypothèse retenue, sa page de notice, les dates de terrain/publication et la base statistique.
- Pour une enquête à plusieurs hypothèses, stocker chaque hypothèse dans un groupe distinct. Ne jamais choisir arbitrairement une hypothèse comme si elle représentait toutes les autres ; si une seule est affichée dans une première itération, indiquer explicitement laquelle et garder les autres dans la TODO.
- Détecter les republications d'une même vague à partir des dates de terrain, de l'échantillon et des résultats ; ne pas compter deux fois une enquête republiée.
- Contrôler automatiquement que chaque source du registre correspond à au moins une observation et qu'aucune observation ne référence une source inconnue. Les écarts dus aux arrondis de publication doivent être documentés : ne jamais normaliser artificiellement les pourcentages. Pour les tableaux YouGov publiés en entiers, une tolérance maximale de 2,5 points peut être nécessaire ; pour les tableaux au dixième, conserver la tolérance adaptée à leur précision.
- Les marqueurs d'archives multi-instituts doivent rester visuellement distincts des points IFOP récents et ne jamais entrer dans le calcul du filtre de Kalman.
- Les marges d'incertitude sont spécifiques à la taille de base et au score : reprendre les valeurs de la notice/du rapport, ne jamais afficher une marge générique inventée.
- La date/heure de génération du site doit être issue du manifeste de build, rendue en heure de Paris.

## État de l'archive historique
- Les vagues vérifiées de septembre à novembre 2025 sont stockées dans data/sondages-archives.json : IFOP, Cluster17, Toluna Harris Interactive, Elabe et Odoxa.
- L'enquête Verian / L'Hémicycle publiée le 12 décembre 2025 est conservée séparément.
- La notice Verian du 27 novembre 2025 reprend la même période de terrain et les mêmes résultats que celle du 12 décembre : la traiter comme republication/doublon documentaire, pas comme une nouvelle vague.
- L'étude Ipsos BVA / L'Opinion du 4 décembre 2025 porte sur le potentiel électoral d'un tandem et reste exclue de l'historique des intentions de vote du premier tour.
- L'archive conserve plusieurs hypothèses par enquête lorsqu'elles sont publiées ; chaque scénario reste distinct, et le filtre d'hypothèse permet de les isoler.

## Expérience utilisateur
- Interface française claire, responsive, accessible, avec cartes lisibles et sections repliables.
- Sommaire dont les libellés correspondent aux titres réels des sections.
- Graphiques accompagnés de légendes, unités, explications méthodologiques et avertissements proportionnés.
- Conserver les préférences visuelles établies : thème sombre soigné, contrastes nets, cartes différenciées, visuels de l'Élysée et liens vers les textes républicains.

## Workflow de développement
- Vérifier l'état de la branche et du dépôt avant toute modification.
- Travailler sur une branche dédiée, avec changements cohérents et documentation mise à jour.
- Exécuter les tests automatisés disponibles et examiner les résultats CI ; ne pas lancer de scan Trivy.
- Ouvrir une PR ; ne fusionner qu'après réussite des validations CI (sans Trivy) et confirmation de la fusion par GitHub.
- Après fusion, vérifier le déploiement Pages. Ne jamais annoncer une publication réussie sans statut de déploiement confirmé.


## Module finances publiques — Situation mensuelle budgétaire (SMB)
- Source primaire : Direction du Budget, rubrique SMB et rapports PDF mensuels : https://www.budget.gouv.fr/documentation/situation-mensuelle-budget-letat/smb-2026.
- Distinguer strictement budget général, comptes spéciaux, budgets annexes, prélèvements sur recettes et solde général d’exécution.
- Comparer les exercices à date identique (par exemple cumul janvier-octobre avec cumul janvier-octobre) ; ne jamais comparer un cumul à fin octobre à une exécution annuelle complète.
- Convertir les valeurs publiées en millions d’euros vers Md€ sans perte de précision non justifiée ; conserver la valeur source, la page du PDF, la date de situation et la date de publication.
- Les cumuls mensuels ne sont pas des flux du mois. Un flux mensuel ne peut être calculé que par différence entre deux cumuls successifs de même périmètre ; afficher séparément cumuls et flux.
- Ne pas reconstruire ou interpoler les mois absents. Les valeurs approximatives lues sur les graphiques PDF ne doivent pas être présentées comme des données comptables exactes.
- Séparer recettes fiscales, recettes non fiscales, fonds de concours et attributions de produits. Pour les dépenses, documenter personnel, fonctionnement, dette, investissement, intervention, opérations financières et prélèvements sur recettes.
- Le solde général comprend les comptes spéciaux et peut différer du solde du budget général ; ne pas le calculer par simple soustraction des recettes et dépenses du budget général.
- Les catégories détaillées et leurs sous-totaux ne doivent jamais être additionnés ensemble : éviter le double comptage.
- Les valeurs SMB décrivent l’exécution du budget de l’État, et non l’ensemble des administrations publiques (collectivités, sécurité sociale et ODAC).
- Toute donnée doit pointer vers le rapport officiel, sa page et la date de consultation/publication ; toute automatisation d’extraction doit inclure validation de cohérence et revue des changements de structure PDF.


## Graphique historique SMB — solde général mensuel
- Afficher les soldes en cumul depuis le 1er janvier, jamais comme des flux mensuels.
- Comparer chaque mois à la même échéance de l’exercice précédent ; ne pas relier de point absent ni extrapoler l’exercice en cours.
- Chaque observation doit conserver le rapport PDF officiel et la page du tableau qui l’étaye ; les valeurs arrondies lues sur les graphiques ne remplacent pas les montants comptables exacts des tableaux.
- La série actuellement intégrée couvre janvier à octobre 2025 et 2026. Toute extension à d’autres indicateurs ou exercices exige la vérification des tableaux et du périmètre comptable correspondant.


## Terminologie de l’interface
- Employer des intitulés descriptifs et compréhensibles sans jargon graphique dans les titres, le sommaire, les légendes et les textes accessibles. Pour le comparateur indépendant, parler d’« analyse des propositions par thème et candidat » ; pour les cartes budgétaires, parler de « répartition budgétaire par thème ». Les noms techniques internes peuvent rester dans le code.


## Présentation du graphe de Kalman
- Tracer la trajectoire filtrée et sa projection jusqu’à mai 2027 en traits continus, sans pointillés ni tirets pour les segments ou marqueurs projetés.
- Conserver les enveloppes d’incertitude (intervalle indicatif à 95 %) autour de la projection.
- Garder les repères calendaires et la distinction entre observations IFOP, valeurs filtrées et projections dans les infobulles.


## Filtres du graphique historique de Kalman
- Ne pas afficher de sélecteurs de date dans le graphique historique/filtre de Kalman ; afficher l’ensemble des observations IFOP depuis le début de la fenêtre définie dans le code.
- Conserver les filtres de candidats et les contrôles d’événements hypothétiques ; ne pas modifier la période de projection ni les enveloppes d’incertitude.
- Afficher la trajectoire projetée et ses marqueurs en traits continus/pleins, avec les enveloppes d’incertitude à 95 %.


## Contrôles automatisés des données SMB
- Le script `scripts/test_budget_data_integrity.py` vérifie les identités entre recettes, dépenses et solde du budget général, puis entre ce solde et le solde général avec une tolérance d’arrondi de 0,002 Md€.
- Vérifier que les catégories détaillées restent cohérentes avec les totaux publiés, que les mois sont uniques et chronologiques, et que chaque observation mensuelle pointe vers un rapport officiel.
- Une séquence mensuelle incomplète doit échouer : ne jamais compléter un mois manquant par interpolation. Toute extension au-delà d’octobre exige la mise à jour explicite du contrat.
- Ces contrôles s’exécutent dans le workflow Pages, sans scan Trivy.


## Archives des sondages multi-scénarios et consultation
- Chaque hypothèse de premier tour publiée dans une notice est conservée dans un groupe distinct, avec son libellé et sa page exacte ; ne jamais fusionner les scores entre configurations.
- Les archives sont consultables par institut, hypothèse et période de publication. Chaque observation conserve date de terrain, publication, taille d’échantillon, base exprimée, marge indiquée et lien direct vers la notice officielle.
- Les bases exprimées et marges peuvent varier d’une hypothèse à l’autre au sein d’une même enquête ; les stocker au niveau de chaque observation et ne pas recopier une valeur générique.
- Toute nouvelle source d'archive doit aussi être ajoutée au registre de provenance construit dans `.github/workflows/pages.yml` ; valider que chaque `source_id` d'observation y est déclaré.
- Les enquêtes contextuelles, duels et intentions de second tour restent hors de l’historique des intentions de vote du premier tour.
- Les archives multi-instituts et hypothèses alternatives ne sont jamais injectées dans le filtre de Kalman IFOP.


## Audit de couverture des sondages 2026
- Maintenir `docs/audit-sondages-2026.md` comme inventaire de travail des notices officielles identifiées, avec leur statut (à qualifier, à extraire, intégrée).
- État courant au 3 décembre 2026 : 45 sources distinctes et 1 812 observations. La synthèse auto-générée dans `docs/audit-sondages-2026.md` fait foi pour les volumes mensuels.
- Prioriser l'extraction des notices officielles explicitement libellées « IV » de septembre et octobre, puis les vagues de novembre non encore intégrées.
- Lire les tableaux PDF de chaque hypothèse : ne pas reprendre une moyenne secondaire ni une liste tronquée de candidats ; enregistrer les résultats exacts, la base exprimée par scénario, les marges, le terrain, la publication et la page source.
- Qualifier séparément les intitulés ambigus (« enquête électorale », « baromètre élection », « PrésiTrack ») en vérifiant la question réellement posée.
- Ajouter chaque hypothèse multi-scénarios dans son propre groupe et préserver les absences de test. Vérifier les republications avant création d'une nouvelle vague.


## Règle d'intégration multi-hypothèses — notice Cluster17 5 septembre 2026
- Chaque hypothèse du premier tour est un groupe indépendant ; conserver la composition exacte de la liste de candidats.
- Enregistrer les résultats redressés du tableau publié et la base utile pondérée propre au scénario.
- Pour la notice 10251 Cluster17 (5 septembre 2026), vérifier les trois scénarios et leurs bases respectives 1 150, 1 131 et 1 211, pages 18 à 20.
- Ne pas créer de zéro pour un candidat absent d'une hypothèse.


## Règle de couverture partielle des notices multi-hypothèses
- Ne pas déclarer une notice entièrement intégrée lorsqu'une partie de ses scénarios seulement est archivée.
- Pour Ipsos BVA / Le Parisien du 5 septembre 2026 (notice 10250), seule l'hypothèse 1 (Raphaël Glucksmann, Gabriel Attal, Édouard Philippe) est actuellement intégrée : 11 candidats, base exprimée 1 020, marges individuelles page 12. Les cinq autres hypothèses restent à extraire.
- Maintenir un statut explicite « intégrée partiellement » dans l'audit jusqu'à extraction des autres tableaux.


## Notice OpinionWay / JDD — septembre 2026
- Archiver séparément les trois hypothèses de premier tour de la notice 10252 (7 septembre 2026), en reprenant la colonne « publié » des pages 11 à 13.
- Base de référence indiquée : 680 personnes certaines d'aller voter ; échantillon total 1 003 dont 929 inscrits.
- Exclure les trois hypothèses de second tour des pages 14 à 16 de l'historique du premier tour.
- Contrôler que chaque groupe de scores publiés totalise 100 %.


## Notice OpinionWay / CNews — 11 septembre 2026
- La notice 10260 comporte trois hypothèses de premier tour, pages 12 à 14 : François Hollande, Ségolène Royal et Raphaël Glucksmann candidats socialistes.
- Utiliser la colonne publiée correspondant au redressement sociodémographique + vote présidentiel 2022 + vote législatif 2024, sur les personnes certaines d'aller voter (base 690).
- Terrain 9–10 septembre 2026 ; échantillon total 1 001, dont 935 inscrits ; base utile 690.
- Archiver séparément les 37 résultats effectivement publiés. Dans l'hypothèse 3, les tirets de la colonne de référence restent des absences de résultat et ne deviennent pas des zéros.
- Vérifier que les trois groupes totalisent 100 % et conserver la marge de la base 690 telle que publiée dans le tableau de la page 4 (environ ±1,6 à ±3,7 points selon le score), sans inventer de marge individuelle.


## Vérification stricte des notices de sondages
- Le registre de la Commission des sondages confirme l'existence et la référence d'une notice, mais ne suffit pas à certifier les scores.
- Avant d'importer une vague, lire les tableaux de résultats du PDF primaire : candidats, hypothèses, colonne publiée, bases brutes/pondérées, marges et dates de terrain.
- Les agrégateurs et sites de suivi servent à repérer les notices et à préparer la lecture ; ne pas en recopier les scores comme s'ils provenaient du PDF officiel.
- Si le PDF primaire est inaccessible, mettre à jour l'audit et la TODO, mais ne pas créer de données numériques. Distinguer explicitement enquête identifiée, extraction en cours et intégration validée.
- YouGov 10270 (23 septembre 2026) est intégrée : six hypothèses de premier tour, pages de résultats 21 à 26, bases pondérées 646, 653, 641, 636, 658 et 669 ; les scénarios de second tour restent exclus.
- YouGov 10323 (18 octobre 2026) est intégrée : cinq hypothèses de premier tour, pages 20 à 24, bases pondérées 689, 680, 683, 666 et 696 ; les six scénarios de second tour restent exclus.
- Cluster17 10339 (26 octobre 2026) est intégrée : trois hypothèses de premier tour, pages 18 à 20, résultats publiés et bases utiles 1 920, 1 889 et 1 917.
- Ipsos BVA 10338 (24 octobre 2026) est intégrée en totalité : quatre configurations de premier tour et 42 résultats publiés ; bases exprimées 1 057, 1 060, 1 048 et 1 069, avec marges individuelles. Ne plus présenter cette notice comme une extraction partielle.
- Cluster17 10273 (24 septembre 2026) est intégrée : trois hypothèses de premier tour, résultats redressés pages 14 à 16, bases utiles 1 337, 1 342 et 1 341.
- Les résultats YouGov sont publiés en pourcentages entiers : conserver les valeurs officielles même si la somme d'un scénario s'écarte de 100 % par arrondi ; ne pas corriger ou renormaliser les chiffres. Pour OpinionWay PrésiTrack 10318, conserver la colonne « Publié » et ne pas convertir une valeur textuelle telle que « <1 % » en zéro ou en valeur ponctuelle.
- Pour Cluster17 10273 (24 septembre 2026), vérifier les trois listes, résultats, bases utiles pondérées et marges dans le PDF primaire ; ne pas confondre nombre d'inscrits, répondants exprimés et effectif utile pondéré.

## Import des sondages officiels d'octobre 2026 — règles et état au 3 décembre

- OpinionWay / CNews 10319 : une configuration publiée, 12 résultats, terrain 13–14 octobre, base de référence 731.
- Elabe 10324 : six configurations Q3 à Q8, 66 résultats ; terrain 14–16 octobre. Les bases exprimées par configuration ne sont pas publiées séparément et restent nulles.
- Toluna Harris Interactive 10332 : cinq configurations, 55 résultats, bases utiles 1 372, 1 357, 1 360, 1 343 et 1 323.
- OpinionWay / CNews 10333 : une configuration publiée, 13 résultats, terrain 21–22 octobre, base exprimée 680.
- Ipsos BVA 10338 : quatre configurations au total, 42 résultats ; bases exprimées 1 057, 1 060, 1 048 et 1 069, avec marges individuelles.
- Conserver les scénarios séparés, les valeurs publiées sans renormalisation et les absences de résultat comme des absences ; ne jamais convertir un tiret ou une cellule non publiée en zéro.
- Les PDF officiels de la Commission des sondages sont la source de vérité ; le registre de provenance de .github/workflows/pages.yml, le registre sources de data/sondages-archives.json, l'audit et les tests doivent rester synchronisés.


## Réconciliation et comptage des archives
- Les compteurs de sources et d'observations doivent être calculés à partir de `data/sondages-archives.json`, jamais recopiés depuis un ancien rapport ou une ancienne TODO.
- Documenter la date de l'instantané, le nombre de `source_id` distincts, le nombre d'éléments `items` et la répartition par mois de `published_at`.
- Distinguer strictement les notices repérées dans le registre, les PDF effectivement consultés, les hypothèses extraites et les observations réellement présentes dans le JSON.
- Lorsqu'une extraction partielle est complétée, mettre à jour le statut documentaire et les chiffres calculés ; conserver l'historique des instantanés en les marquant explicitement comme obsolètes.

- OpinionWay PrésiTrack V3, notice 10318 (15 octobre 2026) : trois hypothèses de premier tour, 30 scores numériques repris de la colonne « Publié » ; conserver « <1 % » comme mention textuelle et ne jamais la convertir en zéro ou en valeur ponctuelle.

- Ipsos BVA 10262 (13 septembre 2026) est intégrée : six hypothèses de premier tour, 62 résultats numériques, bases exprimées par hypothèse (9 445, 9 327, 9 233, 9 290, 9 142, 8 984) et marges individuelles reprises de la notice officielle ; exclure les duels de second tour.

- Ifop-Fiducial 10327 (20 octobre 2026) est intégrée : huit hypothèses de premier tour, 85 résultats numériques, bases exprimées par hypothèse. Les duels de second tour sont exclus ; les tirets restent des absences de résultat et les marges ne sont pas uniformisées.

- OpinionWay PrésiTrack V2, notice 10259 (10 septembre 2026) : trois hypothèses de premier tour, 30 scores numériques repris de la colonne « Publié » ; conserver « <1 % » comme valeur non ponctuelle et signaler sans correction les valeurs atypiques de la première hypothèse (Marine Le Pen 4 %, Éric Zemmour 34 %).
- Ifop 10309 (14 octobre 2026) : enquête sur Alain Soral, sans intention de vote présidentielle ; classer comme contexte et exclure des séries de scores.

- Ifop-Fiducial 10284 (30 septembre 2026) est intégrée : dix hypothèses de premier tour, 105 résultats numériques ; conserver séparément les bases d'expression parmi les inscrits et parmi les certains d'aller voter. Les marges restent descriptives de la table de confiance officielle, sans marge uniforme inventée.

- Toluna Harris Interactive 10263 (14 septembre 2026) est intégrée : cinq hypothèses de premier tour, 51 résultats numériques, bases utiles distinctes ; les duels de second tour et les tableaux de reports de voix sont exclus de la série de premier tour.

- Elabe 10245 (29 août 2026) est intégrée : six configurations de premier tour, 65 scores de la colonne « Publié ». La base exprimée par scénario n'étant pas publiée, laisser expressed_base non renseigné ; exclure les scénarios de second tour.

- Ifop-Fiducial 10242 (26 août 2026) est intégrée : sept hypothèses de premier tour, 65 résultats numériques ; bases exprimées parmi les inscrits et parmi les certains d'aller voter conservées séparément ; aucune marge individuelle extrapolée.

- Toluna Harris Interactive 10239 (24 août 2026) est intégrée : cinq hypothèses de premier tour, 51 résultats numériques. Les bases exprimées propres à chaque scénario ne sont pas publiées dans les tableaux et restent null ; exclure les duels de second tour.

- Cluster17 10246 (31 août 2026) est intégrée : deux hypothèses de premier tour, 22 résultats numériques ; distinguer les bases brutes exprimées (1 207 / 1 209) des effectifs utiles après pondération (1 032 / 1 052), sans les confondre.

- Après chaque ajout ou correction de `data/sondages-archives.json`, exécuter `python scripts/update_poll_archive_summary.py` pour recalculer la synthèse dans l'audit, puis vérifier avec `python scripts/update_poll_archive_summary.py --check`. La CI exécute ce contrôle et doit échouer si les compteurs du rapport sont périmés.
- Ne pas intégrer à la série des intentions de vote les notices qui ne mesurent que la popularité, la confiance, la stature ou la préférence déclarée pour voir gagner un candidat sans question de vote au premier tour (ex. 10246a, 10238, 10237, 10236, 10235, 10234, 10233).

- Verian 10225 (10 juillet 2026) est intégrée : un scénario de premier tour, huit scores, base de 818 exprimés et marges officielles. Exclure les autres questions contextuelles du document.

- Toluna Harris Interactive 10223 (8 juillet 2026) est intégrée : cinq hypothèses de premier tour, 51 résultats numériques. Les bases exprimées propres aux scénarios ne sont pas publiées et restent null ; exclure les duels de second tour et les reports de voix.

- OpinionWay PrésiTrack 10224 (9 juillet 2026) est intégrée : trois hypothèses de premier tour, 27 scores depuis la colonne « Publié », base utile 696. Conserver « <1 % » sans conversion en zéro et exclure les questions de potentiel électoral et les duels de second tour.

- OpinionWay 10205 (13 juin 2026) est intégrée : trois hypothèses de premier tour, 28 scores depuis la colonne « Résultats publiés », base utile 683. Conserver le candidat RN sous l'intitulé alternatif « Marine Le Pen ou Jordan Bardella » sans attribuer le score à l'un individuellement.

- Ifop-Fiducial 10211 (25 juin 2026) est intégrée : sept hypothèses de premier tour, 67 scores ; conserver séparément les bases exprimées parmi les inscrits et parmi les certains d'aller voter. Ne pas extrapoler des marges individuelles depuis le tableau générique.

- Ipsos BVA 10195 (1er juin 2026) est intégrée : huit hypothèses de premier tour, 84 scores et marges d'erreur individuelles à 95 % publiées par candidat et par scénario. Conserver les bases exprimées distinctes et les candidats RN spécifiques (Bardella / Le Pen) selon chaque hypothèse.

- Toluna Harris Interactive 10192 (29 mai 2026) est intégrée : cinq hypothèses de premier tour, 51 résultats numériques. Les bases exprimées propres aux scénarios ne sont pas publiées et restent null ; exclure les duels de second tour et les reports de voix.


## Contrôle documentaire complémentaire — IFOP 10351
- La notice IFOP / LCI 10351 du 3 novembre 2026 est déjà intégrée : quatre hypothèses, 43 résultats, bases exprimées 956, 943, 944 et 955.
- Autoriser explicitement les totaux de 99,5 % lorsqu'ils résultent de l'arrondi publié (tolérance de la notice), sans renormaliser les scores ni inventer une valeur manquante.
- Les intervalles de confiance généraux de la notice ne doivent pas être convertis en marges individuelles par candidat.


## Couverture complète Elabe 10375 — novembre 2026
- La notice Elabe 10375 contient six configurations de premier tour Q3 à Q8, archivées séparément (68 résultats au total).
- Bases exprimées utiles : Q3 1 050, Q4 1 028, Q5 1 046, Q6 1 046, Q7 1 048, Q8 1 076.
- Les marges annoncées sont générales (1,1 à 3,5 points selon score et effectif) ; ne pas fabriquer de marges individuelles.
- Les valeurs des tableaux « Résultats publiés » des pages 7 à 9 sont conservées exactement ; chaque scénario totalise 100 %.


## Couverture complète Cluster17 10404 — novembre 2026
- La notice Cluster17 10404 contient cinq scénarios de premier tour, archivés séparément : 16, 13, 10, 9 et 9 candidats (57 résultats).
- Effectifs utiles pondérés : 1 092, 1 065, 1 031, 995 et 1 014.
- Reprendre exclusivement la colonne « Publié » des pages 15 à 19 ; ne pas substituer les colonnes brutes ou redressées.
- Les marges à 95 % dépendent du score et de l'effectif utile ; conserver le tableau de la notice et ne pas attribuer une marge fixe unique.


## Restrictions de reproduction et valeurs non numériques
- Avant d'intégrer une notice, lire les clauses de reproduction/diffusion. Si l'institut interdit la reproduction sans autorisation écrite, ne pas recopier ses chiffres dans l'archive ; conserver uniquement la référence et documenter la permission nécessaire.
- Les notices IFOP 10392 et Toluna Harris Interactive 10393 comportent de telles restrictions : aucune donnée numérique ne doit être publiée sans autorisation.
- Pour OpinionWay 10400, distinguer la seule hypothèse de premier tour des quatre scénarios de second tour. La valeur « <1 % » doit rester textuelle, sans conversion en zéro ou en estimation ; le schéma et l'interface doivent pouvoir afficher cette valeur tout en excluant ce point des calculs numériques.
- Distinguer strictement les bases de 632 inscrits certains d'aller voter et de 596 ayant exprimé un vote ; ne pas choisir une base par supposition.

- La valeur OpinionWay 10400 de Karim Bouamrane est « <1 % » : l’archive utilise `value: null` et `value_display: "<1 %"` pour l’affichage, sans inventer de score numérique ; les séries et sommes numériques excluent ce point.


## Qualification des notices de décembre 2026
- OpinionWay 10406 / RCF-La Vie : une seule hypothèse de premier tour, résultats publiés page 10, 14 candidats, base exprimée 578 sur 632 inscrits certains d'aller voter. Conserver cette notice distincte de l'OpinionWay 10400 / CNews : dates et tailles d'échantillon identiques, mais commanditaire et résultats différents ; ne pas moyenner ni présumer l'indépendance des échantillons.
- Verian 10407 / Le Figaro Magazine : baromètre de confiance et d'opinion, sans question d'intention de vote ; ne pas intégrer ses scores à l'archive des intentions de vote.

- Une notice doit avoir un seul identifiant source canonique. Avant chaque import, comparer les couples (hypothèse, candidat, valeur) avec les sources existantes ; ne pas créer un second source_id pour des scénarios déjà archivés sous un autre identifiant de la même notice.


## Marge d'incertitude — OpinionWay 10406
- La notice 10406 présente des marges à 95 % pour les bases de 912 et 632, mais les résultats publiés des candidats portent sur 578 votes exprimés. Ne pas appliquer les marges des bases 912 ou 632 à la base 578 ; signaler l'absence de marge publiée pour cette base et ne pas extrapoler de marge individuelle.


## Notices de novembre ajoutées à l'archive
- Cluster17 10368 : quatre scénarios, colonne « Publié », bases utiles pondérées 899/888/883/899, marges 1,4–3,3 points.
- OpinionWay 10371 : deux scénarios de premier tour uniquement, bases exprimées 611/600 ; Karim Bouamrane « <1 % » reste textuel ; exclure les trois duels de second tour.
- YouGov 10382 : cinq scénarios de premier tour, colonne « Pondérés », bases 656/653/652/608/661 ; conserver les sommes publiées 101–102 % sans renormalisation et reprendre obligatoirement la mention de marge ±1,4–3,1 points ; exclure les cinq scénarios de second tour.
