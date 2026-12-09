# Dictionnaire physique — convergence PostgreSQL / Staging

**Version :** 0.4 — 4 décembre 2026  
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
 
Le Staging MDF actuel transporte désormais explicitement `source_year` et `source_row_number` dans `prevision_meteo.csv` lorsque le manifeste de collecte est fourni à `scripts/consolider_meteo.py`. `source_year` provient de `annee_archive` dans le manifeste ; sans manifeste, il reste vide et le chargeur PostgreSQL refuse le lot. `source_row_number` est le numéro stable de ligne dans l'archive décompressée (en-tête = ligne 1), conservé à l'identique pour J+1 et J+2 ; il n'est jamais recalculé après tri ou concaténation. `extraction_sk` est résolu par `sha256_source + source_year + scope_hash`, puis par l'identité immuable de l'extraction ; le SHA du CSV consolidé ne remplace pas le SHA du fichier brut.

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


## 9. Qualification finale — migration 015

| Objet | Grain / rôle | Garantie |
|---|---|---|
| infra.cog_artifact_contract | Un contrat par artefact COG obligatoire | Source, année et cible attendues pour chacun des cinq fichiers |
| infra.cog_artifact_validation | Une attestation par artefact de contrôle et extraction | SHA source, SHA manifeste, effectif du fichier et preuve de validation ; cible journalisée |
| infra.actual_load_cardinality | Extraction × cible (fonction) | Compte réel des lignes staging et DW pour MDF, BDIFF, COG et attestations |

**Réconciliation :** `infra.finish_load` refuse désormais un écart entre le nombre attendu, le nombre réellement présent en staging, le nombre réellement présent dans la cible et la somme insérées + identiques. Les nombres déclarés par le chargeur ne suffisent plus à eux seuls.

**Protection temporelle :** une mise à jour ou suppression de `dw.dim_departement` est refusée si elle rendrait un fait BDIFF/MDF existant hors intervalle, changerait son code département ou retirerait sa preuve. Les périodes restent semi-ouvertes `[valid_from, valid_to)`.

**Couverture :** après promotion, INSERT, UPDATE et DELETE sont interdits sur `dw.f_source_coverage`. La couverture fait partie de la définition de la référence et ne peut pas évoluer indépendamment des faits sélectionnés.

**COG :** pour le lot de production `COG_INSEE_OCCITANIE`, chaque fichier doit correspondre à un couple extraction/cible imposé par `infra.cog_artifact_contract`. Les cinq journaux doivent être RECONCILED avant `APPLIED`. Pour les deux artefacts de contrôle, le journal porte une attestation (une ligne) tandis que `source_row_count` conserve le nombre réel de lignes du fichier source.

## 10. Commandes reproductibles

```bash
cp .env.example .env
docker compose up -d db
bash scripts/db/migrate.sh
bash scripts/db/test-integration.sh
```

Après autorisation et chargement réel :

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f scripts/db/reconcile-real-data.sql
```

Le schéma conceptuel V1 repris dans la PR #51 est identique au blob de la PR #3, mais conserve son statut « proposition non approuvée ». Les migrations 001–015 décrivent le schéma physique exécutable ; elles ne valent pas approbation métier du modèle conceptuel.


### Complément migration 016 — scellement du rejeu

Après `RECONCILED`, les lignes de staging et de faits sont immuables. Une correction doit produire une nouvelle extraction et un nouveau hash ; le rejeu de même SHA ne peut plus être rendu trompeur par une modification directe des lignes déjà réconciliées. Les snapshots `dw.dim_commune` ne peuvent être fermés qu'au travers de `dw.apply_commune_snapshot`, qui autorise uniquement la transition d'observation SCD2. Les artefacts COG deviennent immuables après conformité ; les attestations doivent correspondre au SHA de l'artefact, à l'effectif source et au SHA du manifeste du lot.


### Complément migration 017 — concurrence des références

`dw.lock_reference_source_scope(source_sk)` acquiert un verrou advisory transactionnel partagé par les écritures de couverture et les promotions/suppressions de références d'une même source. Le contrôle de chevauchement est effectué après acquisition du verrou, y compris entre millésimes. La suppression de l'ancienne référence et l'insertion de la nouvelle restent dans la même transaction ; une transaction concurrente attend puis revalide son périmètre sur l'état commité.


## 11. Scellement et SCD2 — migration 018

`infra.prevent_reconciled_load_mutation()` contrôle les deux côtés d'une modification :

- INSERT : identité NEW ;
- DELETE : identité OLD ;
- UPDATE : OLD **et** NEW. Si l'une des deux extractions a un journal `RECONCILED` pour la cible, la modification est refusée.

L'unique exception porte sur `dw.dim_commune` et sur une UPDATE qui ne modifie que `observed_to` et `is_latest_observed`, avec ancienne observation ouverte/courante, millésime 2024, nouvelle borne au 1er janvier 2025 et statut courant mis à faux. Les attributs descriptifs, codes, millésime, hash, extraction et colonnes de validité métier doivent rester identiques.

### Référentiel départemental #52

Les fichiers #52 prouvent les 13 codes `REG=76` par l'article 1 du décret et les snapshots COG INSEE 2024–2026. Attention : les bornes `valid_from/to` des JSON sont des fenêtres techniques de travail MDF ; `preuves.json` précise qu'elles ne datent ni la création ni la suppression des départements. Elles ne doivent pas être utilisées comme validité juridique générale ni comme oracle de validité BDIFF. Les périodes réellement observées par chaque extraction sont déclarées dans `dw.f_source_coverage`. La validité juridique à date doit rester étayée par une preuve propre.

### Recette multi-connexion et upgrade

- `tests/test_postgres_concurrency.py` ouvre deux connexions PostgreSQL et observe explicitement la seconde en attente du verrou ; la promotion chevauchante est ensuite rejetée.
- `scripts/db/test-upgrade-014-018.sh` vérifie la conservation des lignes, du journal et de la référence lors d'une montée de version sur une base déjà alimentée.
- `tests/sql/test_warehouse.sql` couvre le remplacement atomique d'une référence de même périmètre et vérifie que le rollback d'une tentative invalide restaure la référence précédente.
