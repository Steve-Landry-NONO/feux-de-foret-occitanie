# Contrat SQL commun — convergence Staging / entrepôt

**Tickets :** #38, #39, #16  
**Répartition :** Stéphane = fichiers CSV, manifestes, chargeur Python et transactions ; Ludovic = DDL, migrations, dimensions, faits, contraintes et vues ; Chantal = portes de qualité et recette.  
**Statut :** mapping technique aligné sur l'arbitrage du 02/12 ; validation d'exécution conjointe encore attendue.

## 1. Frontière de responsabilité

- Un seul chargeur Python, maintenu par Stéphane. Aucun chargeur concurrent n'est créé dans la PR #44.
- Les migrations SQL créent et font évoluer les schémas **stg**, **dw**, **infra** et **mart**.
- Le chargeur ne crée/modifie jamais de structure ; il utilise les tables et fonctions versionnées.
- Les sources brutes et leurs manifestes restent immuables. La normalisation MDF est produite par **scripts/consolider_meteo.py**, pas par le chargeur PostgreSQL.
- Les erreurs de chargement sont annulées dans la transaction de données puis enregistrées dans **infra.load_journal** par une transaction séparée.

## 2. Identité d'une extraction

La clé métier d'une extraction est :

**(source_code, source_year, scope_hash, file_sha256)**

- **source_code** : code canonique de **dw.dim_source** (MDF_ARCHIVES_OCCITANIE, BDIFF_OFFICIEL_OCCITANIE_TYPE_F, COG_INSEE_OCCITANIE_COMMUNES, etc.).
- **source_year** : millésime indiqué dans le manifeste, pas l'année de relance du chargeur.
- **scope_hash** : SHA-256 d'un JSON canonique versionné contenant au minimum la source, la liste triée des départements, le filtre géographique, le filtre métier et la définition de couverture. Pour MDF, le premier périmètre SQL est explicitement les 13 départements d'Occitanie ; le fichier brut national est conservé.
- **file_sha256** : SHA-256 du fichier source brut original, pas le SHA de la table consolidée.
- **extracted_at** : date de collecte réelle issue du manifeste ; jamais now() ni la date d'une relance.
- **output_sha256** : SHA-256 du CSV consolidé livré au chargeur ; il est conservé dans **infra.load_journal**, distinct du SHA de chaque archive source.

La contrainte **uq_extraction_identity** de **dw.dim_extraction** applique cette identité. Les lignes MDF du CSV consolidé sont rattachées à l'extraction de leur archive d'origine par **sha256_source + source_year + scope_hash**, puis à son **extraction_sk**.

## 3. Mapping CSV MDF vers stg.mdf_prevision

Fichier normalisé : **data/processed/meteo/prevision_meteo.csv** ; manifeste : **prevision_meteo.manifest.json**.

| CSV consolidé | Colonne SQL | Règle |
|---|---|---|
| departement | code_departement_source | Texte ; zéros et codes spéciaux conservés |
| date_reference | date_reference | Valeur calculée par le pipeline ; hypothèse MDF-10 conservée |
| date_validite_calculee | date_validite | Date de validité calculée par le pipeline |
| echeance | echeance | J+1 ou J+2 |
| niveau | niveau_danger | Entier 1 à 4 ; aucune imputation |
| horodatage_reference_utc | source_reference_at | Horodatage UTC archivé ; ne pas le présenter comme heure producteur confirmée |
| ligne source originale | source_row_number | Numéro stable de ligne dans l'archive source ; identique pour les deux échéances de la ligne |
| manifeste | source_year | Millésime de l'archive source |
| identité d'extraction | extraction_sk | Résolution via source + année + scope_hash + SHA-256 source |
| colonnes originales de la ligne | source_payload | Objet JSON des valeurs sources, avec date_source, fichier_source et sha256_source conservés |
| hash canonique du payload | payload_sha256 | SHA-256 calculé de façon déterministe sur les champs source retenus |

**Contrat effectivement implémenté dans le Staging actuel :** `scripts/consolider_meteo.py` émet directement les colonnes `source_year` et `source_row_number` dans `prevision_meteo.csv`. `source_year` est alimenté depuis `annee_archive` du manifeste de collecte fourni avec `--manifeste` ; sans manifeste, la valeur reste vide et le chargeur SQL refuse le lot. `source_row_number` est le numéro de ligne dans l'archive décompressée (en-tête = ligne 1), stable pour l'archive et partagé par les lignes J+1/J+2. Le chargeur ne le reconstitue jamais depuis l'ordre du CSV consolidé. `sha256_source` identifie le fichier brut d'origine ; `extraction_sk` est retrouvé à partir de l'identité source + millésime + périmètre + SHA brut.

La date de validité est contrôlée par date_validite = date_reference + 1 pour J+1 et + 2 pour J+2. Le fuseau UTC est conservé dans source_reference_at. La conversion de la date civile métier en Europe/Paris reste une hypothèse à valider avec les tests de frontière minuit et la comparaison aux résultats historiques ; aucune conversion silencieuse n'est faite par SQL.

### Clés et cardinalités

- **UNIQUE (extraction_sk, source_row_number, echeance)** : autorise deux échéances issues d'une même ligne source.
- **UNIQUE (extraction_sk, code_departement_source, date_validite, echeance)** : interdit deux productions ambiguës sur le même grain dans une extraction V1.
- **dw.f_prevision_danger** conserve l'extraction et interdit plusieurs valeurs concurrentes sur le même département × date de validité × échéance × extraction.
- Aucune agrégation MAX(niveau_danger) n'est utilisée pour masquer une ambiguïté. Un doublon divergent est rejeté.

## 4. Couverture et sélection des références

**dw.f_source_coverage** porte explicitement, pour chaque extraction et département, une période semi-ouverte [début, fin[ et un statut complete, partial ou unknown.

- Une extraction n'est promue que si **dw.dim_extraction.completeness_status = complete**, si le journal de chargement de la cible attendue est **RECONCILED**, et si une déclaration de couverture existe.
- Le journal est créé par **infra.begin_load**, puis clôturé par **infra.finish_load** dans la transaction de chargement.
- **finish_load** exige : lignes staging = lignes attendues ; lignes insérées + lignes déjà présentes identiques = lignes staging ; zéro conflit.
- Un SHA de sortie différent pour la même extraction et la même cible déclenche un conflit.
- La sélection de référence est impossible avant chargement et réconciliation.
- Les périodes de couverture de références sélectionnées ne peuvent pas se chevaucher pour un même producteur et département, même entre millésimes.
- La couverture devient immuable après sélection de référence.

La dimension départementale utilisée par les faits ne doit recevoir une période de validité métier que si une source officielle la démontre. Les colonnes validity_evidence et validity_source de dw.dim_departement doivent identifier cette preuve ; les triggers BDIFF/MDF refusent un fait si l'évidence vaut unverified ou si la source est absente. Le seul snapshot COG 2025 n'autorise pas à antidater valid_from au 1er janvier 2024 ni à étendre cette validité aux années précédentes. Un fait dont le code ne peut pas être résolu à une version valable à sa date reste en staging/quarantaine ; aucun fallback vers la version courante. Les fixtures utilisent des périodes synthétiques explicitement isolées et ne constituent pas une preuve territoriale réelle.

La fonction ensure_date_range doit être appelée avec les bornes min/max effectivement observées dans les sources validées, pas avec des années complètes choisies par commodité.

Une extraction BDIFF techniquement complète n'est pas automatiquement exhaustive sur chaque jour et département : seul un enregistrement **coverage_status = complete** autorise à interpréter l'absence d'événement comme zéro.

Pour remplacer une photographie déjà référencée par une nouvelle extraction du même scope, le chargeur effectue une promotion atomique dans une seule transaction :
1. vérifier que le nouveau lot est RECONCILED ;
2. supprimer la ligne de référence précédente pour le même source + année + scope ;
3. insérer la couverture de la nouvelle extraction ;
4. insérer la nouvelle ligne de référence ;
5. valider la transaction.

Les faits et couvertures de l'ancienne extraction restent conservés ; seules les vues courantes basculent sur la nouvelle photographie. Un scope différent qui recouvre une période/département déjà sélectionné reste interdit.

## 5. KPI Q2 et Q3

- **Q2** : taux de journées avec feu couvert par un niveau météo supérieur ou égal au seuil, sur la cohorte admissible. Si la couverture BDIFF n'est pas complète pour toutes les journées de la cohorte, le numérateur et le dénominateur Q2 sont NULL ; le statut et le pourcentage de couverture BDIFF restent affichés.
- **Q3** : nombre de journées départementales de surveillance (niveau >= seuil) calculé sur les prévisions disponibles, indépendamment de la couverture BDIFF. Les sous-comptes « avec feu » et « sans feu observé » restent NULL tant que la couverture BDIFF n'est pas complète.
- Les cohortes J+1/J+2 sont construites par jointure explicite des deux échéances de la même extraction, sans MAX(niveau_danger).

## 6. Rejeu, conflits et journal

Pour chaque couple extraction × cible :

1. Le chargeur appelle **infra.begin_load(extraction_sk, target_table, output_sha256, parser_version, expected_rows)**.
2. Il charge staging et faits dans une transaction unique, avec un verrou transactionnel sur l'identité de lot.
3. Une clé existante avec le même payload_sha256 est un rejeu identique : ON CONFLICT DO NOTHING, puis comparaison du hash existant.
4. Une clé existante avec un hash différent est un conflit : exception et rollback ; aucun UPDATE silencieux de fait.
5. Le chargeur appelle **infra.finish_load(...)** après rapprochement des cardinalités.
6. En cas d'échec, il annule la transaction, puis appelle **infra.record_load_failure(...)** hors transaction annulée.

Statuts : **LOADING**, **RECONCILED**, **FAILED**. Un lot RECONCILED de même SHA est déjà chargé et ne doit pas être rejoué en écriture. Un nouveau SHA crée une nouvelle extraction et conserve les versions historiques.

## 7. COG INSEE — snapshots et mouvements

Le manifeste COG déclare cinq sorties obligatoires dans sorties_sha256 : communes 2024, communes 2025, départements 2025, mouvements 2024–2025 et écarts 2024–2025. Les cinq SHA et statuts CONFORME sont enregistrés dans infra.load_lot_artifact ; infra.finish_lot refuse toute publication si une sortie manque ou diffère du manifeste. Les CSV départements et écarts sont des artefacts de contrôle dans ce premier incrément ; ils ne sont pas chargés dans DW tant que leur usage dimensionnel et leurs règles temporelles ne sont pas arbitrés.

L'application DW du lot est une seule transaction SQL : appliquer les deux snapshots avec dw.apply_commune_snapshot, appliquer les mouvements avec dw.apply_commune_movements, réconcilier les trois cibles via infra.finish_load, puis appeler infra.mark_lot_applied avant COMMIT. Une erreur sur l'une des cibles annule les trois publications ; l'échec est journalisé après rollback.

Les fichiers versionnés dans main sont :

- **occitanie_communes_2024.csv** : 4 453 communes actives au 1er janvier 2024 ;
- **occitanie_communes_2025.csv** : 4 446 communes actives au 1er janvier 2025 ;
- **mouvements_communes_2024_2025.csv** : relations avant/après avec DATE_EFF, MOD, TYPECOM_AV, COM_AV, TYPECOM_AP, COM_AP.

**stg.cog_commune_snapshot** reçoit les snapshots (TYPECOM=COM uniquement). **stg.cog_commune_movement** conserve chaque relation de mouvement, y compris les lignes COMD ; elles ne deviennent pas des communes actives et ne sont jamais jointes directement aux faits.

**dw.dim_commune** conserve une version par code et millésime. observed_from/observed_to décrivent seulement la succession des snapshots annuels ; ils ne sont pas des dates de validité juridique. business_valid_from/business_valid_to restent NULL avec validity_evidence='snapshot_only' tant qu'une date d'effet officielle et une interprétation non ambiguë ne justifient pas une période métier. Les mouvements restent traçables dans **dw.ref_commune_movement**.

Le chargement est séquentiel 2024 puis 2025 via **dw.apply_commune_snapshot(extraction_sk)**. Le chargement des mouvements passe par **dw.apply_commune_movements(extraction_sk)**.

## 8. Points de validation conjointe

1. Contrat constaté au 08/12 : `source_year` et `source_row_number` sont déjà émis directement dans le CSV Staging ; maintenir le test de refus si le manifeste source_year ou le numéro de ligne manque.
2. Stéphane : confirmer que sha256_source identifie le fichier brut source de chaque ligne et que le manifeste expose le scope canonique.
3. Stéphane : confirmer que horodatage_reference_utc est bien le champ archive conservé, sans l'étiqueter comme heure de production Météo-France.
4. Ludovic : confirmer les clés physiques et les appels aux fonctions de journalisation/promotion.
5. Chantal : valider les preuves de couverture et la règle Q2 inconnu si couverture incomplète.
6. Équipe : exécuter le test conjoint PostgreSQL 16 (deux horizons même ligne, rejeu, conflit, rollback) avant le premier chargement réel.

**Aucun chargement réel ni aucune validation collective n'est déclaré dans ce document.**


## 9. Contrat renforcé DW-FINAL-01 (migration 015)

### Réconciliation de cardinalité réelle

Le chargeur transmet toujours les comptes attendus, insérés et identiques, mais `infra.finish_load` ne leur fait plus confiance isolément. La fonction recompte directement :

- `stg.mdf_prevision` et `dw.f_prevision_danger` ;
- `stg.bdiff_event` et `dw.f_bdiff_event_version` ;
- `stg.cog_commune_snapshot` et `dw.dim_commune` ;
- `stg.cog_commune_movement` et `dw.ref_commune_movement` ;
- `infra.cog_artifact_validation` pour les attestations COG.

La réconciliation est refusée si le nombre attendu, le nombre staging réel, le nombre cible réel et les comptes insérés + identiques ne concordent pas. Le contrôle de contenu ligne par ligne reste également requis dans les chargeurs ; la cardinalité SQL ne remplace pas le hash canonique.

### Contrat strict des cinq artefacts COG

Pour le lot de production `COG_INSEE_OCCITANIE`, chaque artefact doit être rattaché à une extraction dont le `source_code`, le `source_year` et le `file_sha256` correspondent au contrat, ainsi qu'à une cible obligatoire :

| Artefact | Source d'extraction | Année | Cible | Journal attendu |
|---|---|---:|---|---|
| occitanie_communes_2024.csv | COG_INSEE_OCCITANIE_COMMUNES | 2024 | dw.dim_commune | RECONCILED, effectif fichier |
| occitanie_communes_2025.csv | COG_INSEE_OCCITANIE_COMMUNES | 2025 | dw.dim_commune | RECONCILED, effectif fichier |
| occitanie_departements_2025.csv | COG_INSEE_OCCITANIE_DEPARTEMENTS | 2025 | infra.cog_artifact_validation | RECONCILED, une attestation |
| mouvements_communes_2024_2025.csv | COG_INSEE_OCCITANIE_MOUVEMENTS | 2025 | dw.ref_commune_movement | RECONCILED, effectif fichier |
| ecarts_communes_2024_2025.csv | COG_INSEE_OCCITANIE_ECARTS | 2025 | infra.cog_artifact_validation | RECONCILED, une attestation |

Les attestations de départements et d'écarts conservent le SHA source, le SHA du manifeste et le nombre de lignes source validées. Le journal de validation a un grain d'une attestation par artefact ; il ne prétend pas avoir chargé ces lignes dans une dimension DW.

**Action attendue de Stéphane dans la PR #50 :** créer les deux identités d'extraction supplémentaires, transmettre leurs `extraction_sk` et `target_table` à `infra.register_lot_artifact`, insérer les deux attestations et appeler `infra.begin_load/finish_load` pour chacune avant `infra.mark_lot_applied`. Le chargeur actuel qui enregistre ces deux artefacts avec extraction et cible NULL sera refusé par la migration 015, intentionnellement.

### Historique et couverture protégés

- Une fois une extraction référencée, aucune ligne de couverture ne peut être ajoutée, modifiée ou supprimée.
- Une version de département utilisée par un fait ne peut pas être modifiée de manière à exclure la date du fait, changer son code ou retirer sa preuve de validité. La suppression d'une version utilisée est interdite.
- `observed_from/observed_to` de `dw.dim_commune` décrivent les dates auxquelles les snapshots COG ont été observés. `business_valid_from/business_valid_to` décrivent une validité métier/juridique seulement lorsqu'une source officielle l'établit. Un snapshot annuel ne permet pas de déduire une date d'effet.

La recette SQL DW-FINAL-01 est exécutée par `tests/sql/test_dw_final.sql` et appelée depuis `scripts/db/test-integration.sh`. Les données de ces scénarios sont synthétiques et annulées ; elles ne remplacent pas la recette conjointe avec les chargeurs réels.


## 10. Scellement du rejeu (migration 016)

Dès qu'un journal passe à `RECONCILED`, les lignes de staging et de cible de cette extraction sont protégées contre INSERT, UPDATE et DELETE. Un rejeu de même SHA peut donc être traité comme déjà chargé sans qu'une altération ultérieure du staging ou des faits soit silencieuse. Toute correction de contenu exige une nouvelle identité d'extraction et un nouveau SHA ; les anciennes lignes restent conservées.

Exception SCD2 contrôlée : lors de l'application du snapshot communal suivant, `dw.apply_commune_snapshot` peut uniquement fermer `observed_to` et basculer `is_latest_observed` sur la version précédemment observée. Le payload, le code INSEE, le rattachement départemental, le millésime et les champs de validité métier ne sont pas modifiables par ce chemin.

Les métadonnées des cinq artefacts COG sont immuables après conformité. L'attestation des artefacts de contrôle est liée à l'artefact déjà enregistré : même extraction, SHA de fichier, effectif source et SHA du manifeste. La publication compare également le SHA de sortie du journal au SHA de l'artefact avant `APPLIED`.


## 11. Concurrence des promotions et couvertures (migration 017)

Les promotions d'une même source sont sérialisées par `dw.lock_reference_source_scope(source_sk)`, verrou advisory transactionnel. Le verrou est acquis avant :

- INSERT/UPDATE d'une couverture ;
- INSERT/UPDATE d'une référence ;
- DELETE d'une référence dans le remplacement atomique d'une photographie.

Le contrôle des périodes chevauchantes est exécuté après acquisition du verrou. Deux transactions qui tentent de promouvoir simultanément des scopes qui se recouvrent ne peuvent donc pas toutes deux valider leur test d'absence de conflit sur un état ancien. La seconde attend la première, puis réévalue le périmètre ; si les périodes se chevauchent, elle est rejetée. Le verrou est libéré au COMMIT/ROLLBACK.

Le remplacement d'une photographie reste séquentiel et atomique dans une seule transaction : suppression de l'ancienne référence, couverture de la nouvelle extraction, insertion de la nouvelle référence. Toute erreur restaure l'ancienne photographie par rollback.


## 12. Référentiel départemental #52 — séparation des preuves

Le référentiel #52 apporte deux preuves distinctes :

1. **Composition de l'Occitanie** : l'article 1 du décret en vigueur depuis le 1er janvier 2017, recoupé avec les CSV COG INSEE 2024, 2025 et 2026, confirme les 13 codes de département en `REG=76`.
2. **Fenêtres de recette MDF** : les JSON `departements_mdf_2024.json` et `departements_mdf_2024_2026.json` utilisent des bornes techniques réservées au périmètre MDF. Le fichier `preuves.json` indique expressément qu'elles ne datent pas la création ou la disparition des départements.

Ne pas importer les bornes MDF comme dates de validité juridique universelles dans `dw.dim_departement`, car cette dimension est aussi utilisée pour résoudre les faits BDIFF. Les périodes d'observation propres à une extraction sont déclarées dans `dw.f_source_coverage`. La validité métier de `dw.dim_departement.valid_from/valid_to` doit être soutenue par une preuve réglementaire ou un mouvement officiel approprié. En particulier, la preuve #52 ne suffit pas à dater chaque commune à la date d'alerte BDIFF.

Avant d'ajouter un référentiel MDF dans une base existante : contrôler les 13 codes, la région, les bornes déjà présentes et tout chevauchement. Le complément `departements_mdf_2024.json` n'est destiné qu'à une base dont les 13 versions commencent au 1er janvier 2025 et sans intervalle concurrent ; le fichier 2024–2026 est réservé à une base neuve selon la note de #52.

## 13. Rejeu et concurrence

La migration 018 vérifie OLD et NEW lors d'un UPDATE. Le scellement s'applique à toute transition qui touche une extraction réconciliée, même si l'identité de destination n'est pas réconciliée. La seule exception SCD2 autorise la fermeture d'observation 2024 au 1er janvier 2025 sans changement de payload.

Les promotions d'une même source acquièrent le verrou advisory transactionnel de la migration 017. Le test de concurrence utilise deux connexions, observe l'attente de verrou et vérifie le rejet du second périmètre chevauchant. Le remplacement de même scope doit rester dans une transaction unique : DELETE ancienne référence, INSERT couverture nouvelle extraction, INSERT nouvelle référence, COMMIT ; tout échec restaure la référence précédente.
