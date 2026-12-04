# État du projet — convergence PostgreSQL / Staging, 02/12/2026

**Dépôt :** Steve-Landry-NONO/feux-de-foret-occitanie  
**main audité :** 6e27aaa40c733636815b8f900591e5cf99edc571 (après PR #30 et #35).  
**Branche :** feat/39-entrepot-postgresql.  
**Commit de convergence main + branche :** 1e441a7d41d4083ef48a28c23dace709fd701a4f.  
**PR physique :** #44, ouverte en brouillon vers main. Aucun merge effectué.

| Domaine | État vérifié |
|---|---|
| PR #30 — COG INSEE | Fusionnée dans main ; snapshots Occitanie 2024/2025, mouvements et manifeste versionnés |
| PR #35 — couche brute | Fusionnée dans main ; ingestion brute contrôlée, journal, intégrité, verrou et promotion |
| PR #43 — Staging MDF | Toujours en brouillon sur feat/15-couche-brute ; le consolidateur MDF et son contrat existent sur cette branche, pas encore intégrés dans main |
| PR #44 — PostgreSQL | Brouillon ouvert ; branche synchronisée avec main sans force push ; migrations 008–014 ajoutées |
| Contrat MDF | Mapping proposé sur #39 ; confirmation de Stéphane attendue sur source_year, source_row_number et sidecar/manifeste |
| Journal de chargement | infra.load_journal, begin_load, finish_load et record_load_failure ajoutés |
| Couverture | dw.f_source_coverage explicite ; les références ne se chevauchent pas par département/période |
| KPI | Q2 NULL si couverture BDIFF incomplète ; Q3 calculé sur prévisions disponibles ; aucun MAX(niveau_danger) |
| COG SCD2 | DDL, staging et fonctions SQL créés ; aucune donnée réelle COG chargée dans cette PR |
| IGN / SDIS | Sources toujours indisponibles/non autorisées ; aucune donnée fictive |
| Chargements réels BDIFF/MDF | Non réalisés dans cette PR ; réconciliation 413/472 et intersections 159/208 en attente |

## Modifications physiques dans #44

- Migration 008 : journal de chargement, réconciliation et couverture.
- Migration 009 : vues Q2/Q3 corrigées et paires J+1/J+2 explicites.
- Migration 010 : idempotence et détection des conflits de contenu.
- Migration 011 : DIM_COMMUNE SCD2 d'observation et référentiel des mouvements INSEE.
- Migration 012 : horodatage UTC MDF obligatoire.
- Migration 013 : contrôle des cinq sorties COG et publication atomique du lot.
- Migration 014 : filtre Occitanie sur 13 départements et preuve obligatoire de validité départementale.
- Tests SQL : deux échéances d'une même ligne, rejeu, conflit, rollback, couverture absente, scopes chevauchants, extraction partielle, snapshots COG et mouvements.

## SCD2 communal — règle de prudence

Les snapshots INSEE décrivent les états aux 1er janvier 2024 et 2025. Les colonnes observed_from/observed_to décrivent la succession des observations annuelles, pas une validité juridique. Les dates business_valid_from/business_valid_to restent NULL avec validity_evidence=snapshot_only tant qu'une date d'effet officielle et une interprétation non ambiguë ne justifient pas un intervalle métier. Les mouvements DATE_EFF restent conservés dans une table dédiée et ne sont pas joints directement aux faits.

## CI et tests

- Sur le commit 7c266d6472e70d7e486239cdc827f06e42b292e2, les quatre contrôles GitHub Actions sont réussis : tests unitaires Ubuntu, tests unitaires Windows, PostgreSQL 16 sur push et PostgreSQL 16 sur pull_request.
- Sur le commit ef0dfc0dc14359f52debb957113dd0a1f0e75e68, les quatre contrôles CI ont réussi : tests unitaires Ubuntu, tests unitaires Windows, PostgreSQL 16 sur push et PostgreSQL 16 sur pull_request. Sur le commit 76e9a039d49dde42d4b06ff52cd4db836c8559c7, les quatre contrôles CI ont réussi : tests unitaires Ubuntu, tests unitaires Windows, PostgreSQL 16 sur push et PostgreSQL 16 sur pull_request. Les migrations 001 à 014 et les fixtures SQL ont été exécutées réellement sur PostgreSQL 16.16, y compris le filtre des 13 départements, le refus d'une validité départementale non prouvée, le lot COG incomplet et le rollback après application du premier snapshot.
- Les fixtures couvrent deux échéances d'une même ligne source, rejeu identique, conflits de SHA/payload, rollback, référence avant/après réconciliation, extraction partielle, scopes chevauchants, absence de couverture BDIFF, Q3 indépendant, COG SCD2, mouvements et remplacement de photographie.
- Aucun PostgreSQL local n'est disponible dans l'environnement de contribution ; la preuve d'exécution est la CI.
- Aucun chargement réel ni aucune réconciliation des 413/472 et 159/208 n'est revendiqué à ce stade.

## Responsabilités

- Stéphane : fichiers bruts, manifestes, Staging CSV, chargeur Python et transactions.
- Ludovic : DDL, migrations, dimensions, faits, contraintes, journal SQL, vues et définitions analytiques.
- Chantal : validation des portes de qualité et de la recette.
- Steve : coordination, arbitrages et revue.

## Prochaines actions

1. Vérifier la réussite du workflow PostgreSQL 16 sur le dernier commit.
2. Obtenir la confirmation de Stéphane sur le mapping CSV MDF et les champs source_year/source_row_number.
3. Exécuter ensemble le test de chargement MDF : deux horizons même ligne, rejeu identique, conflit et rollback.
4. Charger les snapshots COG et mouvements via le pipeline commun, puis vérifier les effectifs réels 4 453/4 446 et les 26 mouvements.
5. Charger BDIFF réel uniquement si fichiers, provenance et droits sont confirmés ; exécuter la réconciliation historique.
6. Maintenir #39 et #16 ouverts jusqu'aux preuves et revues.

**Gouvernance :** aucune modification directe de main, aucun force push, aucune fusion ni clôture de ticket par cette contribution.


---

# Addendum de qualification DW-FINAL-01 — 03/12/2026

Cet addendum remplace les états précédents lorsqu'ils divergent ; les sections datées ci-dessus sont conservées comme historique.

## État actuel des PR

- **PR #44** : ouverte, en brouillon, ciblée sur `main`, head courant `cdb12d9e3c9a0febd4a05ff0d46bc9725c405d65`. Aucun merge, aucune modification directe de `main`.
- **PR #43 (MDF)** : base désormais `main`. Les champs `source_year` et `source_row_number` sont présents dans le contrat de chargement. Les deux tests unitaires CI sont verts ; le test conjoint du chargeur réel avec les migrations 001–017 reste à exécuter. Le chemin de rejeu rapide a été relevé en revue.
- **PR #50 (COG)** : deux tests unitaires CI verts. Le chargeur actuel ne crée que trois extractions/cibles et laisse les artefacts départements/écarts sans extraction/cible/journal. Il doit être adapté au contrat strict 015 avant publication ; revue publiée sur la PR #50.
- **PR #51** : le blob de `docs/modelisation/modele-decisionnel-v1-ludovic.md` est identique à celui de la PR #3 (SHA `16bbf87b85a689a9c415a7a99291348855985629`). Reprise fidèle, mais proposition conceptuelle non approuvée.

## Qualification physique ajoutée

- **015 — qualification finale** : cardinalités staging/cible recalculées depuis PostgreSQL ; couverture immuable après promotion ; protection des intervalles départementaux contre l'invisibilisation de faits ; contrat obligatoire des cinq artefacts COG.
- **016 — scellement** : staging et faits immuables après `RECONCILED` ; correction par nouvelle extraction ; attestation COG liée au SHA, au manifeste et à l'effectif ; métadonnées des artefacts immuables après conformité ; fermeture d'observation communale réservée à la fonction SCD2.
- **017 — concurrence** : verrou advisory transactionnel par source pour sérialiser les modifications de couverture et les promotions/suppressions de références.
- Dictionnaire, contrat staging et schéma physique final mis à jour dans `docs/entrepot/`.
- `tests/sql/test_dw_final.sql` ajouté et appelé depuis `scripts/db/test-integration.sh`.
- `scripts/db/reconcile-q3.sql` et `scripts/db/reconcile-j1-j2.sql` exécutés en CI sur des fixtures synthétiques ; l'exécution sur les données météo/BDIFF réelles autorisées reste à faire.

## Preuve CI actuelle

Sur le head `cdb12d9e3c9a0febd4a05ff0d46bc9725c405d65`, les quatre contrôles sont verts :
- [Tests unitaires Ubuntu + Windows](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47203679381)
- [PostgreSQL 16 — pull_request](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47203679596)
- [PostgreSQL 16 — push](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47203671464)

Les migrations 001–017 sont appliquées sur PostgreSQL 16.16 dans les jobs d'intégration ; `test_warehouse.sql` et `test_dw_final.sql` terminent chacun par `ROLLBACK`. Les données de ces scénarios sont synthétiques.

## Blocages avant KPI définitif

- Le chargeur COG #50 doit ajouter les extractions et journaux des deux artefacts de contrôle, puis contrôler les cibles DW au rejeu.
- Le test conjoint MDF #43 avec migrations 015–017 n'a pas encore eu lieu.
- MDF-10 et la cohorte métier restent non confirmés.
- La couverture BDIFF réelle n'a pas été qualifiée ; Q2 reste non calculable en l'absence de couverture complète de la cohorte.
- Q3 SQL est testé sur fixtures en CI, mais pas exécuté sur une base partagée avec les prévisions météo autorisées.
- Les rapprochements BDIFF 413/472 et intersections 159/208 restent à exécuter.
- Aucun chargement réel MDF/BDIFF/COG n'est revendiqué comme validé dans la base de recette de #44.

**Décision : PR #44 maintenue en brouillon. Aucun KPI définitif tant que MDF-10, la cohorte et la couverture nécessaire ne sont pas confirmés.**


### Complément de recette — migration 017 et audit J+1/J+2

- Migration **017** ajoutée : verrou advisory transactionnel par source pour sérialiser les modifications de couverture et les promotions/suppressions de références. Le contrôle des chevauchements est rejoué après acquisition du verrou.
- Recette SQL ajoutée : `scripts/db/reconcile-j1-j2.sql` produit E, A, B, A∩B, les différences et le détail département-jour ; le rapport `docs/resultats/intersection_j1_j2_feux.md` précise que les nombres 159/208 présents dans la proposition conceptuelle ne sont pas validés dans cette PR tant que le calcul n'est pas reproduit sur la base partagée.
- Q3 reste préparé dans `scripts/db/reconcile-q3.sql`, non exécuté sur les données météo autorisées de la base de recette.


### Vérification du head final de la PR #44

- Head courant : `cdb12d9e3c9a0febd4a05ff0d46bc9725c405d65` ; PR #44 ouverte, draft, mergeable ; base `main` ; comparaison avec main : 0 commit derrière.
- CI du head courant : **4/4 succès** — [Ubuntu/Windows](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47203679381), [PostgreSQL 16 pull_request](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47203679596), [PostgreSQL 16 push](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47203671464).
- Les scripts `reconcile-j1-j2.sql` et `reconcile-q3.sql` sont exécutés par la CI sur les fixtures synthétiques ; ils restent à lancer sur la base partagée après chargement autorisé.


### Audit Q2/Q3 — portée de la preuve CI

Les scripts `reconcile-j1-j2.sql` et `reconcile-q3.sql` sont inclus dans `test_warehouse.sql` et exécutés par la CI sur les fixtures synthétiques. Cela valide les requêtes et les garde-fous SQL ; les sorties synthétiques sont annulées et ne constituent pas une preuve de KPI réel. L'exécution sur la base partagée avec les extractions autorisées reste à faire.


---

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
- **Q2 / intersections** : aucun Q2 définitif ; BDIFF n'est pas promu dans la preuve MDF. Les 413/472 événements et 159/208 intersections restent à réconcilier sur des données BDIFF autorisées, avec MDF-10 confirmé.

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
