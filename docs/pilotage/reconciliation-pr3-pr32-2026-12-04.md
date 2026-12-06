# PIL-FINAL-01 — Réconciliation historique #3 et #32 (04/12/2026)

Instantané main `3bf1a7e5cdded0be0d9e97790f753fe5701caafb`, PR #3 `51804267f2e44257da5da9050672d56b84b86705`. Revue de coordination assistée par ChatGPT. Inventaire de **71 fichiers du diff GitHub actuel** (distinct des 71 chemins de l'inventaire historique #45). Classification de pilotage, pas une validation ligne par ligne ni une preuve de reprise exhaustive du contenu. Aucun fichier de données historique n'est copié dans ce lot.

## PR #32

Fermée administrativement sans fusion le 04/12 : les trois blobs sont déjà présents dans main via #33 sous `modules/definition-de-kpi/atelier-01/`. PDF 56ec4a1bdf612bd2299066e5bd231da0159617a3, notebook d88e285a023ca79574aaff46bf65ff356e2af93a, rapport ae3f38f7449aa60dbb747c23770600ff13785e3a. [Preuve de clôture](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/32#issuecomment-7405642500). Branche conservée ; dépendances et remise enseignant restent non qualifiées.

## PR #3 — inventaire

| Chemin | Blob historique | Blob main | Disposition proposée | Suite |
|---|---|---|---|---|
| `.github/workflows/calculer-kpi-q2-q3.yml` | `93921eca4b922325573ad65d00b81243999f6484` | Absent | ARCHIVE | Ne pas réactiver les anciens workflows ; #34/#36 |
| `.github/workflows/collecte-insee.yml` | `537430e890cc95b7e81127074cf9d392df441455` | Absent | ARCHIVE | Ne pas réactiver les anciens workflows ; #34/#36 |
| `.github/workflows/collecte-mdf.yml` | `f51f6b10043578fc3a716da805741f439cddbd05` | Absent | ARCHIVE | Ne pas réactiver les anciens workflows ; #34/#36 |
| `.github/workflows/controle-dashboard.yml` | `1836582b76648c7742e085cf15bd849d865577d0` | Absent | ARCHIVE | Ne pas réactiver les anciens workflows ; #34/#36 |
| `.github/workflows/inspecter-bdiff.yml` | `b0b2ad530d031c9d0b3127b0e634f7d9e879a2de` | Absent | ARCHIVE | Ne pas réactiver les anciens workflows ; #34/#36 |
| `.github/workflows/profilage-bdiff-officiel.yml` | `b32d3972f11fd8bb28184ddfd8200c7138bbb285` | Absent | ARCHIVE | Ne pas réactiver les anciens workflows ; #34/#36 |
| `.github/workflows/profilage-feux.yml` | `6b3aec4b8de0190766fe709570c9a2a4a2df86ef` | Absent | ARCHIVE | Ne pas réactiver les anciens workflows ; #34/#36 |
| `.github/workflows/synchroniser-main.yml` | `39ffce9c0fff2da36045a596f3789328e4ec5a9f` | Absent | ARCHIVE | Ne pas réactiver les anciens workflows ; #34/#36 |
| `.github/workflows/telecharger-bdiff-officiel.yml` | `1bc70976fb35848b8ca6f96c7143096bcab67c8c` | Absent | ARCHIVE | Ne pas réactiver les anciens workflows ; #34/#36 |
| `.github/workflows/validation-echances-mdf.yml` | `6ee7793a0fb23f7fcd5dcb1a0dc971c5cd86950b` | Absent | ARCHIVE | Ne pas réactiver les anciens workflows ; #34/#36 |
| `.gitignore` | `383a4ef00ca46200e16f02fb4fe63339017bb197` | `6ff7378f20ee9570a320cf59ae0fe9c5b100e722` | RECONCILIER | Ne pas écraser main ; comparer contenu utile, #54/#37 |
| `README.md` | `e3355da3b2c5c95632122ff830989cc52e049ddf` | `6be7edc8c92e7715e0bfefa1d07d9778fa9b71d7` | RECONCILIER | Ne pas écraser main ; comparer contenu utile, #54/#37 |
| `dashboard/README.md` | `b18729cacba2a0bf768d8b84a578d08ee8c39de9` | Absent | A_QUALIFIER | #10 ; remplacer les données non autorisées, recette navigateur |
| `dashboard/index.html` | `6025af3b59d6ca89db2e3bb097a4babc1859c582` | Absent | A_QUALIFIER | #10 ; remplacer les données non autorisées, recette navigateur |
| `datasets/public/bdiff_officiel/bdiff_occitanie_2024.zip` | `9a4cd38ac3fc0d5818db884a7933385c716dc90e` | Absent | RESERVE | Droits/TLS #5 ; hors main |
| `datasets/public/bdiff_officiel/bdiff_occitanie_2025.zip` | `83907da6d2d24056e49f0bd7a20f133770924d7e` | Absent | RESERVE | Droits/TLS #5 ; hors main |
| `datasets/public/bdiff_officiel/manifest.json` | `31eadf2b20ea4c375a6523af5047d37ec7e1b519` | Absent | RESERVE | Droits/TLS #5 ; hors main |
| `datasets/public/meteo_des_forets/README.md` | `7aa6c7b5fe629ce73a6ec046a6b313a51c581234` | Absent | CANDIDAT | #46 ; attribution puis revue |
| `datasets/public/meteo_des_forets/manifest.json` | `d27b2ca388421077ddf613adbf47e2a782ba76a0` | Absent | CANDIDAT | #46 ; attribution puis revue |
| `datasets/public/meteo_des_forets/mdf_2024.csv.gz` | `c65cece5cc10d763aabfa4f6a148cfc6d4395f42` | Absent | CANDIDAT | #46 ; attribution puis revue |
| `datasets/public/meteo_des_forets/mdf_2025.csv.gz` | `7d688f8f6c5991ea3006a34ddd97a469afad9b45` | Absent | CANDIDAT | #46 ; attribution puis revue |
| `datasets/public/meteo_des_forets/mdf_2026.csv.gz` | `7e5ef485566d5e2be8f695bc1025a2e59f4938d7` | Absent | CANDIDAT | #46 ; attribution puis revue |
| `docs/analyse/revue-ludovic-kpi-cohortes.md` | `6a47066068c7a530ba872db4b61729e387840154` | Absent | A_QUALIFIER | Relecture documentaire, sources et réserves avant reprise |
| `docs/architecture/vision-technique-et-experimentations.md` | `26f4d469f51307e3f2bf29f7559d01aefe08dbf6` | Absent | A_QUALIFIER | Relecture documentaire, sources et réserves avant reprise |
| `docs/decisions/journal.md` | `aea6f5d2adba75ed04bdefa5126b9fdb136c4d75` | `9c83c8f74b4108cde084b799d6de6b5787f0a690` | RECONCILIER | Ne pas écraser main ; comparer contenu utile, #54/#37 |
| `docs/modelisation/modele-decisionnel-v1-ludovic.md` | `16bbf87b85a689a9c415a7a99291348855985629` | Absent | CANDIDAT | #51 ; proposition historique |
| `docs/modelisation/modeles-de-donnees-v0.md` | `7700e16e550afbec61f8f0c838434ee98696b4c6` | Absent | A_QUALIFIER | Relecture documentaire, sources et réserves avant reprise |
| `docs/resultats/audit_kpi_q2_q3.md` | `c7777e69c9666fa61788faf1286d4fcd1dca7e3a` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/danger_j1_haute_garonne.svg` | `266377fc9859ae232e05e35726997555615b7403` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/diagnostic_collecte_bdiff.md` | `fad50071b06f2a6f2ea000c938e24937037afa18` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/diagnostic_export_bdiff.md` | `fbdbda381742bf6adc873c0d0573c6e8a36321a3` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/diagnostic_insee_v0.md` | `b319bf48cc2221f912e98196ae06f141ecb6eff9` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/intersection_j1_j2_feux.csv` | `f57f281692ebef9c4e2693db32c3aac781937f95` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/intersection_j1_j2_feux.md` | `7bdf9ff72cd3fcdb65972ed278470da7ef3daae5` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/jours_feu_et_31.csv` | `507830c0ec4a63e587a39765b02dc87116ca2510` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/kpi_scenarios_q2_q3.csv` | `53b669018a5ee9c5737a3a53449c602982046b13` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/kpi_scenarios_q2_q3.md` | `e27c615393475b63a1341cbbd640b29ea82e655b` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/kpi_scenarios_q2_q3_manifest.json` | `9be54d1c77374fbe0b9f07545d22553f0a20bcee` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/profilage_bdiff_officiel_v1.json` | `f8340b7a3456399b5cbd2dc65ced8edb8ec1456c` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/profilage_bdiff_officiel_v1.md` | `3cb85fa54229dbc298985499be812e980ccb9de2` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/profilage_sources_v1.json` | `6edef73160a655a992528927a975af5086dbefae` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/profilage_sources_v1.md` | `5555a393d4e750a5ea503482b606cbad58e52cc9` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/validation_j1_j2_v1.json` | `3b7f87ccc0d8a4ea3a60e14d66faf32aca091c62` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/resultats/validation_j1_j2_v1.md` | `e6afec4f6b1a5cd32671bdb113d7ba23019d896b` | Absent | ARCHIVE_PREUVES | Historique exploratoire ; droits et reproductibilité avant reprise |
| `docs/sources/catalogue-collecte-v0.md` | `ff7f46e7b10068478ea76593fff1787fc2ab27da` | Absent | A_QUALIFIER | Relecture documentaire, sources et réserves avant reprise |
| `docs/sources/fiches/bdiff_officiel_2024_2025.md` | `f281c5ec6bcef7d2068ce129825ebb770b98e7aa` | Absent | A_QUALIFIER | Relecture documentaire, sources et réserves avant reprise |
| `docs/sources/fiches/incendies_arcgis_derive_bdiff.md` | `9a7bae8d0c1b9b5e5a22b73e4f8babbdfa101e22` | Absent | A_QUALIFIER | Relecture documentaire, sources et réserves avant reprise |
| `docs/sources/fiches/meteo_des_forets_2024_2026.md` | `b1dfd9457605ab65c5e2eab27846674255429d58` | Absent | CANDIDAT | #46 ; attribution puis revue |
| `docs/suivi/actions-faisabilite.md` | `a567db767ceba49fed53dc3a719165b997ab6974` | `2a59598f01fac5c0b4e035ddcabe5047ce7b47e6` | RECONCILIER | Ne pas écraser main ; comparer contenu utile, #54/#37 |
| `notebooks/01_exploration_bdiff.ipynb` | `924081e8e9b905c80e65e501d840df085881c947` | Absent | ARCHIVE | Exploration historique, dépendances non intégrées |
| `notebooks/02_exploration_meteo.ipynb` | `39a33e08d72688ef455b74fe9fb7260b8ca6b183` | Absent | ARCHIVE | Exploration historique, dépendances non intégrées |
| `notebooks/03_jointures_et_compatibilite.ipynb` | `fb4b3ae82671ec880fbf1416267d2bb5438111f7` | Absent | ARCHIVE | Exploration historique, dépendances non intégrées |
| `notebooks/04_exploration_territoires.ipynb` | `77d3066d71025aadd60f532f6b57e050ac5ae5f7` | Absent | ARCHIVE | Exploration historique, dépendances non intégrées |
| `notebooks/05_faisabilite_sdis.ipynb` | `e3810103a28af598a9c5aa309c27588fb01297c9` | Absent | ARCHIVE | Exploration historique, dépendances non intégrées |
| `notebooks/README.md` | `c9eae3ef0a7ab372aeda16e8235a626bbdb6796f` | Absent | ARCHIVE | Exploration historique, dépendances non intégrées |
| `scripts/auditer_intersection_j1_j2.py` | `60fc7cb5d568c3b904bd9658a060e227a5d8c7ec` | Absent | A_QUALIFIER | Comparer utilité aux chargeurs/contrôles actuels ; pas de reprise automatique |
| `scripts/calculer_scenarios_q2_q3.py` | `62c6f655bbba37c167a4b8d4b74acaad651d95e1` | Absent | A_QUALIFIER | Comparer utilité aux chargeurs/contrôles actuels ; pas de reprise automatique |
| `scripts/collecter_archives_mdf_ci.py` | `ec1c34bf2eee04de7592c602c93d7cbee8d9345b` | Absent | ARCHIVE | Anciens collecteurs ; #34/#35 |
| `scripts/collecter_cog_insee.py` | `d4f1d518580d9f9889fcf0919eeca00d0f378568` | `a4fe12bbd4fa9e3f5b186a1a3641dd7bcc4e7206` | REMPLACE | #30 ; version main distincte |
| `scripts/collecter_data_gouv.py` | `af55f6540e46ca2a3bfa4fe9465d62ae171885aa` | Absent | ARCHIVE | Anciens collecteurs ; #34/#35 |
| `scripts/collecter_feux_arcgis.py` | `d1e7241d35940fcda6e00cd9e31f26260c9d49a5` | Absent | ARCHIVE | Anciens collecteurs ; #34/#35 |
| `scripts/inspecter_export_bdiff.py` | `b738dddec39cef415fd9e89dc97334df159b1ddb` | Absent | A_QUALIFIER | Comparer utilité aux chargeurs/contrôles actuels ; pas de reprise automatique |
| `scripts/profiler_bdiff_original.py` | `48e704c4b3696d40e346d96f1fd2cfab47c22399` | Absent | A_QUALIFIER | Comparer utilité aux chargeurs/contrôles actuels ; pas de reprise automatique |
| `scripts/profiler_et_joindre_donnees.py` | `ecf7b6e1cc23b95cd3c29058139baa08f58f6804` | Absent | A_QUALIFIER | Comparer utilité aux chargeurs/contrôles actuels ; pas de reprise automatique |
| `scripts/telecharger_bdiff_original.py` | `c200572e72b200e44973ff904c2ace85d72113dc` | Absent | ARCHIVE | Anciens collecteurs ; #34/#35 |
| `scripts/valider_echeances_mdf.py` | `48544bc8d49aee0db3229f846d4ea8f0dfe5f9fa` | Absent | A_QUALIFIER | Comparer utilité aux chargeurs/contrôles actuels ; pas de reprise automatique |
| `scripts/valider_resultats_kpi.py` | `a55d08d96fe324dfd760045faae6b1e75ef4080d` | Absent | A_QUALIFIER | Comparer utilité aux chargeurs/contrôles actuels ; pas de reprise automatique |
| `tests/test_echeances_mdf.py` | `a8db4d9103557c5639c675163e419f5ad5b45970` | Absent | A_QUALIFIER | Comparer utilité aux chargeurs/contrôles actuels ; pas de reprise automatique |
| `tests/test_intersection_j1_j2.py` | `a51a8b2116977fbff8ca1f2e0123824d672cba2f` | Absent | A_QUALIFIER | Comparer utilité aux chargeurs/contrôles actuels ; pas de reprise automatique |
| `tests/test_qualite_sources.py` | `ed94f0285fac52d5f827ed22b3d814d355773a53` | Absent | A_QUALIFIER | Comparer utilité aux chargeurs/contrôles actuels ; pas de reprise automatique |
| `tests/test_scenarios_q2_q3.py` | `9c0c3c62b105c060911035fc9698d3bc02de2b5b` | Absent | A_QUALIFIER | Comparer utilité aux chargeurs/contrôles actuels ; pas de reprise automatique |

## Synthèse

- ARCHIVE : 20
- RECONCILIER : 4
- A_QUALIFIER : 19
- RESERVE : 3
- CANDIDAT : 7
- ARCHIVE_PREUVES : 17
- REMPLACE : 1

## Portes de fermeture de #3

1. #46 et #51 intégrées ou décision explicite de report, #30 version de référence.
2. Examiner les différences de contenu des fichiers RECONCILIER ; compléter #54 sans écraser ses changements.
3. Distinguer preuves historiques autorisées et résultats réservés BDIFF ; ne pas promouvoir les archives ni les anciens workflows.
4. Recette du dashboard #10 sur données autorisées ou démonstrateur explicitement synthétique ; décision pour les scripts/tests et documents A_QUALIFIER.
5. Conserver la branche historique et le SHA, publier bilan des lots, obtenir revue indépendante. #3 reste ouverte. #12/#37 et tickets métier restent ouverts.

L'inventaire ne rétablit pas les liens historiques cassés et ne rend pas le notebook reproductible sur main seul. Le chantier #45 conserve son rôle de vérificateur de lots ; cette matrice ne prétend pas remplacer son code.


## Addendum PIL-REV-03 — 6 décembre 2026

Main de référence actualisé : `828f68c7660e9f1799eb014f1f031ebf865c8ef6` (#53 intégré). L’inventaire des 71 chemins reste le relevé historique de #3 `5180426` contre `3bf1a7e` ; ne pas présenter cette comparaison comme un nouvel inventaire exécuté. La revue indépendante de Chantal confirme 71/71 chemins et les trois blobs de #32, sans écart bloquant dans l’inventaire. La porte de droits s’applique aussi aux preuves dérivées.

### Oracle historique repris dans #44

Au SHA candidat `9fb44c80ca8005c9e478a88e428ed10980d101fa`, `docs/resultats/references/kpi_scenarios_q2_q3_2024_2025.csv` reprend le blob historique `53b669018a5ee9c5737a3a53449c602982046b13` selon l’addendum DW-FINAL-02. Le comparateur Q3 utilise uniquement les compteurs météo, mais le CSV contient aussi des colonnes dérivées de feux et de couverture Q2. **Statut : réservé pour publication tant que les droits ne sont pas établis.** Avant intégration de #44, Ludovic avec Maeva et Chantal doit documenter l’autorisation des colonnes dérivées ou produire un oracle limité aux champs météo nécessaires, avec manifeste et tests adaptés. Conserver la référence historique, sans copier les données réservées dans ce lot. L’export SQL brut de la recette MDF reste à obtenir pour réexécuter le comparateur.

#32 demeure fermée sans fusion, reproductibilité et remise à vérifier. #3 reste ouverte ; #12/#37 et tickets métier ne sont pas clôturés par cet inventaire. #54 actualisée séparément. Assistance ChatGPT déclarée ; nouvelle revue indépendante requise sur le SHA publié.
