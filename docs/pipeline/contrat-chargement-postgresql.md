# Contrat de chargement Staging → PostgreSQL (proposition)

**Tickets :** #38 (Staging), #39 (socle PostgreSQL), #16 · **Date :** 02/12/2026 · **Auteur :** Stéphane DOMI, référent pipeline · **À valider avec :** Ludovic (DDL, dimensions, faits, vues) · **Statut :** proposition à relire, **aucune validation collective** ; aucun chargement PostgreSQL n'a été exécuté.

> **Mise à jour du 02/12/2026 (soir)** : le chargeur est implémenté, sur les migrations 001 à 014 de la PR #44. Les sections de ce document qui proposent un journal `infra.chargement`/`infra.rejet_chargement` ou des tables propres sont **remplacées** par [chargeur-postgresql.md](chargeur-postgresql.md) (journal `infra.load_journal`, fonctions de Ludovic). Le reste (garanties du Staging, mapping, règle de sélection § 8) reste une base de discussion.

**Assistance :** rédigé avec Claude Code (Anthropic) à la demande du référent, qui doit relire et s'approprier le contenu.

## 0. Rapport avec le contrat de Ludovic

Ludovic a proposé `docs/entrepot/contrat-staging.md` (PR #44, tables `stg.mdf_prevision` et `stg.bdiff_event`, schémas `raw`, `stg`, `dw`, `mart`, `infra`). **Ce document ne crée aucun second modèle** : il fixe ce que le pipeline livre (fichiers Staging, colonnes, clés, empreintes), la façon de charger (transactions, idempotence, conflits, journal) et répond aux sept points « à confirmer avec Stéphane » (§ 9). Le DDL, les noms physiques et les vues restent à Ludovic ; les types ci-dessous sont **logiques**. En cas de divergence, on tranche ensemble et on corrige le contrat, pas un côté seul.

| Qui | Livre |
|---|---|
| Stéphane | Fichiers Staging vérifiés, manifestes, rejets, chargeur Python (lecture des fichiers, appel SQL, journal) |
| Ludovic | Schémas, tables `stg`/`dw`/`infra`, contraintes, fonctions, vues, migrations |

## 1. Ce que Staging garantit (côté fichiers)

1. Entrées promues depuis la couche brute avec intégrité `CONFORME` ; aucune entrée `NON_CONTROLEE`.
2. Table et manifeste publiés **ensemble** (restauration au moindre échec) ; un lot refusé ne remplace pas le dernier lot valide.
3. Codes en texte, dates d'origine conservées ; une valeur absente est rejetée, **jamais convertie en zéro** ; une lacune calendaire est listée, jamais comblée.
4. Chaque ligne porte l'extraction d'origine (`sha256_source`), le nom du fichier et le **numéro de ligne source**.
5. Sorties déterministes : mêmes entrées, mêmes octets ; `sha256_sortie` dans le manifeste.
6. Le chargeur ne lit un fichier que si son SHA-256 est celui du manifeste.

## 2. Staging météo → `stg.mdf_prevision`

Fichier `prevision_meteo.csv` (UTF-8, LF, en-tête, `,`) et `prevision_meteo.manifest.json`.

| Colonne fichier | Type logique | Nul | Colonne cible de Ludovic | Remarque |
|---|---|---|---|---|
| `departement` | texte 2 car. | non | résolu vers `dw.dim_departement` | Code normalisé (`01`…`95`, `2A`, `2B`) |
| `num_dep_source` | texte | non | `code_departement_source` | Valeur brute de l'archive, zéros initiaux éventuellement absents |
| `source_row_number` | entier | non | `source_row_number` | Ligne de l'archive décompressée, en-tête = 1 |
| `date_source` | texte | non | dans `source_payload` | Valeur d'origine de la colonne `date` |
| `date_reference` | date | non | `date_reference` | Date UTC de l'horodatage ; **hypothèse MDF-10** |
| `horodatage_reference_utc` | horodatage UTC | non | `source_reference_at` | Voir point ouvert A ci-dessous |
| `echeance` | `J+1`, `J+2` | non | `echeance` | |
| `date_validite_calculee` | date | non | `date_validite` | = `date_reference` + 1 ou 2 jours (contrainte de Ludovic cohérente) |
| `niveau` | entier 1 à 4 | non | `niveau_danger` | |
| `fichier_source` | texte | non | dans `source_payload` | |
| `sha256_source` | 64 hex | non | → `dw.dim_extraction` | Clé de correspondance vers `extraction_sk` (§ 3) |

`source_year` se lit dans `dw.dim_extraction` (année de l'archive) par `sha256_source`. `source_payload` (JSONB) = colonnes source `date`, `num_dep`, `niveau_j1`, `niveau_j2` et les colonnes d'archive supplémentaires, telles que lues.

**Clés.**
- Dans une **extraction** : `(extraction_sk, code_departement_source normalisé, date_validite, echeance)` unique, comme Ludovic le propose. Staging garantit cette unicité par fichier (règle MDF-04 et couverture).
- Entre **extractions** : plusieurs versions de prévision d'un même jour de validité coexistent. Staging refuse seulement deux lignes de même **identité** `(département, horodatage_reference_utc, échéance)` ; le grain historique de `F_PREVISION_DANGER` (département × validité × échéance × référence / extraction) est donc respecté.

**Point ouvert A (`source_reference_at`).** Ludovic ne remplit cette colonne que si l'horodatage producteur « existe réellement ». L'archive donne un horodatage complet dans `date` (observé : 16 h UTC en 2024, 14 h UTC en 2025 et 2026), mais le producteur décrit `Reference_time` comme l'heure de production et l'équivalence n'est **pas confirmée** (MDF-10). Proposition : charger `horodatage_reference_utc` dans `source_reference_at` **avec la mention d'hypothèse** dans le dictionnaire, ou la laisser nulle tant que MDF-10 est ouvert. À décider avec Ludovic et Maeva.

**Date civile.** `date_reference` est la date **UTC**. La date civile métier est celle d'Europe/Paris (UTC+1 ou +2) ; elle diffère pour un horodatage à partir de 22 h UTC, compté dans `metriques.horodatages_apres_22h_utc` (0 sur les archives 2024 à 2026, vérifié). Aucune conversion n'est appliquée.

## 3. Clés d'extraction : source, périmètre, SHA-256

Une **extraction** est identifiée par `(source_code, scope_hash, file_sha256)`.

| Élément | Convention proposée |
|---|---|
| `source_code` | Codes de Ludovic : `MDF_ARCHIVES_OCCITANIE`, `BDIFF_OFFICIEL_OCCITANIE_TYPE_F` |
| `file_sha256` | SHA-256 des octets du fichier brut (celui de la couche brute et du journal) |
| `scope_hash` | SHA-256 de l'objet JSON canonique du périmètre : `{"source": code, "annee": N, "filtres": {...}}`, clés triées, séparateurs `,` et `:` sans espace, UTF-8, non ASCII non échappé |
| `extraction_sk` | **Créé par la base** (`dw.dim_extraction`), jamais par le pipeline |

Le chargeur ne choisit pas `extraction_sk` : il appelle une fonction d'enregistrement qui fait « insérer ou retrouver » sur `(source_code, scope_hash, file_sha256)` et renvoie `extraction_sk`. Même triplet, même extraction ; **même `source_code` et même périmètre avec un SHA-256 différent = nouvelle extraction** (nouvelle photographie, l'ancienne reste).

**Payload canonique** (pour `payload_sha256` BDIFF et `content_sha256` MDF) : objet JSON des colonnes source retenues, **toutes en texte tel que lu**, clés triées, séparateurs compacts, UTF-8, sans métadonnées de chargement ; SHA-256 en hexadécimal minuscule. Cette fonction est écrite **une seule fois**, côté Python (`scripts/`), avec ses tests ; la base stocke la valeur calculée et ne la recalcule pas.

## 4. Journal de chargement SQL (schéma `infra`, DDL à Ludovic)

`infra.chargement` : une ligne par tentative.

| Colonne logique | Type | Contrainte |
|---|---|---|
| `chargement_id` | identifiant | clé primaire |
| `source_code`, `table_cible` | texte | non nuls |
| `extraction_sk` | identifiant | clé étrangère `dw.dim_extraction`, nulle si l'extraction n'a pas pu être enregistrée |
| `sha256_sortie` | 64 hex | empreinte du fichier Staging chargé (`prevision_meteo.csv`) |
| `sha256_entrees` | liste de 64 hex | empreintes des archives brutes (`sha256_source`) |
| `lignes_lues`, `lignes_inserees`, `lignes_deja_presentes`, `lignes_en_conflit`, `lignes_rejetees` | entiers ≥ 0 | `lues = inserees + deja_presentes + en_conflit + rejetees` |
| `statut` | `EN_COURS`, `CHARGE`, `DEJA_CHARGE`, `REJETE`, `ECHEC` | |
| `motif` | texte | non nul si `REJETE` ou `ECHEC` ; **jamais de chemin local** |
| `version_pipeline` | texte | commit Git du chargeur |
| `debut_at`, `fin_at` | horodatages | **les dates d'exécution vivent ici**, jamais dans les fichiers Staging |

`infra.rejet_chargement` : `chargement_id`, `source_row_number`, `champ`, `valeur`, `motif` (reprend `_rejets/dernier_rejet.json`).

**Unicité d'idempotence :** un seul `CHARGE` par `(table_cible, sha256_sortie)`. Un second chargement du même fichier Staging donne `DEJA_CHARGE` sans écriture de fait.

**Journal et annulation.** Une ligne `ECHEC` ou `REJETE` doit survivre à l'annulation de la transaction de chargement : elle est écrite dans une **transaction distincte**, après le `ROLLBACK`. Si cette écriture échoue aussi, le chargeur sort en code non nul et affiche l'erreur.

## 5. Transactions

1. **Une transaction par fichier Staging** : enregistrement de l'extraction, chargement `stg`, insertion des faits `dw`, contrôles de réconciliation, ligne `CHARGE` du journal. Tout ou rien.
2. **Sérialisation** : verrou consultatif de transaction par source (`pg_advisory_xact_lock`) ; deux chargements de la même source ne s'exécutent pas en parallèle. Côté fichiers, le verrou local du Staging est tenu pendant la lecture du lot.
3. **Isolation** : `READ COMMITTED` suffit grâce au verrou consultatif ; le choix est à confirmer par Ludovic.
4. Le chargeur **ne crée ni ne modifie aucune structure** : seules les migrations versionnées le font.
5. Connexion par variables d'environnement ; `.env.example` sans secret, jamais de secret commité.

## 6. Idempotence et détection des conflits de contenu

> **Un `ON CONFLICT DO NOTHING` ne doit jamais masquer une différence de contenu.**

Chaque ligne de `stg` et de fait porte `content_sha256` (§ 3). Dans la transaction, après la clé unique et le verrou :

1. Charger les lignes dans une table temporaire, avec leur `content_sha256`.
2. **Conflit de contenu** : lignes dont la clé existe déjà dans la cible avec un `content_sha256` **différent**. S'il y en a au moins une : `ROLLBACK`, statut `REJETE`, les clés en conflit sont écrites dans `infra.rejet_chargement`, code de sortie 1.
3. Sinon, `INSERT … ON CONFLICT (clé) DO NOTHING` : seules les lignes **identiques** sont ignorées.
4. **Réconciliation obligatoire** avant `COMMIT` : `lignes_lues = lignes_inserees + lignes_deja_presentes` et `lignes_en_conflit = 0`. Sinon `ROLLBACK`.

Un contenu différent pour une même clé n'est **jamais** écrasé ni ignoré en silence : c'est un rejet, qui se corrige par une nouvelle extraction (nouveau SHA-256), pas par un `UPDATE`. Aucun fait n'est supprimé par le chargeur.

## 7. Contraintes d'intégrité et règles de réconciliation

| Contrôle | Où | Si échec |
|---|---|---|
| `niveau_danger` de 1 à 4 ; `echeance` ∈ {`J+1`, `J+2`} ; `date_validite = date_reference + 1/2` | `CHECK` (Ludovic) | Transaction annulée |
| Code département résolu à **une** version de `dw.dim_departement` sur la date métier | Fonction de résolution (Ludovic) | Non-raccordé en quarantaine, jamais rattaché à la version courante |
| `date_reference` et `date_validite` présentes dans `dw.dim_date` | FK | Le chargeur appelle `dw.ensure_date_range` avant les faits |
| Unicité dans l'extraction ; clé de fait avec `extraction_sk` | `UNIQUE` | Rejet |
| SHA-256 du fichier Staging = `sha256_sortie` du manifeste | Chargeur, avant toute écriture | Refus, aucune écriture |
| Lignes du fichier = `lignes_sortie` du manifeste | Chargeur | Refus |
| Lignes chargées = lignes insérées + déjà présentes | Chargeur, avant `COMMIT` | Transaction annulée |
| Extraction partielle ou de complétude inconnue | Trigger de Ludovic (`dim_extraction_reference`) | Ne devient jamais référence analytique |

**Réconciliation de bout en bout** (ticket #40) : comptes par extraction à chaque étape (brut → Staging → `stg` → `dw`), rapportés avec SHA-256, commandes et versions.

## 8. Règle de sélection de la prévision pour les KPI — **décision à prendre**

Plusieurs versions d'un même jour de validité peuvent exister entre extractions. **Aujourd'hui, c'est sans effet** : sur les archives 2024 à 2026, aucun `(département, jour de validité, échéance)` n'a plus d'une version (vérifié, métrique `jours_de_validite_a_versions_multiples` = 0). La règle doit cependant être écrite **avant** la première révision.

| Option | Règle | Avantage | Risque |
|---|---|---|---|
| A (recommandée) | Version la plus récente dont l'horodatage de référence est **antérieur à une heure limite explicite** (par exemple le début du jour de validité en Europe/Paris) | Reflète ce qui était connu au moment de la décision | Dépend de l'équivalence `date` / `Reference_time` (MDF-10) |
| B | Version la plus récente tout court | Simple | Peut utiliser une information postérieure à la décision |
| C | Première version publiée | Stable | Ignore les corrections du producteur |
| D | Toutes les versions, KPI calculés par version | Mesure la sensibilité | Plus lourd à présenter |

Contraintes quelle que soit l'option : la règle est un **paramètre de scénario** (`DIM_SCENARIO`, version de règle), jamais un `MAX(extraction_sk)` indépendant par ligne (déjà exclu par le contrat de Ludovic) ; elle s'applique à des photographies **complètes** ; elle est testée avec un jeu de deux versions. **À arbitrer par Ludovic, Chantal et Steve** ; je recommande A avec repli B documenté.

## 9. Réponses aux points « à confirmer avec Stéphane » (contrat de Ludovic § 6)

| # | Point | Réponse proposée |
|---|---|---|
| 1 | Identifiant d'extraction partagé | `extraction_sk` créé **par la base** par « insérer ou retrouver » sur `(source_code, scope_hash, file_sha256)` ; le pipeline transporte `sha256_source`, pas la clé (§ 3) |
| 2 | Hash de périmètre et payload canonique | JSON canonique trié, compact, UTF-8, tout en texte tel que lu ; fonction unique côté Python, testée (§ 3) |
| 3 | Colonnes et codes BDIFF officiels | **Non vérifiable aujourd'hui** : les ZIP BDIFF sont hors de `main` (droits non établis, TLS non vérifié) ; le Staging BDIFF dépend des PR #31 et du lot L2 |
| 4 | Provenance et schéma des archives météo | Schéma observé : `date`, `num_dep`, `niveau_j1`, `niveau_j2`, `nom_dep` ou `dep_nom` ; séparateur `,` ou `;` ; provenance dans le manifeste MDF ; **date de référence non confirmée (MDF-10)** |
| 5 | Quarantaines et journal des rejets | Rejets Staging dans `_rejets/dernier_rejet.json` ; rejets de chargement dans `infra.rejet_chargement` (§ 4) |
| 6 | Qui exécute la transaction finale | **Le chargeur Python** (Stéphane) exécute la transaction ; les contraintes et fonctions SQL appelées sont celles de Ludovic (§ 5) |
| 7 | Disponibilité des fichiers bruts | Archives MDF : PR #46 (brouillon, lot L1) ; ZIP BDIFF : hors `main` ; COG : `main` (PR #30) ; le chargeur lit la couche brute locale et **vérifie le SHA-256** avant de charger |

## 10. Pour démarrer le DDL immédiatement

Ludovic peut commencer, sans attendre le Staging BDIFF ni COG, par :
1. `infra.chargement` et `infra.rejet_chargement` (§ 4) ;
2. la fonction « insérer ou retrouver » de `dw.dim_extraction` (§ 3) ;
3. `stg.mdf_prevision` avec les colonnes du § 2 et une colonne `content_sha256` ;
4. le fait `F_PREVISION_DANGER` avec une clé qui inclut `extraction_sk` et `content_sha256` (§ 6).

Le chargeur Python (lecture des fichiers, vérification des empreintes, appels SQL, journal) sera écrit sur ces interfaces, avec une base PostgreSQL 16 éphémère pour les tests d'intégration (ticket #39).

## 11. Limites

- Proposition non validée ; types logiques ; aucun test contre une vraie base.
- BDIFF : contrat à compléter après son Staging (jointures BDIFF au département × jour avant la jointure météo).
- COG : le Staging existe (`scripts/consolider_cog.py`, architecture § 4.2) mais **aucune table `stg` n'est encore définie dans le contrat de Ludovic** : à ajouter côté DDL. Proposition : `stg.cog_commune` (clé `millesime`, `code_commune`), `stg.cog_departement` (clé `millesime`, `code_departement`), `stg.cog_mouvement` (clé = les six champs de `mouvement_commune.csv`), colonnes identiques aux fichiers, tous les codes en `text`, `date_effet` en `date`, `ligne_source` et `sha256_source` conservés. Le lot est chargé **en une seule transaction** (les trois tables ou aucune), avec une ligne de journal `infra.chargement` par fichier source ; l'idempotence et la détection de conflit de contenu suivent le § 6. Le raccord annuel (code `millesime_avant` → `millesime_apres`) et le raccord à date (selon `date_effet`) restent à définir avec Ludovic pour la dimension commune.
- La date d'extraction demandée par le document de contrôle qualité de Chantal (PR #41) vit dans `infra.chargement.debut_at`, pas dans les fichiers Staging, qui restent déterministes.
- `source_reference_at` et la règle de sélection restent ouverts (points A et § 8).
