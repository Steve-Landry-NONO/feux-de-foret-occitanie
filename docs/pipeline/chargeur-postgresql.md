# Chargeur PostgreSQL du Staging météo — implémentation et résultats

**Tickets :** #38, #39, #16 · **Date :** 02/12/2026 · **Auteur :** Stéphane DOMI, référent pipeline · **À valider avec :** Ludovic (migrations, journal, fonctions), Chantal (portes, recette), coordination (arbitrage du 02/12 sur #39) · **Statut :** implémenté et testé sur fixtures et sur les 3 archives MDF réelles, en base **locale jetable** ; aucun chargement dans une base partagée.

**Assistance :** rédigé avec Claude Code (Anthropic) à la demande du référent, qui doit relire et s'approprier le contenu.

Ce document **remplace** les sections du [contrat de chargement proposé](contrat-chargement-postgresql.md) qui définissaient un journal `infra.chargement` et des tables propres : le chargeur utilise **sans les modifier** les migrations 001 à 014 de la PR #44 (`infra.load_journal`, `infra.begin_load`, `infra.finish_load`, `infra.record_load_failure`, `dw.ensure_date_range`, `stg.mdf_prevision`, `dw.f_prevision_danger`, `dw.f_source_coverage`, `dw.dim_extraction_reference`). Aucun DDL n'est ajouté.

## 1. Commandes

```sh
# 1. Staging météo (consolider_meteo.py), avec le manifeste de collecte pour source_year
python scripts/consolider_meteo.py data/raw/meteo_des_forets/<sha256>/mdf_2025.csv.gz [...] \
  --zone-brute data/raw --manifeste datasets/public/meteo_des_forets/manifest.json \
  --sortie data/processed/meteo

# 2. Chargement (DATABASE_URL en variable d'environnement, jamais en argument)
DATABASE_URL=postgresql://... python scripts/charger_postgresql.py data/processed/meteo \
  --referentiel-departements referentiel_departements.json [--promouvoir]

# Tests : sans base (toujours) puis avec base jetable et migrations de la PR #44
python -m unittest discover -s tests
FEUX_TEST_DATABASE_URL=postgresql://postgres:***@127.0.0.1:5432/postgres \
FEUX_MIGRATIONS_DIR=database/migrations python -m unittest tests.test_charger_postgresql
```

Dépendance : `psycopg2` (Python 3.14 local : 2.9.11), nécessaire seulement au chargement et aux tests d'intégration ; sans elle ou sans base, ces derniers sont **ignorés et signalés comme ignorés**, pas comptés comme réussis.

## 2. Ce que fait le chargeur, dans l'ordre

1. **Vérification du lot** (avant toute connexion) : SHA-256 du CSV égal à celui du manifeste ; colonnes exactes ; pour chaque ligne, `source_year` à 4 chiffres et égal à celui du manifeste, archive présente dans les entrées, date de collecte présente (`extracted_at`), payload canonique et son SHA-256 recalculés, validité = référence + 1 ou + 2 jours, niveau de 1 à 4, clé unique. Une seule anomalie refuse tout le lot.
2. **Filtre explicite** sur les 13 départements d'Occitanie ; le nombre de lignes hors périmètre est compté et rapporté (le Staging reste national). Une archive sans aucune ligne dans le périmètre est ignorée.
3. **Par archive source (= une extraction)** :
   - *Transaction d'identité* : `dw.dim_source` (`MDF_ARCHIVES_OCCITANIE`), référentiel départemental fourni (si présent), `dw.dim_extraction` identifiée par `(source, source_year, scope_hash, file_sha256)`. `extracted_at` = date de collecte du manifeste, jamais la date de relance. `completeness_status` = `complete` seulement si les 13 départements sont présents avec exactement les mêmes dates de référence, sinon `partial`. `tls_status` = `unknown` (le manifeste de collecte n'en dit rien). `scope_hash` = SHA-256 d'un JSON canonique versionné (source, 13 départements triés, filtres, définition de couverture), l'année étant séparée.
   - *Transaction de données* : verrou transactionnel sur l'identité ; `infra.begin_load` ; `dw.ensure_date_range` sur les bornes réelles ; insertion dans `stg.mdf_prevision` ; **recomparaison complète du contenu** (aucune différence ne peut être masquée par `ON CONFLICT DO NOTHING`) ; résolution de la version départementale valable à la date du fait ; insertion dans `dw.f_prevision_danger` ; recomparaison staging/faits ; déclaration de couverture ; `infra.finish_load` (réconciliation : attendues = staging = insérées + identiques, zéro conflit) ; si `--promouvoir` et archive complète, sélection de l'extraction de référence **dans la même transaction**.
   - *Échec* : rollback de la transaction de données, puis `infra.record_load_failure` dans une transaction **séparée** (c'est pourquoi l'identité d'extraction est validée avant).
4. **Statuts par archive** : `CHARGE`, `DEJA_CHARGE` (journal `RECONCILED` de même SHA : aucune écriture), `IGNORE`, `ECHEC` (avec code : `LOT_STAGING_INVALIDE`, `QUARANTAINE_TERRITORIALE`, `CONFLIT_DE_CONTENU`, `RECONCILIATION_REFUSEE`, ou erreur SQL). Code de sortie 1 si au moins une archive échoue.

## 3. Choix de conception à confirmer

| # | Choix | Raison | À confirmer par |
|---|---|---|---|
| 1 | Unité de lot = **une archive source** (une extraction, une transaction de données) | Les archives annuelles sont indépendantes ; un échec 2024 ne doit pas annuler 2025 | Ludovic, Steve |
| 2 | `output_sha256` du journal = SHA-256 de la **tranche de l'archive dans le périmètre** (CSV resérialisé), et non du CSV entier | Ajouter une archive au CSV consolidé changerait le SHA global et ferait échouer à tort `begin_load` pour les archives déjà chargées (testé : tranche stable). Le SHA du CSV entier reste dans `dim_extraction.metadata` | Ludovic |
| 3 | Promotion **seulement avec `--promouvoir`**, jamais par défaut | La sélection de référence suit une validation humaine, après réconciliation | Steve, Chantal |
| 4 | Le chargeur **n'invente aucune validité départementale** : il lit un référentiel avec preuve (`validity_evidence` ≠ `unverified`, `validity_source` renseignée) ; sans lui, tout fait reste en quarantaine | Règle de la migration 014 : un snapshot COG 2025 ne prouve pas 2024 | Ludovic, Steve |
| 5 | Période de couverture = suites continues de dates de référence, exprimées en dates de validité `[première + 1, dernière + 3[` | J+2 est absent le premier jour, J+1 le dernier ; hors période : non couvert (absence, jamais zéro) | Ludovic, Chantal |
| 6 | `payload_sha256` calculé **par le Staging** (`payload_canonique`) et revérifié par le chargeur ; le payload contient les colonnes d'origine, `fichier_source` et `sha256_source` | Fonction unique, testée | Ludovic |
| 7 | `source_reference_at` = `horodatage_reference_utc`, étiqueté « horodatage archive », pas heure de production confirmée | MDF-10 non confirmé | Chantal |

## 4. Résultats (commandes et chiffres, 02/12/2026)

### 4.1 Tests

- `python -m unittest discover -s tests` sans base : **177 tests, OK, 16 ignorés** (intégration).
- Avec PostgreSQL 16 jetable (image `postgres:16-alpine`, conteneur local, migrations 001 à 014 de la PR #44 au commit `959db40`) : `python -m unittest tests.test_charger_postgresql` : **29 tests, OK**.
- CI GitHub : **non encore vérifiée** pour ces commits.

### 4.2 Test conjoint sur fixtures (mission 3)

| Scénario | Résultat constaté |
|---|---|
| Une ligne source (31, 2025-06-03) | 2 lignes `stg.mdf_prevision` (J+1 et J+2, même `source_row_number` = 2, même `payload_sha256`) et 2 faits `dw.f_prevision_danger` (niveaux 2 et 3) |
| Filtre 13 départements | 52 lignes chargées, 4 lignes (dép. 01) comptées hors périmètre, aucune en base |
| Journal | 1 ligne `RECONCILED` : attendues 52, staging 52, insérées 52, identiques 0, conflits 0 |
| Extraction | `extracted_at` = collecte du manifeste (2026-11-19T11:03:18Z), pas la relance ; `complete` ; SHA-256 source identique à celui de l'archive |
| Relance identique | `DEJA_CHARGE`, comptes et journal strictement inchangés |
| Même archive, un niveau livré différemment | `ECHEC`, `Conflit de contenu`, comptes inchangés, le fait existant n'est pas modifié |
| Ligne préexistante au contenu différent dans `stg` (sans journal) | `ECHEC` ; `ON CONFLICT DO NOTHING` ne masque rien |
| Panne en cours de chargement | rollback (0 ligne `stg`, 0 fait, 0 référence), journal `FAILED` `RECONCILIATION_REFUSEE` ; la reprise aboutit sur la même extraction |
| Panne avant promotion d'une 2e livraison de la même année | référence **inchangée**, aucun fait de la 2e extraction |
| Validité départementale non prouvée (version valable seulement dès 2025-06-05) | `QUARANTAINE_TERRITORIALE`, aucun fait |
| Sans référentiel | `QUARANTAINE_TERRITORIALE` : aucune validité inventée |
| Archive partielle (12 départements sur 13) | chargée, `partial`, **jamais promue** |

### 4.3 Données réelles (3 archives MDF, Licence Ouverte, base locale jetable)

Staging : 71 232 lignes nationales, 96 départements, relance `INCHANGE`. Pour chaque archive : 3 120 lignes (2024 et 2025) et 3 406 (2026) dans le périmètre, 19 920, 19 920 et 21 746 hors périmètre.

Référentiel d'**essai**, construit à partir de `occitanie_departements_2025.csv` (SHA-256 cité dans la preuve), `valid_from` = 2025-01-01, preuve `official_reference` : c'est tout ce que ce snapshot étaye.

| Archive | Résultat |
|---|---|
| 2024 | `ECHEC` `QUARANTAINE_TERRITORIALE` : les faits du 2024-06-04 au 2024-10-02 précèdent la première validité prouvée (2025-01-01) ; journal `FAILED` ; aucune ligne en base |
| 2025 | `CHARGE` : 3 120 lignes `stg` et 3 120 faits, journal `RECONCILED`, extraction `complete`, promue |
| 2026 | `CHARGE` : 3 406 lignes, journal `RECONCILED`, `complete`, promue |
| Rejeu | 2025 et 2026 `DEJA_CHARGE` (0 insérée), 2024 `ECHEC` à l'identique ; comptes inchangés |

Contrôles SQL : `dim_date` du 2025-06-03 au 2026-10-07 (255 jours : les périodes hors saison ne sont pas comblées) ; couverture du 31 en 2025 : `[2025-06-04, 2025-10-03[` ; une ligne source réelle (n° 33, 31) donne J+1 (2025-06-04, niveau 1) et J+2 (2025-06-05, niveau 1).

## 5. Blocages et décisions ouvertes

1. **Validité départementale avant 2025** : sans preuve officielle d'existence continue des 13 départements en 2024, l'archive 2024 reste en quarantaine. À trancher par Ludovic et la coordination : source de preuve acceptée (par exemple un mouvement ou un référentiel officiel daté) ; le chargeur la consomme déjà via `--referentiel-departements`. **Le référentiel d'essai n'est pas à verser dans une base partagée.**
2. **MDF-10** : la date de référence reste une hypothèse ; aucun résultat KPI définitif ne doit en dépendre.
3. **COG** : chargeur écrit (voir § 6) ; il dépend du Staging COG (PR #49) et reste à valider avec Ludovic.
4. **CI** : les tests d'intégration ne tournent pas dans la CI actuelle (pas de service PostgreSQL ni de `psycopg2`). Ils peuvent rejoindre le workflow PostgreSQL de la PR #44 (migrations déjà appliquées) ; modification du workflow à décider avec Ludovic.
5. **Concurrence** : verrou transactionnel testé séquentiellement seulement, pas par deux processus simultanés.
6. **Pas de chargement dans une base partagée** : tous les résultats ci-dessus viennent d'une base locale jetable, supprimée après essai.

## 6. Chargeur COG (`scripts/charger_cog_postgresql.py`)

```sh
python scripts/consolider_cog.py datasets/public/insee_cog_2025/manifest.json --zone-brute data/raw --sortie data/processed/insee_cog
DATABASE_URL=postgresql://... python scripts/charger_cog_postgresql.py data/processed/insee_cog
```

Aucun DDL : migrations 011 et 013 de la PR #44. **Le lot est l'unité** : les cinq sorties du manifeste sont enregistrées (`infra.register_lot_artifact`, SHA-256 identique au manifeste), `infra.finish_lot` les déclare conformes, puis `dw.apply_commune_snapshot` (2024 puis 2025) et `dw.apply_commune_movements` s'appliquent dans **une seule transaction**, chaque cible est réconciliée (`infra.finish_load`) et `infra.mark_lot_applied` clôt le lot. Une erreur sur une cible annule les trois ; l'échec est journalisé ensuite (`infra.record_load_failure`) dans une transaction séparée, d'où l'identité d'extraction validée avant. Les artefacts départements et écarts sont contrôlés (SHA, effectifs) mais **hors DW** (arbitrage de la PR #44).

| Choix | Détail | À confirmer |
|---|---|---|
| Identité des 3 extractions | `COG_INSEE_OCCITANIE_COMMUNES` 2024 et 2025, `COG_INSEE_OCCITANIE_MOUVEMENTS` 2025 ; `file_sha256` = SHA-256 du CSV source de Maeva ; `scope_hash` canonique par source ; `extracted_at` = `date_collecte_utc` du manifeste ; `tls_status` = `unknown` | Ludovic |
| Lot | `source_code` = `COG_INSEE_OCCITANIE`, `manifest_sha256` = SHA-256 du manifeste de Maeva (déclaré, non promu), `expected_artifacts` = les cinq SHA du manifeste | Ludovic |
| Complétude | les trois extractions sont déclarées `complete` parce que le Staging a vérifié : 13 départements par millésime, effectifs égaux au manifeste, écarts égaux à leur recalcul. La complétude des mouvements est celle de la règle de sélection de la collecte (non revérifiée contre l'INSEE) | Maeva, Chantal |
| Lot déjà appliqué | aucune écriture, mais contenu recomparé au staging en base : une différence bloque (`CONFLIT_DE_CONTENU`) | Ludovic |
| Millésimes | uniquement 2024 puis 2025 (contraintes de la migration 011) ; tout autre lot est refusé | Ludovic |
| Validité métier | aucune : `snapshot_only`, `business_valid_from/to` NULL ; `observed_to` du snapshot 2024 = 2025-01-01 posé par la fonction de Ludovic | Ludovic |

Tests : `tests/test_charger_cog_postgresql.py`, 18 tests (8 sans base, 10 d'intégration), tous OK sur PostgreSQL 16 jetable (migrations 001 à 014, commit `959db40`) : lot appliqué en une transaction (29 communes, 4 mouvements, 3 extractions, 5 artefacts, 3 journaux `RECONCILED`), artefacts départements et écarts enregistrés sans cible, codes texte et périodes d'observation, rejeu `DEJA_APPLIQUE` sans écriture, contenu modifié sous un lot appliqué bloqué, **erreur après le snapshot 2024 : tout annulé** (0 ligne `stg`/`dw`, 0 lot, 3 journaux `FAILED`) puis reprise aboutie, application hors lot refusée par la base.

**Lot réel** (PR #30, collecte du 27/11/2026, base locale jetable supprimée) : `dw.dim_commune` 4 453 (2024) et 4 446 (2025), 4 446 `is_latest_observed`, snapshot 2024 clos au 2025-01-01 ; 26 mouvements du 2024-03-04 au 2025-01-01 (14 extrémités `COM`, 12 `COMD`) ; 15 écarts enregistrés ; journaux `RECONCILED` ×3 sans conflit ; lot `APPLIED` ; rejeu `DEJA_APPLIQUE`. La commune disparue `09287` reste dans le snapshot 2024 (observée jusqu'au 2025-01-01) et n'existe pas en 2025.

**Limites** : mouvements non recoupés avec les écarts ; raccords annuel et à date non matérialisés (le chargement ne fait que conserver les relations et leur date d'effet) ; tests d'intégration hors CI actuelle ; verrou testé séquentiellement ; base locale jetable uniquement.
