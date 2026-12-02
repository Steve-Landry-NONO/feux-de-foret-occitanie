# Dictionnaire physique — convergence PostgreSQL / Staging

**Version :** 0.2 — 2 décembre 2026  
**Moteur :** PostgreSQL 16  
**Référence conceptuelle :** PR #29, commit 4eb95bf470031aabfdac76cf389acdc771e0878d, sections 10.1 à 10.8.  
**Branche :** feat/39-entrepot-postgresql — PR #44.

## 1. Architecture

| Schéma | Responsabilité |
|---|---|
| raw | Réservation ; fichiers originaux immuables et manifestes restent dans la couche brute |
| stg | Contrat d'échange avec le pipeline de Stéphane |
| dw | Dimensions, faits élémentaires et référentiels |
| infra | Journal des migrations et journal des chargements |
| mart | Vues analytiques Q2–Q3 |

## 2. Dimensions et références

| Table | Grain / clé métier | Contraintes et rôle |
|---|---|---|
| dw.dim_source | Un jeu de données canonique ; source_code | PK source_sk, code unique |
| dw.dim_extraction | Source × année × scope_hash × file_sha256 | Identité immuable, complétude, date de collecte réelle, parseur, TLS, métadonnées |
| dw.dim_extraction_reference | Une photographie sélectionnée par source × année × scope | FK composite ; promotion seulement après journal RECONCILED ; pas de scopes temporels chevauchants |
| dw.dim_date | Une date civile | PK date_key ; fonction ensure_date_range |
| dw.dim_departement | Code département × période métier prouvée | PK technique ; code texte ; intervalles semi-ouverts ; validity_evidence/source obligatoires pour résoudre un fait ; exclusion anti-chevauchement |
| dw.dim_commune | Code INSEE × millésime COG | SCD2 des observations 2024/2025 ; intervalles observés distincts des validités métier |
| dw.f_source_coverage | Extraction × département × période | Statut complete/partial/unknown ; preuve de couverture ; périodes non chevauchantes par extraction |

## 3. Journal et staging

| Table | Grain | Règle |
|---|---|---|
| infra.schema_migrations | Une migration versionnée | SHA-256 du SQL appliqué |
| infra.load_journal | Extraction × table cible | SHA de sortie, parseur, cardinalités, statut, erreurs et horodatages ; identité idempotente |
| infra.load_lot / infra.load_lot_artifact | Lot logique COG × cinq sorties du manifeste | Exige les cinq CSV conformes et leurs SHA avant toute publication DW ; marque APPLIED après réconciliation des cibles |
| stg.bdiff_event | Événement source × extraction | Unicité extraction × année × numéro ; hash payload |
| stg.mdf_prevision | Ligne source × échéance × extraction | Unique extraction × source_row_number × echeance ; unique extraction × département × validité × échéance ; horodatage UTC obligatoire |
| stg.cog_commune_snapshot | Commune active × extraction/millésime | COM uniquement, codes texte, hash du payload |
| stg.cog_commune_movement | Ligne de mouvement INSEE × extraction | DATE_EFF, MOD, types et codes avant/après ; COMD conservé comme mouvement |
 
Le CSV MDF actuel ne fournit pas encore explicitement source_year et source_row_number ; ces valeurs doivent être ajoutées ou associées par un sidecar déterministe. extraction_sk est résolu via l'identité de l'archive source, pas à partir du SHA du CSV consolidé.

## 4. Faits

| Table | Grain | Clé et règle |
|---|---|---|
| dw.f_bdiff_event_version | Événement source × extraction | Unicité source × année × numéro × extraction ; hash de contenu ; historique conservé |
| dw.f_prevision_danger | Département × date validité × échéance × extraction | Unicité par grain ; hash de contenu ; plusieurs productions ambiguës dans une extraction sont refusées |
| dw.ref_commune_movement | Ligne de mouvement × extraction | Conserve la relation INSEE et sa date d'effet ; aucune jointure directe aux faits |

Aucun fait forestier IGN ou opérationnel SDIS n'est ajouté sans source identifiée, accessible et autorisée.

## 5. Journal de chargement et idempotence

- infra.begin_load crée/réouvre le lot et verrouille l'identité extraction × cible.
- Même SHA de sortie et statut RECONCILED : lot déjà chargé, aucune réécriture.
- Même clé de fait et même payload_sha256 : rejeu identique, insertion sans doublon.
- Même clé et hash différent : conflit explicite et rollback.
- infra.finish_load exige staged_rows = expected_rows et inserted_rows + identical_rows = staged_rows, avec zéro conflit.
- Après rollback, infra.record_load_failure inscrit l'échec hors transaction annulée.
- Une extraction ne devient référence qu'après réconciliation de la cible attendue et déclaration de couverture.

## 6. KPI Q2–Q3

La vue mart.v_q2_q3_j1_j2 construit une paire J+1/J+2 par jointure explicite dans la même extraction.

- Q2 : numérateur et dénominateur NULL si la couverture BDIFF n'est pas complète pour toutes les journées de la cohorte ; statut et pourcentage de couverture restent visibles.
- Q3 : jours de surveillance et taux de mobilisation calculés sur les prévisions disponibles, indépendamment de BDIFF.
- Les sous-comptes Q3 avec feu / sans feu observé restent NULL si la couverture BDIFF n'est pas complète.
- Aucun MAX(niveau_danger) n'est utilisé pour masquer une ambiguïté.
- Zéro feu n'est imputé que pour une journée couverte par une déclaration BDIFF complete.

## 7. SCD2 communal et dates

Les snapshots COG décrivent la géographie au 1er janvier 2024 et au 1er janvier 2025. Les colonnes observed_from/observed_to représentent uniquement la succession des observations annuelles. Elles ne constituent pas une validité juridique.

Les colonnes business_valid_from/business_valid_to restent NULL et validity_evidence vaut snapshot_only tant qu'une date d'effet officielle et une interprétation non ambiguë ne justifient pas un intervalle métier. Les 26 mouvements régionaux sont conservés avec DATE_EFF et types avant/après ; les codes historiques ne sont jamais réécrits dans les faits.

## 8. Dépendances

- Le chargeur Python MDF/COG et les manifestes restent sous responsabilité de Stéphane.
- Le mapping CSV MDF doit être confirmé conjointement ; le contrat est détaillé dans contrat-staging.md.
- L'hypothèse MDF-10 sur la sémantique de la date des archives reste à confirmer.
- Les données BDIFF réelles et la provenance des ZIP doivent être autorisées et accessibles avant rapprochement.
- Les référentiels IGN et les données SDIS restent hors du modèle physique tant que leurs sources ne sont pas disponibles.
