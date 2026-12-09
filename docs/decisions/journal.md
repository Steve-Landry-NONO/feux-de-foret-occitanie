# Journal des décisions

| Date | Objet | Décision | Justification | Statut |
|---|---|---|---|---|
| 2026-11-17 | Région et commanditaire | Occitanie, commande pédagogique SDIS 31 (Haute-Garonne) | Sujet attribué au groupe | **Validé** |
| 2026-11-17 | Répartition des responsabilités | Steve : coordination ; Maeva : sources ; Chantal : qualité et conformité ; Stéphane : pipelines ; Ludovic : modélisation | Répartition explicitement confirmée par le responsable de coordination | **Validé** |
| 2026-11-17 | Questions du cadrage | Q1 à Q6 retenues, incluant délais d'intervention, effectifs et moyens matériels | Couvrir les deux arbitrages de la commande et leur faisabilité opérationnelle | **Validé pour le cadrage** |
| 2026-11-17 | Revue de pertinence | Chaque question est reliée à une décision opérationnelle | Vérification méthodologique du caractère décisionnel | **Effectuée** |
| 2026-11-17 | Sources, définitions, indicateurs et coûts | Conserver le statut « à vérifier » tant qu'aucune donnée n'a été contrôlée | Éviter toute validation fictive | **En cours** |
| 2026-11-17 | Contributions personnelles | Chaque étudiant doit relire et commiter son analyse sous son compte | Exigence de l'exercice 1 ; fichiers initialement préparés par la coordination | **À réaliser / vérifier** |

**Portée :** la validation du cadrage et des rôles est consignée à la demande du responsable de coordination ; elle ne constitue ni une preuve de vote formel des cinq membres ni une validation de données non examinées.

## Contribution documentaire du 17 novembre 2026 — à relire

La contribution transmise par Chantal CAMARA et restructurée avec l'assistance de ChatGPT (Codex) ajoute la [spécification v1](../specification/specification-v1-2026-11-17.md), issue du document de rendu transmis. L'inventaire, la matrice Q1–Q6 et le README sont alignés sur cette proposition.

- **Constat documentaire :** les fiches BDIFF et archives météo ont été consultées ; les données brutes ne sont pas vérifiées.
- **Réserve :** le chevauchement temporel des sources reste à démontrer.
- **Propositions méthodologiques :** séparer les grains communal et départemental, documenter l'échéance météo, distinguer zéro et absence de données, distinguer multiplicité journalière et simultanéité.
- **Statut :** soumis à relecture via pull request ; aucune validation collective, personnelle des cinq analyses ou opérationnelle n'est ajoutée par cette contribution.

Les responsabilités existantes sont conservées. Les arbitrages sur les périodes, les ressources retenues et la faisabilité de Q5–Q6 restent à consigner après revue.

## Retour de revue du coordinateur — 17 novembre 2026

Revue transmise par Chantal : avis favorable sous réserve des corrections documentaires C1–C3 ; nouvelle revue du diff attendue avant fusion. Cet avis n'est pas enregistré comme une approbation GitHub ni comme une validation des données.

**Provenance et responsabilité :** Chantal CAMARA, référente qualité et conformité, a transmis le document de rendu et demandé son adaptation au dépôt. Le document transmis déclare une assistance de Claude à la rédaction ; la restructuration en spécification v1, la revue des pages publiques et les corrections documentaires ont été réalisées avec l'assistance de ChatGPT (Codex). Cette contribution est soumise à la relecture de Chantal et du groupe ; elle ne constitue ni une rédaction personnelle sans assistance ni une validation des données ou des analyses individuelles.

| Point | Modification documentaire | Statut |
|---|---|---|
| C1 | Provenance et nature de l'assistance explicitées dans la spécification et le journal | Correction proposée ; à relire |
| C2 | Répertoires specification et suivi ajoutés à l'arborescence du README | Correction proposée ; à relire |
| C3 | Licences affichées distinguées des licences des fichiers ; aucune donnée ou calcul déclaré validé | Revue documentaire effectuée ; vérifications métier à faire |
| A1–A4 | [Plan distinct de suivi](../suivi/actions-faisabilite.md), avec résultats attendus et rôles proposés | Planifiées dans le dépôt, non réalisées |

Les commits de correction décrivent l'assistance à la rédaction ; ils ne certifient pas l'appropriation personnelle du texte par un membre. La fusion et la revue finale restent distinctes de cette mise à jour.

## 19 novembre 2026 — Module MD5 KPI et atelier 1

- **Cours examiné :** Bilel Maïz, *Définition de KPIs : mesurer pour décider*, sections 1 à 9 ; atelier « De la décision au premier chiffre » du 19/11/2026, parties A à F.
- **Exigences :** question de décision complète, dix indicateurs candidats triés avec RACER, GQM et arbre à trois niveaux, trois fiches KPI, deux sources consolidées, cinq années de calcul réel, normalisation, sensibilité, effets pervers.
- **Proposition à valider collectivement :** arbitrer le seuil d'activation de surveillance renforcée en Haute-Garonne pour 2027 en comparant couverture des jours avec feu et charge d'activation. La question n'est **pas encore figée** ; elle servira aussi à l'oral de décembre.
- **Document créé :** [atelier 1 — dossier de travail](../kpi/atelier-01-2026-11-19.md).
- **Non réalisé / non prouvé :** aucun export BDIFF ou météo inspecté ni jointure exécutée dans cette contribution ; aucun résultat chiffré ou test de sensibilité validé ; aucun envoi au professeur effectué.
- **Échéance :** envoi le 19/11, même inachevé ; noms demandés `Atelier1_KPI_Equipe_Michel_Marine.pdf` et `Atelier1_calcul_Equipe_Michel_Marine.ipynb` ou .xlsx (adapter le numéro de groupe par les noms des cinq membres).
- **Répartition proposée :** Steve (coordination), Maeva (sources), Chantal (qualité), Stéphane (calcul), Ludovic (arbre et modèle) ; relecture collective.

## 19 novembre 2026 — Mise en œuvre et blocage du calcul réel

**Responsable de la tenue du journal : Steve Landry NONO (coordination).** Cette entrée décrit les actions documentées ; elle ne constitue pas une validation collective.

| Élément | Observation vérifiable | Décision / suite | Responsable proposé | Statut |
|---|---|---|---|---|
| Drive de l'atelier | Quatre fichiers déposés : polycopié, énoncé, PDF de travail et notebook ; [dossier](https://drive.google.com/drive/folders/1iMk2890zeldg9ekIcnssBmdgeEZ9YF-J) | Conserver les versions, ne pas confondre brouillon et remise | Steve | Fait |
| Traçabilité | [Document d'analyse A–F](../kpi/atelier-01-2026-11-19.md), [README](../../README.md) et carte [PIL-08](https://trello.com/c/feST7dYr/) reliés | Relecture par chaque référent | Tous | Fait pour les liens, revue à faire |
| Données incendies | La BDIFF diffuse les incendies à partir de 2006 ; export CSV/ZIP disponible via filtres de localisation et dates, mais **aucun export Haute-Garonne inspecté dans le projet** | Télécharger le CSV filtré sur département 31 et cinq années complètes ; relever schéma, doublons et exhaustivité | Maeva + Stéphane | Bloqué par l'export |
| Dénominateur | Jeu de données public « Surface », diffuseur Ecolab, attribution INSEE/IGN, ressource CSV « Surface - commune » (28/01/2026) ; **CSV non téléchargé ni vérifié** | Inspecter code commune, unité, millésime et correspondances ; superficie du territoire ≠ surface forestière | Maeva + Stéphane | À faire |
| Cinq ans / météo | L'option de comparaison BDIFF + météo n'a pas cinq années communes prouvées | Calcul territorial BDIFF + superficie proposé comme solution de repli pour la partie E ; ne pas le présenter comme preuve du seuil météo | Ludovic + Chantal | Arbitrage collectif requis |
| Livrables | PDF et notebook de **travail** présents sur Drive ; chiffres réels, contrôle des jointures et exécution non produits | Compléter avec résultats réels ou déclarer explicitement les limites dans la remise du jour | Stéphane + Steve | Incomplet |
| Envoi professeur | Aucune preuve d'envoi | Confirmer destinataire, numéro du groupe et heure limite ; envoyer même incomplet selon l'énoncé | Steve | Non confirmé |

**Méthode pour les entrées futures :** consigner date, auteur, fait ou preuve, décision, responsable, échéance, statut et lien vers livrable. Ne jamais inscrire « terminé » pour une tâche dont la preuve manque. Les propositions de la coordination restent « à valider » jusqu'à confirmation de l'équipe.

**Références vérifiées :** [aide à l'export BDIFF](https://bdiff.agriculture.gouv.fr/aide/recherche) ; [BDIFF, précautions sur l'exhaustivité](https://bdiff.agriculture.gouv.fr/aide/generalites) ; [jeu « Surface »](https://www.data.gouv.fr/datasets/surface).

## 27 novembre–4 décembre 2026 — consolidation des arbitrages de coordination

Responsable : Steve Landry NONO ; rédaction assistée par ChatGPT. Les entrées ci-dessous distinguent décisions de coordination, preuves Git et propositions ; elles ne certifient pas un vote collectif.

| Date | Objet | Décision et preuve | Statut / suite |
|---|---|---|---|
| 27/11 | Gouvernance IA | #26 fusionnée ; contexte partagé, branches par tâche, revue indépendante et contributions authentiques | En vigueur ; onboarding individuel à vérifier |
| 28/11 | Atelier KPI | #29 fusionnée vers branche historique ; #33 vers main, pièces atelier disponibles ; deux années sur cinq | Remise enseignant non confirmée ; #32 à réconcilier |
| 02/12 | Découpage #3 | #34 audit, #36 CI, #30 COG et #35 couche brute intégrées ; préserver #3 et exclure les collecteurs risqués | #37 ouvert ; lots atomiques |
| 02/12 | Convergence SQL | [Contrat #39](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/39#issuecomment-7356211417) : Stéphane chargeurs, Ludovic DDL, Chantal recette indépendante ; PostgreSQL 16 local ; identité extraction, couverture, transaction et réconciliation | Contrat de travail ; recette commune non clôturée |
| 02–04/12 | Sources BDIFF | ZIP hors main ; droits de redistribution et provenance TLS à confirmer ; pas de zéro hors couverture | #5 bloqué ; aucune promotion BDIFF |
| 03/12 | Consolidation pédagogique | #48 fusionnée ; matrice Q1–Q6 et limites | Référence documentaire, pas validation métier |
| 04/12 | Portes qualité | #41 fusionnée (1c59025) | Critères de recette intégrés |
| 04/12 | Référentiel départemental | #52 fusionnée (19dc982) après revue et preuve indépendante sur base neuve | Extension base existante non testée ; MDF-10 ouvert |
| 04/12 | Recette indépendante | #42 fusionnée (3bf1a7e) ; 9 646 faits MDF et 168 compteurs concordants rapportés ; COG échoue sur candidat | PASS partiel uniquement ; #40 ouvert |
| 04/12 | Séparation contrôles/preuves | #53 créée : sept blobs de Chantal identiques, sans rapports dérivés ni ZIP BDIFF ; revues #31/#47 publiées | CI 2/2 verte, revue indépendante attendue ; #31/#47 ouvertes |
| 04/12 | Lots L1/L5a | [Arbitrage #37](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/37#issuecomment-7405337749) : accord de principe #46 archives MDF sous attribution ; #51 V1 conceptuelle originale non approuvée | Brouillons, sortie et revue finale attendues |
| 04/12 | Dernier candidat DW | #44 d38dede : migration 018 et tests étendus, deux contrôles PostgreSQL en échec au relevé | NO GO sur ce SHA ; ne pas extrapoler les preuves 001–017 |
| 04/12 | Périmètre final | Priorité MDF/COG, Q3 conditionnel, Q1 pilote IGN, Q2/Q5/Q6 bloqués si prérequis absents | Proposition de pilotage ; aucune donnée fictive |

Le statut de cette consolidation reste soumis à revue indépendante. Les échéances internes sont des objectifs, pas des engagements de résultat. Aucun ticket métier n'est clôturé par ce document.

## 6 décembre 2026 — PIL-REV-02 / sprint final

| Objet | Constat et décision de coordination |
|---|---|
| Main | `828f68c7660e9f1799eb014f1f031ebf865c8ef6` : #53 intégré, sept blobs conservés, revues Maeva et Chantal favorables ; CI verte. |
| DW | Échec `d38dede` conservé comme historique ; #44 `9fb44c80ca8005c9e478a88e428ed10980d101fa` CI 4/4 verte, upgrade/concurrence sur fixtures et base dédiée ; recette réelle #50 non qualifiée. |
| MDF #52 | Revue Chantal #54 : rattrapage sur base jetable préchargée 2025–2026 ; pas de preuve sur base partagée. |
| Historique | #32 fermée sans fusion, trois blobs via #33 ; #55 réserve oracle #44 dérivé BDIFF, droits ou projection météo à qualifier. #3 reste ouverte. |
| Produit | #58 `15d5b1d` CI verte, recette V0.1.5 et contrat B1 réel non démontrés ; #56 candidate. GO développement isolé, NO GO fusion et KPI incendie. Extensions non bloquantes. |
| Sprint | Priorité pédagogique 9/11 décembre ; responsabilités individuelles conservées, renfort séparé si nécessaire, revue indépendante. Planning interne proposé, pas de validation collective présumée. |

Rédaction assistée par ChatGPT ; aucune clôture métier ni GO de livraison.

## 8 décembre 2026 — PIL-INTEG-02

| Objet | Décision et preuve |
|---|---|
| Historique #55 | Fusion `d374c8435cebf300798ced82046dcd64f874036b`, approbation Maeva et avis favorable Chantal, CI verte. Matrice seule, #3 ouverte. |
| Sources #59 | Fusion `a384f678f38d1487f19fa9b10ce5e8ceca82865b`, revue coordination et avis qualité #61 ; oracle météo seul 168 clés, attribution, manifeste et MDF-10. BDIFF et agrégats réservés. |
| Recette #61 | PASS G2/G3 sur 001–018 aux SHA figés ; preuves 292 tests, cinq artefacts, 9 646 faits, rejeu et rollback. Réserve de diffusion ciblée publiée avant fusion. |
| DW-ACCEL-02 | #62 additive 019 : intégrité des métadonnées, tests et remplacement oracle mixte ; requalification indépendante. Démonstration isolée, compte superutilisateur non sécurisé pour exposition. |
| Intégration DW | Ne pas rendre les anciens blobs réservés atteignables depuis main ; arbre final nettoyé avec parent main seul, contrôle du diff et des objets ; préserver attribution des auteurs et historique sur branches d'origine. |
| Livraison #60 | Procédure corrigée par Steve après revue Chantal : registre via migrate.sh sur base de démo, nouvelle répétition attendue. |

Rédaction assistée par ChatGPT ; aucun GO final. L'avis Chantal #53 était un commentaire favorable, non une approbation GitHub.

## 2 décembre 2026 — convergence PostgreSQL / Staging (#39)

- **Synchronisation :** la branche feat/39-entrepot-postgresql a intégré main après fusion des PR #30 (COG) et #35 (couche brute), par un commit de convergence à deux parents. Aucun force push et aucun merge de PR.
- **Répartition :** Stéphane conserve les CSV, manifestes, chargeur Python et transactions ; Ludovic conserve les migrations, DDL, dimensions, faits, contraintes et vues ; Chantal valide les portes de qualité et la recette.
- **Identité d'extraction :** source + année + scope_hash canonique + SHA-256 du fichier brut. extracted_at vient du manifeste de collecte ; output_sha256 du CSV consolidé est journalisé séparément.
- **Staging MDF :** la clé source_row_number doit rester stable à travers les deux lignes J+1/J+2 issues d'une même ligne source. L'unicité physique inclut echeance. Le CSV actuel doit encore exposer source_year et source_row_number ou fournir un sidecar déterministe ; ce point est demandé à Stéphane sur #39.
- **Chargement :** infra.load_journal et fonctions begin_load/finish_load/record_load_failure ; même clé + même hash = rejeu identique ; hash divergent = conflit et rollback ; promotion en référence après réconciliation seulement.
- **Couverture :** dw.f_source_coverage distingue complete/partial/unknown par département et période. Les scopes sélectionnés qui se chevauchent sont refusés.
- **KPI :** Q2 est non calculable (NULL) si BDIFF n'est pas couvert pour toute la cohorte ; Q3 reste calculable sur les prévisions disponibles. Aucune valeur MAX(niveau_danger) n'est utilisée pour masquer une ambiguïté.
- **COG SCD2 :** les snapshots 2024/2025 et mouvements sont pris en charge par les tables staging et DW. observed_from/observed_to sont des périodes d'observation des snapshots, pas des dates de validité juridique. business_valid_from/to restent NULL tant qu'une date d'effet officielle n'établit pas l'intervalle.
- **Tests :** sur le commit `7c266d6472e70d7e486239cdc827f06e42b292e2`, les quatre contrôles CI ont réussi : tests unitaires Ubuntu, tests unitaires Windows, PostgreSQL 16 sur push et PostgreSQL 16 sur pull_request. Les migrations 001–014 et les fixtures SQL ont été exécutées réellement sur PostgreSQL 16.16. Les quatre contrôles CI ont réussi sur le commit 76e9a039d49dde42d4b06ff52cd4db836c8559c7. La migration 013 impose les cinq sorties COG conformes avant publication atomique ; la migration 014 filtre le premier lot sur les 13 départements et exige une preuve de validité départementale avant chargement des faits. La migration 012 rend l'horodatage UTC MDF obligatoire ; les quatre contrôles CI ont réussi sur le commit ef0dfc0dc14359f52debb957113dd0a1f0e75e68. Les tests couvrent deux échéances d'une même ligne, rejeu, conflit, rollback, absence de couverture, scopes chevauchants, extraction partielle, ambiguïté de prévision, COG SCD2, mouvements et remplacement atomique de photographie.
- **Limites :** aucune donnée réelle MDF/BDIFF/COG n'est réputée chargée par cette contribution ; la réconciliation des effectifs et intersections historiques (valeurs réservées selon #59) attend le chargement autorisé et reproductible.
- **Livrable :** PR #44 en brouillon, liée à #39/#16/#6. Revue demandée à Stéphane (Killroy27), Steve et Chantal. La PR #43 reste en brouillon sur sa branche et n'est pas modifiée.


## 8 décembre 2026 — DW-ACCEL-02, dernière convergence physique

- **Recette indépendante QUA-ACCEL-01 (#61) :** PASS rapporté par Chantal sur #44 `a8ad241`, #50 `68afdd0`, #46 `a762e027` ; deux bases PostgreSQL 16.16 jetables, 292 tests, 9 646 faits MDF, cinq artefacts COG, deux attestations, rejeu sans écriture, rollback/reprise réussis. 168 clés Q3 historiques concordantes et 84 clés 2026 présentes.
- **Oracle Q3 :** remplacer le CSV/manifeste mixtes par la projection météo MDF seule issue de #59 `678cb97`. Les six colonnes strictement autorisées sont `annee, territoire, horizon, seuil, jours_eligibles, jours_surveillance`. Aucune colonne BDIFF ni agrégation dérivée n'est reprise. Q2 et indicateurs feu restent NULL hors couverture BDIFF qualifiée.
- **Intégrité :** migration additive 019, sans modification de 001–018 ; protection des journaux réconciliés, des identités/manifeste de lot et des métadonnées d'extraction. Tests négatifs ajoutés ; validation CI et recette ciblée à obtenir sur le nouveau SHA.
- **Permissions :** le compte Docker local `feux_app` est le compte POSTGRES_USER d'initialisation, donc superutilisateur par défaut. Les triggers ne protègent pas contre le propriétaire/superutilisateur. Définir un rôle runtime non-superutilisateur distinct avant exposition ; aucun rôle de ce type n'est encore fourni.
- **Historique diffusé :** l'ancien blob oracle mixte reste dans l'ascendance historique de la branche #44. La suppression/remplacement au HEAD ne le retire pas de l'historique. Préparer l'intégration par squash depuis un arbre final nettoyé ; contrôler les fichiers et les objets atteignables avant toute fusion.
- **Décision :** aucune fusion prématurée. Demander à Chantal une recette ciblée après CI sur le candidat DW-ACCEL-02 ; Maeva vérifie attribution/périmètre MDF, Stéphane valide la compatibilité des transitions avec le chargeur, Steve coordonne l'intégration.


## 8 décembre 2026 — preuves CI DW-ACCEL-02

- HEAD candidat : `8d6e4fd1e0a0dc61c7ef85837a33258fb8e1763d`.
- Tests unitaires Ubuntu + Windows : PASS, run [48049376519](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/48049376519).
- PostgreSQL 16.16 : PASS, run [48049376572](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/48049376572) ; migrations 001–019, tests SQL, upgrade 014→019 sur base déjà alimentée et concurrence à deux connexions tous verts.
- Un premier essai avait correctement révélé un conflit entre l'append-only des journaux et le nettoyage du test de concurrence. Le test a été corrigé pour conserver les journaux et identités immuables ; le rerun complet est vert.
- Ces preuves automatisées ne remplacent pas la recette indépendante ciblée de Chantal sur la migration 019 et l'oracle MDF seul.


### Checkpoint de convergence du candidat #63 — 8 décembre

Le candidat `043a61cd3955f5bc93684b56ea640cc312411452` a passé les tests unitaires et SQL PostgreSQL ; CI Chargeurs en échec sur un test de concurrence ignoré faute de DATABASE_URL. Chantal rapporte 296 tests sans omission avec base de concurrence dédiée migrée, chargement réel MDF/COG, rejeu aux 14 empreintes stables, 168 concordances Q3 et démonstration via migrate.sh. G3 reste FAIL (019-05 : premier FAILED avec code vide accepté). [Recette indépendante](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/63#issuecomment-7516656263). #61 `4a4e48a` contient QUA-ACCEL-02, réserve documentaire de diffusion encore ouverte ; #46 `14b8bab5` corrige le libellé, archives et manifeste inchangés. #60 `4543d479` précise les trois bases. Les correctifs SQL/CI des auteurs sont attendus. Aucun GO final ni exposition de base privilégiée.


## Checkpoint PIL-INTEG-05 — 8 décembre

#61 intégrée par squash dans main `9ecdc1496ca4f8c5cf6f2ad10d9b8529e2eb07ca` ; correction 020 #62 `f1d8d1d54ff4d585162e2d4395fabee4efa855b8` et CI concurrence #50 `0910a84c2a1b2e5556c424cf6a03ac7f52a6f83f` reprises. Ancien #63 non promouvable : référence BDIFF codée en dur signalée par Maeva. Nouveau parent unique main, recette BDIFF privée obligatoire (non exécutée), Q2 bloqué. Les preuves 019 restent historiques ; recette indépendante 020, CI commune, revue diffusion et rôle runtime restent ouverts. KPI #65–67 en parallèle, hors ce candidat.
