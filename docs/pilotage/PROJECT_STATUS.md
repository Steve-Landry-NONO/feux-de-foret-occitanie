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
