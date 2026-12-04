# Schéma physique final — entrepôt PostgreSQL 16

**Qualification :** DW-FINAL-02 · tickets #6, #16, #39, #9 · PR #44  
**Migrations :** 001 à 018, appliquées dans l'ordre lexical par `scripts/db/migrate.sh`.

## Vue physique par couche

```mermaid
flowchart LR
  subgraph RAW["raw — archives immuables"]
    MDF["Archives MDF"]
    BDIFF["Archives BDIFF"]
    COG["COG INSEE"]
  end
  subgraph STG["stg — contrat pipeline"]
    SM["mdf_prevision"]
    SB["bdiff_event"]
    SC["cog_commune_snapshot"]
    SCM["cog_commune_movement"]
  end
  subgraph INFRA["infra — contrôle et rejeu"]
    J["load_journal"]
    L["load_lot / load_lot_artifact"]
    V["cog_artifact_validation"]
    C["cog_artifact_contract"]
  end
  subgraph DW["dw — référentiels et faits"]
    SRC["dim_source"]
    EXT["dim_extraction"]
    REF["dim_extraction_reference"]
    DEP["dim_departement"]
    COM["dim_commune"]
    BFACT["f_bdiff_event_version"]
    MFACT["f_prevision_danger"]
    MOV["ref_commune_movement"]
    COV["f_source_coverage"]
  end
  subgraph MART["mart — indicateurs"]
    Q["v_q2_q3_j1_j2"]
  end
  MDF --> SM
  BDIFF --> SB
  COG --> SC
  COG --> SCM
  SM --> MFACT
  SB --> BFACT
  SC --> COM
  SCM --> MOV
  SRC --> EXT
  EXT --> REF
  EXT --> J
  EXT --> COV
  EXT --> SC
  EXT --> SCM
  DEP --> BFACT
  DEP --> MFACT
  DEP --> COV
  REF --> Q
  COV --> Q
  BFACT --> Q
  MFACT --> Q
  C --> L
  L --> J
  V --> J
```

## Relations et grains

| Objet | Grain | Clé / contrainte principale |
|---|---|---|
| `dw.dim_source` | source canonique | `source_code` unique |
| `dw.dim_extraction` | source × année × périmètre × SHA brut | identité unique ; collecte réelle ; complétude |
| `dw.dim_extraction_reference` | source × année × scope sélectionné | une photographie de référence par scope |
| `dw.dim_departement` | code × intervalle métier | période semi-ouverte `[valid_from, valid_to)`, sans chevauchement |
| `dw.dim_commune` | code INSEE × millésime COG | une version par snapshot ; observation distincte de validité métier |
| `stg.mdf_prevision` | extraction × ligne source × échéance | autorise J+1 et J+2 pour la même ligne |
| `dw.f_prevision_danger` | extraction × département × date valide × échéance | grain unique ; hash de contenu |
| `stg.bdiff_event` | extraction × ligne/événement source | numéro source stable |
| `dw.f_bdiff_event_version` | événement × extraction | versions source conservées |
| `dw.f_source_coverage` | extraction × département × période | statut complete/partial/unknown |
| `dw.ref_commune_movement` | extraction × ligne de mouvement | DATE_EFF et relation avant/après conservées |
| `infra.load_journal` | extraction × cible | hash, version parseur, comptes, statut |
| `infra.load_lot_artifact` | lot COG × artefact | SHA, extraction, cible et validation |
| `infra.cog_artifact_validation` | attestation × extraction de contrôle | SHA fichier/manifeste et effectif source |

## Invariants de qualification

1. **Réconciliation :** `infra.finish_load` recompte les lignes réelles en staging et dans la cible ; les nombres transmis par le chargeur ne suffisent pas.
2. **Idempotence et conflits :** même identité et même contenu = opération sans doublon ; hash divergent = conflit et rollback.
3. **Référence :** extraction complète, journal de la cible attendue RECONCILED et couverture déclarée avant promotion.
4. **Couverture :** après sélection de référence, aucun ajout, changement ou retrait de couverture.
5. **Historique départemental :** une modification d'intervalle qui rend un fait existant invisible, change son code ou retire sa preuve est refusée.
6. **Rejeu :** staging et faits sont immuables après RECONCILED ; les changements de contenu passent par une nouvelle extraction. Seule la fermeture contrôlée des intervalles d'observation communaux est permise via la fonction SCD2.
7. **COG :** les cinq artefacts doivent correspondre à leur extraction, leur cible et leur journal. Les deux fichiers de contrôle passent par une attestation journalisée, sans être artificiellement chargés comme dimension.
8. **SCD2 communal :** `observed_from/observed_to` décrivent les dates des snapshots observés. `business_valid_from/business_valid_to` décrivent la validité métier/juridique seulement si une date d'effet officielle la démontre. Les deux notions ne sont jamais interchangeables.
9. **Concurrence :** un verrou advisory transactionnel par source sérialise les écritures de couverture et les promotions ; les chevauchements sont revalidés après acquisition du verrou.
10. **Q2/Q3 :** Q2 reste non calculable si la couverture BDIFF de la cohorte n'est pas complète ; Q3 repose sur les prévisions météo autorisées et ne transforme pas une absence BDIFF en zéro.
11. **Scellement OLD/NEW :** tout UPDATE de staging/fait vérifie les deux identités d'extraction. Si l'ancienne ou la nouvelle identité est RECONCILED, la modification est refusée, sauf la fermeture d'observation communale strictement bornée (2024 → 2025) sans autre colonne modifiée.

## Migrations et commandes de recette

Les migrations 001–014 restent inchangées ; DW-FINAL-01 et DW-FINAL-02 ajoutent les migrations additives `015_qualification_finale_entrepot.sql`, `016_sceller_rejeux_et_lots_cog.sql`, `017_serialiser_promotions_couverture.sql` et `018_sceller_old_new_et_borner_scd2.sql`.

```bash
cp .env.example .env
# renseigner le mot de passe local et DATABASE_URL

docker compose up -d db
bash scripts/db/migrate.sh
bash scripts/db/test-integration.sh
bash scripts/db/test-upgrade-014-018.sh
python -m pip install psycopg2-binary==2.9.11
python -m unittest discover -s tests -p test_postgres_concurrency.py -v
```

La commande de migration applique les fichiers non encore enregistrés et compare leur SHA-256 avec `infra.schema_migrations`. Ne pas éditer une migration déjà appliquée.

Après chargement réel autorisé uniquement :

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f scripts/db/reconcile-real-data.sql
# Contrôle Q3 technique, après chargement météo autorisé et promotion :
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f scripts/db/reconcile-q3.sql
# Intersection BDIFF × J+1/J+2, avec détail des jours hors cohorte :
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f scripts/db/reconcile-j1-j2.sql
```

## Statut de recette

- Les tests SQL de `tests/sql/test_warehouse.sql` et `tests/sql/test_dw_final.sql` sont des fixtures synthétiques isolées et annulées.
- Les migrations 015–016 rendent volontairement incompatible l'ancien chemin COG de la PR #50 tant que les deux artefacts de contrôle ne possèdent pas leurs extractions et journaux.
- Le test conjoint du chargeur MDF réel, le test COG avec les cinq correspondances, la réconciliation BDIFF réelle et la validation MDF-10 restent des critères de recette avant KPI définitif. Les scripts d'audit SQL ne sont pas encore exécutés sur les données réelles autorisées.
- Le modèle conceptuel V1 repris dans la PR #51 est conservé comme proposition non approuvée ; ce schéma physique ne vaut pas validation métier du modèle conceptuel.


## Stabilisation DW-FINAL-02 — migration 018

La migration 018 ne change pas les données déjà réconciliées. Elle remplace la fonction de scellement pour contrôler l'identité quittée (OLD) et l'identité reçue (NEW) sur UPDATE. L'exception de fermeture SCD2 exige simultanément : ancienne observation ouverte et courante, millésime 2024, nouvelle borne `observed_to = 2025-01-01`, `is_latest_observed = false`, et égalité de toutes les autres colonnes. Une fermeture 2025→2026 ou une modification de libellé/territoire/hash est refusée.

La montée de version 014→018 est testée sur une base dédiée déjà alimentée : un fait MDF, son staging, son journal RECONCILED, sa couverture et sa référence sont créés sous 014 ; les migrations 015–018 sont ensuite appliquées et la visibilité du fait est contrôlée. La recette multi-connexion est séparée et attend l'observation de la seconde session en attente du verrou advisory avant de libérer la première.
