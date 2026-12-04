# Architecture d'ingestion en couches

**Ticket :** #15 · **Date :** 29/11/2026, mis à jour le 02/12/2026 · **Référent pipeline :** Stéphane DOMI · **Statut :** proposition à relire ; la couche brute et la consolidation météo sont implémentées.

**Assistance :** conçu et codé avec Claude Code (Anthropic) à la demande du référent, qui doit relire et s'approprier le contenu.

Constats de départ : audit des scripts de la PR #3 (`docs/pipeline/audit-pr3.md`, fusionné dans `main`).

## 1. Vue d'ensemble

```text
Source publique
   │  collecte (réseau, TLS vérifié)                       à faire
   ▼
Quarantaine locale ── contrôle d'intégrité ── rejet journalisé
   │  scripts/ingerer_brut.py                              fait
   ▼
BRUT       data/raw/<source>/<sha256>/<fichier>  + journal
   │  typage, codes, dates ; contrôles qualité bloquants   météo : fait
   ▼
CONSOLIDÉ  data/processed/  une table par source, au grain natif
   │  agrégation puis jointures contrôlées                 à faire
   ▼
ANALYTIQUE data/exports/  faits et dimensions pour #16, KPI, tableau de bord
```

La collecte est séparée du chargement : tout se rejoue hors ligne à partir des fichiers bruts, et une panne réseau ne touche jamais les couches suivantes.

## 2. Règles communes

| Règle | Application | Défaut de l'audit évité |
|---|---|---|
| Une entrée absente arrête l'étape ; elle ne produit ni zéro ni rapport vide | Toutes couches | R1 |
| Une sortie est écrite entièrement ou pas du tout | Écriture temporaire puis renommage | R2, R5 |
| Relancer avec les mêmes entrées ne change rien | Clé = empreinte du contenu | R2, R8 |
| L'horodatage va dans le journal, jamais dans les données produites | Sorties triées et déterministes | R8, R9 |
| Les empreintes sont vérifiées à chaque lecture d'une couche | Brut et consolidé | R11 |
| Les chemins enregistrés sont relatifs et au format `/` | Journal et manifestes | R13 |
| TLS toujours vérifié ; un échec reste un code non nul | Collecte | R4 |
| Aucun secret ni chemin personnel dans le dépôt ou le journal | `data/` ignoré par Git | — |
| La CI teste en lecture seule ; elle ne committe pas de données | Workflows | R6, R7 |

## 3. Couche brute (implémentée)

```sh
python scripts/ingerer_brut.py datasets/public/meteo_des_forets/mdf_2024.csv.gz \
  --source meteo_des_forets \
  --manifeste datasets/public/meteo_des_forets/manifest.json
```

Les fichiers de cet exemple sont dans la PR #3, pas encore sur `main`.

Manifestes acceptés, un seul format par fichier (sinon refus) :

| Format | Source | Lecture |
|---|---|---|
| `{"extractions": [{"fichier", "sha256"}]}` | MDF, BDIFF | Nom de fichier, séparateurs `/` ou `\` |
| `{"sorties_sha256": {"nom.csv": "<sha256>"}}` | COG INSEE (PR #30) | Adaptateur : même contrôle, même journal |

Sont refusés : une **clé JSON répétée** à n'importe quel niveau (dès le parsing : sinon la dernière valeur écraserait silencieusement les autres, y compris dans `sorties_sha256`), les deux formats ensemble, aucun des deux, un nom de fichier répété (même dans des dossiers différents), une entrée qui n'est pas un objet, une empreinte qui n'est pas un SHA-256 hexadécimal. Une extraction sans `sha256` reste lisible et son fichier est rejeté au chargement.

Une ligne de journal par tentative, dans `data/raw/_journal/chargements.jsonl`, **validée à chaque lecture** (champs exacts, types, domaines, cohérence statut / empreinte / chemin) :

| Champ | Sens |
|---|---|
| `id_chargement`, `horodatage_utc` | Identité de la tentative |
| `source`, `fichier` | Nom logique et nom du fichier, sans chemin local |
| `sha256`, `octets` | `null` si le fichier n'a pas pu être lu (absent ≠ vide) |
| `statut` | `CHARGE`, `DEJA_PRESENT`, `REJETE`, `ECHEC` |
| `integrite` | `CONFORME`, `ECHEC`, `NON_CONTROLEE` |
| `motif`, `chemin_brut` | Explication et emplacement relatif |

| Situation | Résultat |
|---|---|
| Nouveau contenu | `CHARGE` ; les versions précédentes restent |
| Même contenu, même nom | `DEJA_PRESENT` ; aucune écriture de donnée |
| Empreinte différente, fichier absent du manifeste, fichier vide | `REJETE` ; aucune copie |
| Coupure pendant l'écriture | `ECHEC` ; pas de fichier partiel ; la relance suffit |
| Copie présente sans ligne `CHARGE` | `CHARGE` avec motif de reprise |
| Copie brute altérée | `ECHEC` ; jamais écrasée |
| Journal illisible ou de schéma invalide (ligne terminée) | Arrêt avant tout chargement, avec le numéro de ligne |
| Dernière ligne de journal tronquée (coupure pendant l'écriture, y compris au milieu d'un caractère UTF-8) | Les lignes valides précédentes sont lues et conservées octet pour octet, sans erreur de décodage ; seul le fragment final est isolé dans `_journal/fragments_interrompus.txt` (octets conservés tels quels), le journal est tronqué à la dernière ligne complète et le chargement se poursuit |
| Ligne terminée par une fin de ligne mais non UTF-8, ou avec une clé répétée | Arrêt avant tout chargement, avec le numéro de ligne ; aucune réparation automatique |
| Verrou `_journal/.verrou` présent | Refus (`VerrouPris`, code 1) ; rien n'est écrit ; le verrou n'est jamais supprimé automatiquement |

**Sérialisation.** Un chargement prend le verrou par création exclusive du fichier `_journal/.verrou`, le libère à la fin (succès ou erreur) et ne l'attend pas : un second chargement simultané est refusé. Après un arrêt brutal du processus, le verrou reste ; l'opérateur vérifie qu'aucun chargement ne tourne puis supprime le fichier. Le verrou protège un même système de fichiers local, pas un partage réseau.

**Promotion vers Staging.** `controler_promotion(chemin, zone)` est l'unique porte de sortie de la couche brute : elle exige que la copie ait bien l'empreinte de son dossier et qu'une ligne `CHARGE` ou `DEJA_PRESENT` soit `CONFORME`. Une entrée `NON_CONTROLEE` est refusée ; elle devient promouvable si le même fichier est rechargé avec son manifeste. Le code de sortie `2` signale cet état.

**Erreurs.** Les messages et le journal ne contiennent que le nom du fichier concerné, jamais le chemin local.

Codes de sortie, comme les contrôles qualité existants : `0` conforme, `1` rejet, échec, verrou pris ou entrée invalide, `2` intégrité non contrôlée.

Une empreinte conforme prouve que le fichier est celui du manifeste, **pas** que son téléchargement initial était authentique (réserve TLS BDIFF).

**Limites :** verrou local seulement (pas de reprise automatique d'un verrou orphelin) ; journal local, non partagé entre membres ; une ligne corrompue au milieu du journal demande une réparation manuelle ; aucun contrôle du contenu métier à ce stade.

## 4. Couche consolidée (météo implémentée, reste proposé)

### 4.1 Table `prevision_meteo` (implémentée)

```sh
python scripts/consolider_meteo.py data/raw/meteo_des_forets/<sha256>/mdf_2024.csv.gz [...] \
  --zone-brute data/raw --sortie data/processed/meteo
```

- **Grain historique et clé :** département × horodatage de référence UTC × échéance (`J+1`, `J+2`). Une ligne source donne deux lignes. Plusieurs versions de prévision d'un même jour de validité (horodatages de référence différents) **coexistent** ; deux lignes de même identité (département, horodatage, échéance) dans deux extractions sont refusées, même identiques. La règle de sélection de la version utilisée par les KPI n'est pas définie ici : elle est à fixer avec Ludovic (voir le contrat PostgreSQL, § 3).
- **Colonnes :** `departement` (texte), `num_dep_source` (code brut), `source_row_number` (ligne de l'archive, identique pour J+1 et J+2), `date_source` (valeur d'origine), `date_reference`, `horodatage_reference_utc`, `echeance`, `date_validite_calculee`, `niveau`, `source_year` (lu dans le manifeste de collecte via `--manifeste`, vide sinon), `fichier_source`, `sha256_source` (extraction d'origine), `source_payload` (JSON canonique des colonnes d'origine) et `payload_sha256`. Le manifeste Staging expose aussi le périmètre du premier chargement SQL (`perimetre_sql` : 13 départements d'Occitanie, lignes dans et hors périmètre) ; le Staging reste national. Chargement dans PostgreSQL : voir [chargeur-postgresql.md](chargeur-postgresql.md).
- **Transformations :** séparateur détecté, alias `dep_nom`, code département sur 2 caractères, date de validité = date de référence + 1 ou + 2 jours. Les 96 départements sont conservés.
- **Portes bloquantes, dans l'ordre :** (1) promotion : `controler_promotion` de la couche brute, une entrée `NON_CONTROLEE` ou altérée est refusée ; (2) structure : archive non vide, en-tête valide et sans doublon (`date`, `num_dep`, `niveau_j1`, `niveau_j2`), lignes de même largeur que l'en-tête, au moins une ligne de données, au moins un fichier ; (3) contrôles MDF de `controler_qualite_mdf.py` (MDF-01, 03, 04, 05, 06), appelés sans les dupliquer ; (4) validité de chaque ligne pour **tous** les départements : date lisible avec fuseau, code parmi les 96 départements métropolitains (`01`-`19`, `21`-`95`, `2A`, `2B`), niveau présent de 1 à 4 ; (5) couverture : au sein d'un fichier, chaque département a les mêmes dates ; (6) unicité de l'identité de prévision entre fichiers.
- **Absence :** un niveau vide est rejeté, jamais converti en zéro.
- **Échec :** rien n'est écrit sauf `_rejets/dernier_rejet.json` (motifs, et pour chaque ligne rejetée : fichier, empreinte, numéro de ligne, département, champ, valeur, motif). La dernière table valide reste identique ; le rapport disparaît après un lot valide. Code de sortie 1.
- **Publication groupée :** table et manifeste sont préparés (`.nouveau`) et vérifiés, la version en place est sauvegardée (`.precedent`), puis les deux fichiers sont remplacés ; au moindre échec (testé par une coupure simulée au remplacement du manifeste) la version précédente est restaurée, table et manifeste identiques au dernier lot valide. Un arrêt brutal est réparé au lancement suivant : lot en place cohérent, sauvegardes supprimées ; incohérent, sauvegardes restaurées ; incohérent avec sauvegarde incomplète, refus de deviner (intervention manuelle). Mécanisme inspiré de `publish_batch` de la PR #30, au niveau fichier parce que le dossier de sortie contient aussi le verrou et les rejets.
- **Lacunes calendaires :** une période sans date entre deux dates de référence est **listée** (`metriques.lacunes_calendaires`, avec `periodes_couvertes`), non bloquante car la saison est discontinue, jamais comblée et jamais lue comme zéro.
- **Dates :** `horodatage_reference_utc` conserve l'horodatage en UTC ; `date_reference` est sa date UTC. La date civile métier est celle d'Europe/Paris (UTC+1 ou +2) : elle peut différer pour un horodatage à partir de 22 h UTC, compté dans `metriques.horodatages_apres_22h_utc` (aucune conversion appliquée). Les horodatages sont aussi résumés par heure UTC (`metriques.heures_utc`).
- **Déterminisme :** mêmes entrées, mêmes octets, quel que soit l'ordre des fichiers ; aucune date d'exécution. Une relance identique renvoie `INCHANGE`.
- **Lignage et métriques :** `prevision_meteo.manifest.json` donne les empreintes SHA-256 des entrées et de la sortie, et les métriques du lot (lignes source et sortie, départements, plage de dates, effectifs par niveau et échéance).

Essai sur les 3 archives réelles (MDF 2024 à 2026) : 71 232 lignes, 96 départements, clés uniques, même empreinte de sortie sur deux zones distinctes. Couverture rectangulaire (96 départements, mêmes dates dans chaque fichier). Périodes couvertes : 03/06-30/09/2024, 03/06-30/09/2025, 28/05-05/10/2026 ; deux lacunes hors saison (245 et 239 jours) listées dans le manifeste. Heures de référence : 16 h UTC en 2024 (11 520 lignes source), 14 h UTC en 2025 et 2026 (24 096) ; aucun horodatage à partir de 22 h UTC ; aucune version multiple d'un même jour de validité. Les horodatages de référence observés sont à 14 h et 16 h UTC. Essai refait avec la porte de promotion (archives chargées avec leur manifeste) : mêmes 71 232 lignes, relance `INCHANGE` ; la même archive chargée sans manifeste est refusée (code 1, aucune table).

**Limites :** les contrôles MDF ne portent que sur l'Occitanie, d'où la validation du niveau ajoutée pour les autres départements ; `date_reference` est la date UTC de la colonne `date`, supposée être la date de référence Météo-France (MDF-10 non confirmé) ; pas de journal de chargement propre à cette couche (le manifeste fait office de lignage) ; le verrou `<sortie>/.verrou` couvre la publication complète du lot (table, manifeste, rapport de rejets) et refuse une seconde exécution (`VerrouPris`, code 1), mais il est local et ne se reprend pas seul après un arrêt brutal.

### 4.2 Tables COG INSEE `commune_cog`, `departement_cog`, `mouvement_commune` (implémentées)

```sh
python scripts/ingerer_brut.py datasets/public/insee_cog_2025/*.csv --source insee_cog \
  --manifeste datasets/public/insee_cog_2025/manifest.json --zone data/raw
python scripts/consolider_cog.py datasets/public/insee_cog_2025/manifest.json \
  --zone-brute data/raw --source insee_cog --sortie data/processed/insee_cog
```

- **Lot complet ou refusé :** le manifeste de la collecte (`sorties_sha256`, PR #30) désigne les cinq fichiers par nom et empreinte ; chacun doit être dans `data/raw/insee_cog/<sha256>/<fichier>` et promouvable (`CONFORME`). Un fichier manquant, altéré ou `NON_CONTROLEE`, un fichier inattendu, ou un lot sans mouvements, écarts, deux millésimes de communes et départements refuse tout le lot. Le manifeste lui-même n'est **pas promu** (aucune empreinte attendue pour lui) : son SHA-256 est déclaré dans le manifeste Staging.
- **Grains et clés :** `commune_cog` = millésime × code commune ; `departement_cog` = millésime × code département ; `mouvement_commune` = date d'effet × code de mouvement × (type, code) avant × (type, code) après.
- **Codes en texte :** `09001` reste `09001`, `09` reste `09`. Une commune disparue (par exemple `09287`) reste dans son millésime d'origine et n'existe pas dans le suivant ; le code historique n'est jamais réécrit. Les mouvements portent `millesime_avant` / `millesime_apres` (millésimes du fichier source), `date_effet` (date ISO) et les deux extrémités, y compris les communes déléguées (`COMD`).
- **Portes bloquantes :** en-têtes exacts ; lignes complètes ; code commune `\d{2}\d{3}` (ou `2A`/`2B`) cohérent avec son département ; département dans les 13 d'Occitanie ; région `76` ; type `COM` ; libellé non vide ; date d'effet ISO réelle ; type de mouvement connu ; tables non vides ; unicité des clés ; chaque millésime couvre les 13 départements ; effectifs par département égaux à ceux du manifeste ; fichier des écarts égal à son **recalcul** depuis les deux millésimes ; mouvements non vides si des écarts existent.
- **Publication, verrou, récupération :** mêmes mécanismes que la météo (lot de quatre fichiers : trois tables et `cog.manifest.json`, restauration au moindre échec, réparation d'un arrêt brutal, rapport `_rejets/dernier_rejet.json`).
- **Lignage :** chaque ligne porte `ligne_source`, `fichier_source`, `sha256_source`. Le manifeste Staging donne les empreintes source et sortie, les effectifs par millésime et par département, le nombre de mouvements par code et les écarts.

Essai sur le lot réel (PR #30, collecté le 27/11/2026) : 4 453 communes en 2024, 4 446 en 2025, 13 départements, 26 mouvements (code 32 : 24, code 10 : 1, code 50 : 1) ; écarts recalculés : 1 apparu, 6 modifiés, 8 disparus, identiques au fichier fourni ; relance `INCHANGE`.

**Limites :** la cohérence des mouvements avec les écarts n'est pas vérifiée (un mouvement non lié à un écart n'est pas signalé) ; le raccord **annuel** (code 2024 → code 2025 par millésime) et le raccord **à date** (selon `date_effet`) ne sont pas encore des tables de jointure : seules les données sont normalisées ; seuls les types `COM`, `COMD`, `COMA`, `ARM` sont acceptés pour les mouvements ; le filtre régional est celui de la collecte (région 76, type `COM`) et n'est pas revérifié contre la source INSEE.

### 4.3 Autres tables (proposées)

| Table | Grain et clé | Transformations | Porte de qualité |
|---|---|---|---|
| `evenement_feu` | année × numéro BDIFF | Préambule retiré, codes en texte, surfaces en m² | `controler_qualite_bdiff.py` (PR #31) |

Un contrôle bloquant en échec interdit la publication de la table ; la dernière version valide reste en place et le journal le signale. Chaque table porte l'empreinte du fichier brut d'origine (lignage).

`date_validite` suppose que la colonne `date` est la date de référence Météo-France. Cette hypothèse reste **non confirmée** (MDF-10).

## 5. Contrats de jointure (réponse proposée à la PR #31)

| Contrat | Proposition pipeline |
|---|---|
| REF-01 | Joindre chaque feu au COG de **son année** ; publier le taux de raccordement et la liste des non raccordés ; aucune correction silencieuse |
| JNT-01 | Agréger les feux au grain département × jour **avant** la jointure ; clé météo unique (département, date de validité, échéance) ; comparer les effectifs avant et après |
| JNT-02 | `0` feu seulement si la période est couverte par l'export ; sinon `null`. Hors saison météo : « non publié », distinct d'une lacune |

Sorties d'audit de chaque jointure : lignes en entrée et en sortie, non raccordés de chaque côté, empreintes des entrées.

## 6. Ordre de réalisation

| Étape | Contenu | Dépend de |
|---|---|---|
| 1 | Couche brute et journal | — (cette contribution) |
| 2 | `.gitattributes`, CI de tests sur `pull_request` | — |
| 3 | Consolidation météo | Fait ; revue de la couche brute (étape 1) |
| 4 | Consolidation BDIFF et COG | PR #31, PR #30, #5, #8 |
| 5 | Jointures, couche analytique, commande unique de bout en bout | #6, #9, #16 |

Le #15 reste **ouvert** : les étapes 1, 2 et 3 sont couvertes, pas les suivantes.

## 7. Choix techniques

Bibliothèque standard Python et fichiers, comme le reste du dépôt : les volumes sont de quelques mégaoctets. SQLite ou DuckDB pourront servir la couche analytique si le #16 le demande ; un orchestrateur (Airflow, dbt) n'est pas justifié aujourd'hui.
