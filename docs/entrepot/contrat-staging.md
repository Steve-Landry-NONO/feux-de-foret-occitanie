# Contrat SQL commun — ingestion vers entrepôt

**Ticket :** #39 (socle), #16 (entrepôt historisé)  
**Responsabilités proposées :** Stéphane pilote collecte, parsing et chargement du staging ; Ludovic pilote dimensions, faits, clés, contraintes, vues et règles analytiques.  
**Statut :** proposition technique à valider conjointement avant le premier chargement réel.

## 1. Architecture et frontières

| Couche | Schéma / support | Responsabilité | Règle |
|---|---|---|---|
| Brut | Fichiers source immuables et manifestes ; schéma réservé \`raw\` | Ingestion (Stéphane) | Conserver octets, URL, date, SHA-256, filtres, licence et preuve TLS. Pas de correction silencieuse. |
| Staging | \`stg\` | Interface SQL commune | Données parsées, typées, une ligne par observation source ; rejouable et isolé par \`extraction_sk\`. |
| Entrepôt | \`dw\` | Modèle (Ludovic) | Dimensions conformes, versions élémentaires et clés résolues. |
| Restitution | \`mart\` | Modèle/KPI (Ludovic) | Vues analytiques sur les seules extractions de référence complètes. |

Le présent incrément ne crée aucun deuxième chargeur Python. Les tables \`stg.bdiff_event\` et \`stg.mdf_prevision\` sont le contrat d'interface ; Stéphane conserve le pilotage des scripts d'ingestion. Le SQL de migration et les vues ne téléchargent aucune source.

## 2. Ordre de chargement

1. Créer \`dw.dim_source\` : codes canoniques proposés \`BDIFF_OFFICIEL_OCCITANIE_TYPE_F\` et \`MDF_ARCHIVES_OCCITANIE\`.
2. Créer \`dw.dim_extraction\` avant tout dépôt en staging : une ligne par fichier/lot, avec année source, empreinte du fichier, hash de périmètre, URL, date de collecte, version du parseur, complétude et statut TLS.
3. Sélectionner une extraction de référence uniquement après contrôle de complétude, par insertion dans \`dw.dim_extraction_reference\`. Le trigger refuse les extractions partielles ou inconnues.
4. Alimenter \`dw.dim_date\` avec \`dw.ensure_date_range(date_min, date_max)\`.
5. Résoudre chaque code département à une et une seule version de \`dw.dim_departement\` sur la date métier. Les non-raccordés vont en quarantaine ; pas de rattachement arbitraire à la version courante.
6. Charger les lignes normalisées dans \`stg\`, puis contrôler cardinalités et unicités.
7. Insérer les faits dans \`dw\` dans une transaction idempotente.
8. Exécuter les contrôles de rapprochement avant d'exposer les vues \`mart\`.

## 3. Contrat BDIFF — \`stg.bdiff_event\`

| Colonne | Type | Obligatoire | Sens |
|---|---|---:|---|
| \`extraction_sk\` | BIGINT | oui | Extraction déjà enregistrée dans \`dw.dim_extraction\` |
| \`source_year\` | SMALLINT | oui | Année de l'archive / événement selon le manifeste |
| \`source_row_number\` | BIGINT | oui | Numéro de ligne source, stable dans l'extraction |
| \`numero_source\` | TEXT | oui | Identifiant événement source, conservé en texte |
| \`code_departement_source\` | VARCHAR(3) | oui | Code brut, zéros initiaux conservés |
| \`code_insee_source\` | VARCHAR(5) | non | Code commune brut ; NULL si absent, jamais inventé |
| \`date_premiere_alerte\` | DATE | oui | Date locale de première alerte |
| \`source_payload\` | JSONB | oui | Colonnes source retenues, sans métadonnées de chargement |
| \`payload_sha256\` | CHAR(64) | oui | Hash de la représentation canonique du payload |

**Unicité dans une extraction :** \`(extraction_sk, source_year, numero_source)\`. Une collision est une erreur bloquante, pas un doublon à éliminer automatiquement. \`payload_sha256\` doit être stable pour une même représentation canonique.

## 4. Contrat météo — \`stg.mdf_prevision\`

| Colonne | Type | Obligatoire | Sens |
|---|---|---:|---|
| \`extraction_sk\` | BIGINT | oui | Extraction enregistrée |
| \`source_year\` | SMALLINT | oui | Millésime de l'archive |
| \`source_row_number\` | BIGINT | oui | Ligne source |
| \`code_departement_source\` | VARCHAR(3) | oui | Code département texte |
| \`date_reference\` | DATE | oui | Champ date des archives, sous réserve de corroboration avec Reference_time |
| \`date_validite\` | DATE | oui | Jour visé par la prévision |
| \`echeance\` | VARCHAR(3) | oui | J+1 ou J+2 |
| \`niveau_danger\` | SMALLINT | oui | Niveau de 1 à 4 |
| \`source_reference_at\` | TIMESTAMPTZ | non | Horodatage producteur s'il existe réellement |
| \`source_payload\` | JSONB | oui | Colonnes source retenues |

La contrainte proposée impose \`date_validite = date_reference + 1\` pour J+1 et \`+ 2\` pour J+2. C'est l'hypothèse déjà employée dans les calculs historiques ; elle doit rester explicitement signalée tant que le champ d'archive \`date\` n'est pas formellement rapproché de \`Reference_time\`.

**Unicité :** \`(extraction_sk, code_departement_source, date_validite, echeance)\`. Une ligne par département, jour de validité et échéance dans une extraction.

## 5. Règles de transaction et de reprise

- Une extraction est créée une fois, avec une clé d'identification et un périmètre stables.
- Un rejeu du même fichier/SHA-256 et du même périmètre est idempotent.
- Une extraction nouvelle est conservée comme nouvelle photographie ; les faits historiques ne sont jamais écrasés.
- Un lot partiel ou de complétude inconnue ne peut pas devenir la référence analytique.
- Le passage staging → entrepôt est atomique : soit les lignes et les contrôles passent ensemble, soit la transaction est annulée.
- Les erreurs de parsing, clés inconnues, doublons et lignes rejetées sont comptabilisées et conservées dans le journal d'ingestion par le pipeline.
- La sélection de la photographie complète se fait au niveau source × année × périmètre, jamais par un \`MAX(extraction_sk)\` indépendant pour chaque événement.

## 6. Points à confirmer avec Stéphane

1. Identifiant d'extraction partagé : usage direct de \`extraction_sk\` après création par le pipeline, ou table de correspondance technique côté ingestion.
2. Convention de calcul du hash de périmètre (\`scope_hash\`) et du payload canonique.
3. Noms exacts des colonnes et format des codes dans les fichiers BDIFF officiels.
4. Provenance et schéma exact des archives météo, notamment date de référence.
5. Gestion des quarantaines et journal de lignes rejetées.
6. Qui exécute la transaction finale staging → \`dw\`, avec quel contrat d'idempotence.
7. Contrat de disponibilité des fichiers bruts sur main ou via artefacts/branche source ; le dépôt main actuel ne contient pas les ZIP BDIFF ni les archives météo du lot exploratoire.

**Aucun chargement réel n'est réputé validé avant accord écrit sur ces points et preuve d'une exécution reproductible.**
