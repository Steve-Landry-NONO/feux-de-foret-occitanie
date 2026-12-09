# Chargeur PostgreSQL du Staging météo — implémentation et résultats

**Tickets :** #38, #39, #16 · **Dates :** 02/12/2026, mise à jour du 08/12/2026 (ETL-FINAL-02, § 7) · **Auteur :** Stéphane DOMI, référent pipeline · **À valider avec :** Ludovic (migrations, journal, fonctions), Chantal (portes, recette), coordination (arbitrage du 02/12 sur #39) · **Statut :** implémenté et testé sur fixtures et sur les 3 archives MDF réelles, en base **locale jetable** ; aucun chargement dans une base partagée.

**Assistance :** rédigé avec Claude Code (Anthropic) à la demande du référent, qui doit relire et s'approprier le contenu.

Ce document **remplace** les sections du [contrat de chargement proposé](contrat-chargement-postgresql.md) qui définissaient un journal `infra.chargement` et des tables propres : le chargeur utilise **sans les modifier** les migrations 001 à 018 de la PR #44 (`infra.load_journal`, `infra.begin_load`, `infra.finish_load`, `infra.record_load_failure`, `dw.ensure_date_range`, `stg.mdf_prevision`, `dw.f_prevision_danger`, `dw.f_source_coverage`, `dw.dim_extraction_reference`). Aucun DDL n'est ajouté.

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
4. **Statuts par archive** : `CHARGE`, `DEJA_CHARGE` (journal `RECONCILED` de même SHA : aucune écriture, mais staging, faits, rattachement départemental et couverture sont relus en base ; toute dérive donne `CONFLIT_DE_CONTENU`), `IGNORE`, `ECHEC` (avec code : `LOT_STAGING_INVALIDE`, `QUARANTAINE_TERRITORIALE`, `CONFLIT_DE_CONTENU`, `RECONCILIATION_REFUSEE`, ou erreur SQL). Code de sortie 1 si au moins une archive échoue.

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

## 4. Résultats historiques (commandes et chiffres, 02/12/2026, migrations 001 à 014)

Ces chiffres sont conservés comme historique ; l'état courant est au § 7.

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

1. **Validité départementale avant 2025** : levée pour le chargement météo par le référentiel de la PR #52 (`datasets/public/validite_departements_mdf/`). Ses bornes sont des **fenêtres techniques MDF**, pas une validité juridique générale : ne pas les réutiliser pour BDIFF (remarque de Ludovic sur #50).
2. **MDF-10** : la date de référence reste une hypothèse ; aucun résultat KPI définitif ne doit en dépendre.
3. **COG** : adapté au contrat des migrations 015 à 018 (§ 6) ; revue de Ludovic et recette de Chantal attendues.
4. **CI** : workflow `.github/workflows/chargeurs-postgresql.yml` ajouté (§ 7). Son résultat sur GitHub n'est connu qu'après publication.
5. **Concurrence** : le verrou des chargeurs n'est testé que séquentiellement ; la concurrence des promotions est testée côté entrepôt (PR #44).
6. **Remplacement d'un lot COG** : non prévu par le contrat SQL (`dim_commune` unique par millésime et code, contenu scellé après réconciliation). Le chargeur refuse tout second lot et conserve le premier. Une correction de l'INSEE demanderait une évolution du modèle (Ludovic).
7. **Pas de chargement dans une base partagée** : tous les résultats viennent de bases locales jetables.

## 6. Chargeur COG (`scripts/charger_cog_postgresql.py`)

```sh
python scripts/consolider_cog.py datasets/public/insee_cog_2025/manifest.json --zone-brute data/raw --sortie data/processed/insee_cog
DATABASE_URL=postgresql://... python scripts/charger_cog_postgresql.py data/processed/insee_cog
```

Aucun DDL : migrations 011, 013 et 015 à 018 de la PR #44. **Le lot est l'unité** et chacune de ses cinq sorties a une extraction, une cible et un journal réconcilié (`infra.cog_artifact_contract`) :

| Artefact | Source d'extraction | Cible du journal | Lignes attendues au journal |
|---|---|---|---|
| communes 2024 et 2025 | `COG_INSEE_OCCITANIE_COMMUNES` | `dw.dim_commune` | effectif du fichier |
| mouvements | `COG_INSEE_OCCITANIE_MOUVEMENTS` | `dw.ref_commune_movement` | effectif du fichier |
| départements 2025 | `COG_INSEE_OCCITANIE_DEPARTEMENTS` | `infra.cog_artifact_validation` | 1 attestation |
| écarts 2024-2025 | `COG_INSEE_OCCITANIE_ECARTS` | `infra.cog_artifact_validation` | 1 attestation |

Une **attestation** n'est pas un chargement dimensionnel : elle conserve le SHA-256 du fichier et du manifeste, l'effectif source et la preuve de contrôle. Départements : 13 codes, région 76, millésime 2025, empreinte des lignes. Écarts : effectifs par statut recalculés depuis les deux millésimes (l'égalité exacte des lignes est vérifiée au Staging). Tout est écrit dans **une seule transaction** ; une erreur sur l'une des cinq cibles annule tout, puis les cinq échecs sont journalisés à part.

| Choix | Détail | À confirmer |
|---|---|---|
| Identité des 5 extractions | voir le tableau ci-dessus ; `file_sha256` = SHA-256 du CSV source de Maeva ; `scope_hash` canonique par source ; `extracted_at` = `date_collecte_utc` du manifeste ; `tls_status` = `unknown` | Ludovic |
| Lot | `source_code` = `COG_INSEE_OCCITANIE`, `manifest_sha256` = SHA-256 du manifeste de Maeva (déclaré, non promu), `expected_artifacts` = les cinq SHA du manifeste | Ludovic |
| Complétude | les cinq extractions sont déclarées `complete` parce que le Staging a vérifié : 13 départements par millésime, effectifs égaux au manifeste, écarts égaux à leur recalcul. La complétude des mouvements est celle de la règle de sélection de la collecte (non revérifiée contre l'INSEE) | Maeva, Chantal |
| Lot déjà appliqué | aucune écriture, mais artefacts, journaux, staging, **DW** (dont périodes d'observation) et attestations sont recomparés au lot : toute dérive bloque (`CONFLIT_DE_CONTENU`) | Ludovic |
| Second lot (autre manifeste) | refusé, dernier lot valide conservé | Ludovic, Steve |
| Millésimes | uniquement 2024 puis 2025 (contraintes de la migration 011) ; tout autre lot est refusé | Ludovic |
| Validité métier | aucune : `snapshot_only`, `business_valid_from/to` NULL ; `observed_to` du snapshot 2024 = 2025-01-01 posé par la fonction de Ludovic | Ludovic |

**Limites** : mouvements non recoupés avec les écarts ; raccords annuel et à date non matérialisés (le chargement ne fait que conserver les relations et leur date d'effet) ; base locale jetable uniquement.

## 7. Convergence ETL-FINAL-02 (08/12/2026)

Révisions : migrations de la PR #44 au commit `9fb44c8` (001 à 018) ; archives météo de la PR #46 au commit `43ddf50` ; COG et référentiel départemental (#52) de `main` (`828f68c`). PostgreSQL 16 jetable.

```sh
# Tests, avec les migrations de l'entrepôt
FEUX_TEST_DATABASE_URL=postgresql://... FEUX_MIGRATIONS_DIR=<migrations> python -m unittest discover -s tests
# Chargement complet et rejeu, sur une base vide déjà migrée
DATABASE_URL=postgresql://... python scripts/recette/chargement_complet.py --mdf <archives MDF> --travail <dossier vide>
```

| Critère | Résultat sur données réelles |
|---|---|
| Prévisions météo | 9 646 (3 120, 3 120, 3 406), trois extractions promues |
| Versions communales | 4 453 (2024) et 4 446 (2025) |
| Relations de mouvement | 26 |
| Lot COG | `APPLIED`, 2 attestations |
| Journaux | 8 `RECONCILED` (3 météo, 5 COG) |
| Rejeu | `DEJA_APPLIQUE` et `DEJA_CHARGE` ×3 ; empreinte de 14 tables identique avant et après |

Tests : Linux et Python 3.12 (conteneur local), **292 tests, OK, aucun ignoré**. Windows et Python 3.14 (poste du référent) : un échec connu, `test_date_mouvement_invalide` (lot qualité, présent aussi sur `main` seul) : Python 3.14 a changé le message d'une date invalide. La CI en 3.12 n'est pas concernée.

Cas couverts : dérive du DW détectée au rejeu (commune, période d'observation, mouvement, attestation, journal ; niveau, fait, rattachement, couverture météo), rollback après panne sur la dernière attestation, second lot COG ou fichier corrigé refusé avec conservation du lot appliqué, conflit de contenu météo.

La CI (`chargeurs-postgresql.yml`) exécute ces deux commandes et échoue si un test est ignoré. Tant que `database/migrations` et les archives ne sont pas dans la branche testée, elle les prend aux révisions figées ci-dessus : **après une évolution de #44 ou #46, il faut mettre ces SHA à jour**.

## 8. Compatibilité avec la migration 019 (ETL-ACCEL-02, 08/12/2026)

Chargeurs au commit `68afdd0`, **sans modification de code** ; migrations au commit `5fe135e` (PR #62). La 019 est le seul changement SQL depuis `9fb44c8`. La révision figée de la CI reste `9fb44c8` : elle sera avancée au SHA de l'entrepôt qui corrigera le contrôle 019-05 (journal `FAILED` accepté avec un code d'erreur vide à sa création). Les chargeurs n'envoient pas de code vide.

| Contrôle (base locale jetable, données réelles) | Résultat |
|---|---|
| Suite complète, Linux et Python 3.12 | 292 tests, OK, aucun ignoré |
| Chargement conjoint et rejeu | mêmes comptes qu'au §7, rejeu sans écriture |
| Deux pannes successives après écriture de la première cible COG, puis reprise | rollback complet, 5 journaux `FAILED` puis `RECONCILED`, lot `APPLIED` |
| Deux pannes successives sur l'archive météo 2026, puis reprise | 2024 et 2025 conservées, aucun fait 2026 partiel, puis 3 références |
| Base alimentée en 001–018, puis 019, puis rejeu | contenu inchangé, `DEJA_APPLIQUE` et `DEJA_CHARGE` ×3 |
| `record_load_failure` sur un journal `RECONCILED` | accepté sans effet |
| 15 modifications ou suppressions directes après réconciliation (données, journaux, lot, extractions) | toutes refusées (`23514`) |

La 019 ferme l'écart constaté sur 001–018 : repasser un journal à `FAILED` permettait de modifier les données réconciliées.

**Intégration.** Assemblage simulé de `main` (`828f68c`), #46, #43, #49, #50 par commits de fusion, puis de l'entrepôt `5fe135e` : aucun conflit, 296 tests sans test ignoré, chargement conjoint conforme. En fusions « squash » successives, #49 puis #50 entrent en conflit sur `docs/pipeline/`. Le test de concurrence de l'entrepôt étant ignoré sans `DATABASE_URL`, la CI des chargeurs lui fournit désormais une base migrée dédiée.

**Réserves.** La reprise d'un lot COG resté `FAILED` en base n'est pas exercée : le chargeur annule le lot avec la transaction et ne journalise que les échecs par cible. Concurrence entre deux chargeurs non testée. Les protections ne valent pas contre le propriétaire ou un superutilisateur de la base (réserve de la PR #62).
