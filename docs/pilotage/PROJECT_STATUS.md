# État du projet — actualisation du 08/12/2026

Main de référence : `a384f678f38d1487f19fa9b10ce5e8ceca82865b` (#55 et #59 intégrées). Relevé du 06/12 et addendum DW-FINAL-02 conservés ci-dessous à titre historique.

## État courant — 08/12

- #55 fusionnée `d374c843` ; matrice seule. #59 fusionnée `a384f678` ; oracle météo seul et manifeste autorisés sous conditions, 168 clés, réserve MDF-10 maintenue. Aucun lot BDIFF réservé intégré. #3 reste ouverte.
- #50 `68afdd052d2e56a95f0dd063fce5088acd627adb` : CI PostgreSQL 48040462928 verte. #61 `c6513681` rapporte une recette indépendante de #44 `a8ad241e`, #50 `68afdd0`, #46 `a762e027`, main historique `828f68c`, #52 `ff34e91` : 292 tests sans omission, cinq artefacts COG, 4 453/4 446 communes, 26 mouvements, deux attestations, huit journaux, 9 646 faits MDF, rejeu sans écriture, rollback et reprise. PASS G2/G3 sur 001–018 et scénarios testés. #61 reste candidate : réserve de diffusion ciblée sur les effectifs historiques BDIFF, revue de coordination publiée. Q3 météo 168 clés concordantes, 84 clés 2026 sans oracle ; Q2 et ventilation feu NULL hors couverture.
- #62 `5fe135e6e77460f7df02c80802a86b642b25abfe` : migration additive 019, remplacement du CSV et manifeste mixtes, schéma strict du comparateur ; CI PostgreSQL verte sur SHA fonctionnel `8d6e4fd` (48049376572), unitaires du dernier SHA 48049565840. Recette ciblée Chantal et compatibilité Stéphane attendues. Réserve : superutilisateur Docker ; pas de frontière de sécurité contre administrateur. Ne pas fusionner l'ascendance #44/#62 : arbre nettoyé, commit parent main seulement, contrôle des objets atteignables et des fichiers dérivés réservés, puis recette finale.
- #46 `a762e027` : avis Maeva favorable sous conditions, libellé de statut à corriger. #56 `6442c43` : exposition pilote autorisée sous conditions (attribution, millésimes 2022/2025, limites géométriques), pas de risque incendie. BDIFF réservé, MDF-10 non qualifié, Q5/Q6 hors calcul réel.
- #60 `dfb53b431063d5422fd5127addc423911504e62b` : dossier de livraison corrigé après contrôle Chantal, migrate.sh obligatoire sur base de démo ; nouvelle répétition et revue attendues.
- #54 : avis favorable de Chantal sur le relevé du 06/12 ; réconciliation finale README, PROJECT_STATUS, journal avec Ludovic lors de l'intégration technique. Aucun GO final ni remise confirmée. #58 facultative, développement suspendu au profit du socle pédagogique.



### Checkpoint de convergence du candidat #63 — 8 décembre

Le candidat `043a61cd3955f5bc93684b56ea640cc312411452` a passé les tests unitaires et SQL PostgreSQL ; CI Chargeurs en échec sur un test de concurrence ignoré faute de DATABASE_URL. Chantal rapporte 296 tests sans omission avec base de concurrence dédiée migrée, chargement réel MDF/COG, rejeu aux 14 empreintes stables, 168 concordances Q3 et démonstration via migrate.sh. G3 reste FAIL (019-05 : premier FAILED avec code vide accepté). [Recette indépendante](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/63#issuecomment-7516656263). #61 `4a4e48a` contient QUA-ACCEL-02, réserve documentaire de diffusion encore ouverte ; #46 `14b8bab5` corrige le libellé, archives et manifeste inchangés. #60 `4543d479` précise les trois bases. Les correctifs SQL/CI des auteurs sont attendus. Aucun GO final ni exposition de base privilégiée.

## Apport DW-ACCEL-02 — relevé historique avant recette ciblée

## Actualisation — 08/12/2026 (DW-ACCEL-02)

- **Recette indépendante QUA-ACCEL-01 (#61) : PASS sur SHA figés** #44 `a8ad241`, #50 `68afdd0`, #46 `a762e027`. Chantal rapporte 292 tests réussis sur deux bases PostgreSQL 16.16, 5 artefacts et journaux COG réconciliés, 2 attestations, 9 646 faits MDF, rejeu sans écriture, rollback après premier snapshot et reprise réussie. Concordance indépendante des 168 compteurs Q3 historiques et présence de 84 clés 2026.
- **Oracle Q3 :** PR #59 `678cb97cb930a46623d5398fc394fc5dfd950b5d` fournit un oracle météo MDF seul (168 lignes, six colonnes) et un manifeste limité aux archives MDF 2024–2025, attribution Météo-France / Licence Ouverte 2.0. Les deux fichiers mixtes sont remplacés dans le candidat DW-ACCEL-02. Le comparateur exige désormais le schéma exact et un test négatif refuse toute colonne BDIFF. SHA-256 annoncé : `a25727228b12532c2dbcf7b76b57ebbd8a148b6e94e205a477e2ecb2dfd2eed7`. Les 84 clés 2026 n'ont pas d'oracle historique.
- **Intégrité PostgreSQL :** migration additive 019 ajoutée après 018 ; 001–018 non modifiées. Elle interdit les changements après RECONCILED, contrôle les transitions de lots et rend `dw.dim_extraction` append-only. Tests négatifs ajoutés pour RECONCILED→FAILED, mutation du manifeste du lot et mutation de `file_sha256`. CI du SHA `8d6e4fd1e0a0dc61c7ef85837a33258fb8e1763d` : unitaires Ubuntu + Windows PASS (`48049376519`) ; migrations/tests SQL PostgreSQL 16 PASS (`48049376572`), upgrade 014→019 PASS et concurrence deux connexions PASS. Le premier essai avait révélé que le nettoyage du test de concurrence supprimait un journal réconcilié ; le test conserve désormais les identités/journaux append-only et le rerun est vert. Recette humaine ciblée Chantal encore attendue.
- **Permissions :** le `.env.example` et le `docker-compose.yml` utilisent `feux_app` comme `POSTGRES_USER`, compte initialisateur superutilisateur par défaut de l'image officielle. Les triggers bloquent les mutations accidentelles et SQL direct ordinaires, mais pas un propriétaire/superutilisateur qui désactive les triggers. Un rôle runtime non-superutilisateur séparé et des droits minimaux restent un prérequis de durcissement avant exposition.
- **Historique des données :** l'ascendance de #44 comprend le blob historique mixte réservé. Remplacer le fichier au HEAD ne nettoie pas l'ascendance Git. La stratégie d'intégration devra être un squash depuis un arbre final nettoyé, avec contrôle du contenu de l'arbre, afin de ne pas rendre le blob réservé atteignable depuis main.
- **Documentation #54 :** l'état initial et les décisions du 06/12 sont conservés comme historique ; cette section est l'état daté du 08/12. #54 reste ouverte ; ne pas écraser son historique ni ses ajouts techniques.


## Relevé historique du 06/12/2026

Main audité : `828f68c7660e9f1799eb014f1f031ebf865c8ef6` (#53 intégré, revue Maeva favorable et Chantal favorable, sept blobs conservés, CI verte). #32 fermée sans fusion, trois blobs via #33. #54/#55 ouvertes ; #56 exposition candidate ; #58 brouillon. Le relevé du 04/12 ci-dessous est historique pour les statuts de PR. Les bases et SHA historiques restent inchangés.

## État au relevé — 06/12 (historique)

- #44 `9fb44c80ca8005c9e478a88e428ed10980d101fa` : CI 4/4 verte ([unitaires](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47295301816), [PostgreSQL PR](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47295301862), [push](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47295296156)). Upgrade 014→018 et concurrence sur fixtures/base dédiée réussis ; recette réelle commune #50 toujours bloquante. #44 synchronisée historiquement avec `3bf1a7e`, pas encore avec le nouveau main.
- #50 `ac743cea` : cinq artefacts, attestations et vérification DW au rejeu à corriger. MDF 9 646 sur base neuve isolée, pas recette commune. #52 : rattrapage sur base jetable préchargée MDF 2025–2026 rapporté par Chantal dans sa revue #54 ; aucune exécution sur base partagée démontrée.
- #55 : inventaire favorable avec réserve de droits sur oracle historique repris dans #44 ; aucune clôture #3. #32 dépendance de reproductibilité ouverte.
- #58 `15d5b1d` : CI 3 workflows verts, V0.1.5 à recetter sur navigateur, B1 forestier non exécuté sur données réelles ; #56 `6442c43` candidat. Démonstrateur isolé, sans KPI incendie ni fusion. La livraison pédagogique prime.
- Sprint collectif proposé : ETL-CLOSURE-01, DW-CLOSURE-01, SRC-CLOSURE-01, QUA-CLOSURE-01, PIL-CLOSURE-01. Ludovic et Chantal mobilisés selon coordination ; démarrage des autres à confirmer. Aucune fin de mission attestée.

## Relevé historique du 04/12/2026

Base auditée : `3bf1a7e5cdded0be0d9e97790f753fe5701caafb`. 27 PR avant publication de ce lot : 15 fusionnées (14 vers main, #29 vers la branche historique), 12 ouvertes ; 26 tickets métier, 23 ouverts et 3 fermés. Les SHA et statuts sont un instantané, pas une promesse de résultat. Consulter les [PR](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pulls) et [tickets](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues) en direct.

## Socle intégré à main

| PR | Apport | Limite |
|---|---|---|
| #1, #2 | Cadrage Q1–Q6, spécification | Validation pédagogique / métier distincte |
| #26 | Gouvernance et contexte IA | Relectures humaines obligatoires |
| #27, #28 | Sources et qualité MDF | MDF-10 ouvert |
| #30 | COG 2024–2025 | Validité juridique à date non démontrée |
| #33 | Atelier KPI PDF/notebook/rapport | Remise enseignant non confirmée, deux années sur cinq |
| #34, #35, #36 | Audit PR #3, couche brute, CI | Staging et DW pas encore intégrés |
| #48 | Audit pédagogique et faisabilité | Pas de KPI définitif |
| #41 | Contrats qualité | Critères, pas preuve de recette |
| #52 | Référentiel départemental | Base neuve testée selon #42 ; extension existante à qualifier |
| #42 | Matrice et preuves de recette | Combinaison candidate, non recette finale |

## PR ouvertes au relevé

| PR | SHA court | Porte suivante |
|---|---|---|
| #3 | 5180426 | Réconciliation des lots, conservation historique |
| #31 | d08cff6 | Droits des preuves BDIFF ; code repris dans #53 |
| #32 | 4f3a7c0 | Comparaison des livrables avec #33, dépendances |
| #43 | 9fdfb03 | Rejeu DW et CI conjointe |
| #44 | d38dede | Migration 018, tests upgrade/concurrence ; CI PostgreSQL 2 échecs, unitaires 2 succès |
| #45 | 264bf1f | Vérificateur exhaustif et allowlist |
| #46 | 43ddf50 | Attribution des archives et sortie brouillon |
| #47 | 0e198e6 | Droits des preuves BDIFF ; code repris dans #53 |
| #49 | 69a5363 | Staging COG, convergence |
| #50 | ac743ce | Contrat cinq artefacts, attestations et rejeu DW |
| #51 | 0986356 | V1 conceptuelle fidèle, sortie brouillon et revue |
| #53 | 00ad608 | CI 2/2 verte, revue indépendante Chantal/Maeva attendue |

## Preuves et qualification

- [Recette MDF du 04/12](../qualite/recette-mdf-referentiel-52.md) : chargeur #50 ac743ce (scripts MDF identiques à #43 9fdfb03), DW #44 5409c55 (001–017), référentiel #52 ff34e91. 3 120 / 3 120 / 3 406 faits, total 9 646, rejeu zéro insertion, 168 compteurs Q3 historiques concordants ; 84 combinaisons supplémentaires 2026 sans référence historique. 252 combinaisons avec Q2/ventilation feu inconnus hors couverture BDIFF.
- [Recette du 03/12](../qualite/matrice-recette-qua-final-01.md) : 237 tests rapportés, 229 réussis, 6 échecs et 2 erreurs COG. Le refus des artefacts sans cible est reproduit ; rollback sans lot partiel, trois journaux FAILED. COG non qualifié sur cette combinaison.
- Le dernier candidat #44 ajoute 018, tests multi-connexion/upgrade et livrables étoile/SQL. Les jobs PostgreSQL du SHA d38dede échouent ; ne pas reporter les PASS de 001–017 à 018. Causes à analyser par Ludovic ; aucune nouvelle recette réelle affirmée ici.
- Les rapports sont des preuves déclarées par leurs auteurs, pas une réexécution PostgreSQL par la coordination. CI et empreintes de certains fichiers vérifiées séparément.

## Faisabilité et chemin critique

Q1 : effectifs historiques conditionnels, ratio forestier non qualifié. Q2 : bloqué par BDIFF et MDF-10. Q3 : mécanisme SQL et compteurs météo qualifiés sur candidat sous hypothèse, pas doctrine SDIS. Q4 : descriptif sur périodes comparables, pas cinq ans/national qualifiés. Q5/Q6 : données SDIS manquantes, pas de délais, simultanéité ni dimensionnement inventés.

Priorité actuelle : corriger #50 en coordination avec #44, qualifier #46, exécuter recette commune sur SHA figés (MDF + COG), vérifier rollback/rejeu, publier preuves, intégrer les lots, tester dashboard et préparer soutenance. BDIFF hors main tant que les droits et la provenance ne sont pas établis. Le 9 décembre : étoile historisée et testée ; le 11 : entrepôt et soutenance. Pas de GO livraison au relevé.

## Missions et responsabilités

| Responsable | Mission active | Attendu |
|---|---|---|
| Stéphane | ETL-FINAL-02 | Chargeurs cinq artefacts, CI commune, attribution MDF |
| Ludovic | DW-FINAL-02 | CI 018, modèle physique, concurrence, upgrade, KPI et démonstration |
| Chantal | QUA-FINAL-02 | Recette ciblée sur nouveaux SHA, preuves et revue #53 |
| Maeva | SRC-FINAL-02 | MDF-10, droits BDIFF, pilote IGN 31, revue #53 |
| Steve | PIL-FINAL-01 | Arbitrages #31/#47 et #46/#51 publiés ; consolidation, réconciliation #3/#32, Trello/tickets, soutenance |

Missions transmises par la coordination ; aucune attestation de fin de mission ni mise à jour Trello implicite. Onboarding #19/#20/#23/#24 encore ouverts ; #21/#22/#25 fermés. Contributions identifiables pour les cinq membres ; #11 reste ouvert.

## Apports techniques de Ludovic — reproduction de l’addendum #44 au SHA `9fb44c8`

Les passages ci-dessous sont conservés comme historique de la branche candidate ; les expressions « courant » et « 0 commit derrière » se rapportent aux SHA cités, non à main du 06/12. Le constat actuel ci-dessus prévaut. Les chemins cités sont ceux de #44, non des fichiers déjà intégrés. L’oracle historique contenant des colonnes dérivées BDIFF reste soumis à qualification des droits ou réduction aux seuls champs météo nécessaires.

# Addendum DW-FINAL-02 — stabilisation et livraison

## Synchronisation de la PR #44

- PR #44 synchronisée avec le `main` qui contient les apports #42 et #52, via un commit de merge à deux parents sur la branche `feat/39-entrepot-postgresql`. Aucun push sur `main`, aucun force push.
- Main au moment de la synchronisation : `3bf1a7e5cdded0be0d9e97790f753fe5701caafb` ; la branche PR est à jour par rapport à ce commit.
- La PR #44 reste ouverte et en brouillon. Aucune fusion n'est demandée avant la recette conjointe.

## Anomalies corrigées et tests ajoutés

- Migration additive **018** : scellement des identités OLD et NEW lors d'un UPDATE ; exception SCD2 limitée à la fermeture de l'observation COG 2024 au 1er janvier 2025 et à deux colonnes seulement.
- `tests/sql/test_dw_final.sql` vérifie qu'un UPDATE depuis une identité réconciliée vers une identité non réconciliée est refusé, et réciproquement.
- `tests/sql/test_warehouse.sql` vérifie qu'un GUC SCD2 ne permet ni modification de payload ni fermeture 2025→2026 ; il vérifie aussi le rollback d'un remplacement invalide de référence de même scope.
- `tests/test_postgres_concurrency.py` : test de deux connexions PostgreSQL avec observation d'une attente sur le verrou advisory.
- `scripts/db/test-upgrade-014-018.sh` : test de montée 014→018 sur base isolée déjà alimentée (staging, fait, journal réconcilié, couverture et référence).
- CI PostgreSQL étendue pour exécuter l'upgrade et la concurrence sur le service PostgreSQL 16.

## Preuves indépendantes Q3 / MDF

- La matrice QUA-FINAL-01 #42 rapporte 84/84 comparaisons Q3 météo 2025 concordantes.
- La reprise MDF #52 rapporte 1 560 lignes source en 2024, 1 560 en 2025, 1 703 en 2026 ; 3 120, 3 120 et 3 406 faits, soit 9 646 faits et zéro insertion au rejeu.
- La même preuve rapporte 168 clés historiques Q3 concordantes en 2024–2025 et 84 clés 2026 présentes en SQL. Le nouveau comparateur `scripts/recette/comparer_q3_2024_2026.py` vérifie les 168 compteurs contre le CSV historique et qualifie les 84 clés 2026 sans inventer d'oracle historique 2026.
- Dans l'essai MDF sans BDIFF, les 252 combinaisons ont zéro jour BDIFF couvert ; Q2 et les ventilations feu Q3 restent NULL. Q3 météo reste calculable.

## Référentiel #52 — limite sémantique

Les 13 codes REG=76 sont étayés par l'article 1 réglementaire et les CSV COG 2024–2026. Les bornes des JSON #52 sont explicitement des fenêtres techniques MDF, pas des dates de création/suppression ou une validité juridique universelle. Elles ne doivent pas être transposées telles quelles à la dimension départementale utilisée aussi par BDIFF. Les périodes observées propres à chaque extraction restent portées par `dw.f_source_coverage` ; la validité juridique à date doit être prouvée séparément.

## Convergence avec Stéphane — blocage restant

- **MDF** : #52 démontre le chargement 2024–2026 et le rejeu sur une base jetable neuve avec un référentiel candidat. L'intégration sur une base déjà alimentée et la qualification conjointe du contrat départemental restent à faire.
- **COG** : la revue indépendante #42 reproduit le refus du chargeur #50 par le contrat 015 : le CSV départements et le CSV écarts n'ont pas d'extraction/cible/journal. La PR #50 doit créer les deux identités d'attestation et vérifier les cibles DW au chemin `DEJA_APPLIQUE`. Le lot réel complet reste FAIL tant que cette correction n'est pas testée sur une base commune.
- **Q3** : les 168 compteurs historiques sont rapportés concordants ; les 84 combinaisons 2026 sont présentes mais sans référence historique 2026.
- **Q2 / intersections** : aucun Q2 définitif ; BDIFF n'est pas promu dans la preuve MDF. Les effectifs et intersections historiques (valeurs réservées selon #59) restent à réconcilier sur des données BDIFF autorisées, avec MDF-10 confirmé.

## Livrables pédagogiques

- `docs/modelisation/schema-conceptuel-final.md` — schéma conceptuel.
- `docs/entrepot/schema-etoile.mmd` et `schema-etoile.md` — diagramme étoile source/export.
- `docs/entrepot/schema-physique-final.md` et `dictionnaire-v0.md` — modèle physique et grains.
- `docs/entrepot/exemple-scd2-conques.md` — illustration SCD2 avec réserve sur les bornes synthétiques.
- `docs/kpi/definitions-q2-q3.md` — formules, dénominateurs et limites.
- `docs/resultats/qualification-q3-2024-2026.md` — qualification des 252 clés Q3.

**Décision : PR #44 reste en brouillon. Aucune fusion. Aucun KPI Q2 définitif sans couverture BDIFF qualifiée.**


### Oracle Q3 historique archivé

Le CSV historique 2024–2025 du commit `479e5d91296a5994eaed304678504cdc05fb3a17` est maintenant conservé dans `docs/resultats/references/kpi_scenarios_q2_q3_2024_2025.csv` (blob source `53b669018a5ee9c5737a3a53449c602982046b13`) avec son manifeste. Le comparateur utilise les colonnes Q3 uniquement. L'export SQL brut de la recette MDF #52 n'étant pas archivé, les 168 concordances sont rapportées par #52 mais le nouveau comparateur n'a pas encore été exécuté sur cet export ; il attend le fichier de sortie SQL complet. Les 84 clés 2026 sont rapportées présentes en SQL, sans oracle historique 2026.


### Preuve CI DW-FINAL-02 — head `9ff9ffd2297e6a2636cf210ab2b4043fb1833c5a`

- **4/4 contrôles verts** : [unit tests Ubuntu + Windows](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47294362126), [PostgreSQL 16 pull_request](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47294362158), [PostgreSQL 16 push](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47294353733).
- La montée **014→018** a réussi sur une base PostgreSQL 16 dédiée déjà alimentée ; le fait, le staging, le journal RECONCILED, la couverture et la référence sont restés visibles après upgrade.
- Le test de promotions concurrentes sur **deux connexions** a réussi : la seconde session a été observée en attente du verrou advisory, puis sa promotion chevauchante a été rejetée (SQLSTATE 23P01).
- Le remplacement atomique de référence et le rollback d'une tentative invalide sont testés dans la suite SQL. Le scellement OLD et NEW et les limites SCD2 sont testés dans les deux suites SQL.
- PR #44 reste ouverte, en brouillon, mergeable et à 0 commit derrière main. Aucune fusion n'a été effectuée.

### Point Q3 — oracle historique

Le CSV historique 2024–2025 est archivé dans `docs/resultats/references/kpi_scenarios_q2_q3_2024_2025.csv`, avec le manifeste. Le comparateur `scripts/recette/comparer_q3_2024_2026.py` est testé unitairement. L'export SQL brut de la recette MDF #52 n'a pas été archivé : les 168 concordances sont rapportées par #52, mais le nouveau comparateur n'a pas encore été exécuté contre cet export. Les 84 clés 2026 sont rapportées présentes en SQL, sans référence historique 2026.


## Historique conservé

<details>
<summary>Instantané du 27 novembre 2026 (supplanté par le relevé ci-dessus)</summary>

# État du projet — instantané du 27/11/2026
Base auditée : main df65c0bc2b4ff7d808009cbfcaff8cd8ef83774b. Actualiser via une PR après changement matériel ; vérifier les tickets et PR en direct avant chaque session.
| Domaine | État / preuve |
|---|---|
| Cadrage, rôles, Q1–Q6 | Documentés sur main, PR #1 fusionnée |
| Spécification V1 | PR #2 fusionnée, contrôles A1–A4 ouverts |
| Sources, KPI et dashboard | PR #3 ouverte, 65 fichiers lors de l'audit, non fusionnable ; résultats annoncés non réexécutés dans cet audit |
| Réserves | Provenance BDIFF/TLS, alias date/Reference_time, référentiel INSEE disponible sur PR #30, intégration à qualifier, faibles effectifs SDIS 31, sources IGN/SDIS, revue humaine |
| Contributions | Maeva PR #27 et Chantal PR #28 fusionnées dans main ; preuves documentaires et tests publiés, limites scientifiques maintenues. Maeva PR #30 COG INSEE 2024–2025 ouverte, Ludovic PR #29 (intersection des cohortes à démontrer ; cible branche PR #3). Stéphane : première contribution de démarrage attendue. |
| Onboarding | #21 fermé avec réserves ; #22 fermé ; #19, #20, #23, #24 ouverts au dernier relevé. Accès individuels à confirmer selon preuves. |
| Gouvernance IA | #25, PR #26 ouverte ; revue indépendante de Maeva reçue et corrections apportées |
| Entrepôt historisé | Non démontré dans main |
## Reprise
Lire les [issues](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues) et [PR](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pulls), puis vérifier les preuves. Ne pas interpréter le statut d'un ticket comme validation scientifique.

</details>


## Checkpoint PIL-INTEG-05 — 8 décembre

#61 intégrée par squash dans main `9ecdc1496ca4f8c5cf6f2ad10d9b8529e2eb07ca` ; correction 020 #62 `f1d8d1d54ff4d585162e2d4395fabee4efa855b8` et CI concurrence #50 `0910a84c2a1b2e5556c424cf6a03ac7f52a6f83f` reprises. Ancien #63 non promouvable : référence BDIFF codée en dur signalée par Maeva. Nouveau parent unique main, recette BDIFF privée obligatoire (non exécutée), Q2 bloqué. Les preuves 019 restent historiques ; recette indépendante 020, CI commune, revue diffusion et rôle runtime restent ouverts. KPI #65–67 en parallèle, hors ce candidat.
