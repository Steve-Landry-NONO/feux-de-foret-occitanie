# Dictionnaire physique initial — entrepôt PostgreSQL

**Version :** 0.1 — 2 décembre 2026  
**Tickets :** #39, #16, #6  
**Moteur :** PostgreSQL 16  
**Source du modèle :** PR #29, commit \`4eb95bf470031aabfdac76cf389acdc771e0878d\`, \`docs/modelisation/modele-decisionnel-v1-ludovic.md\`, sections 10.1 à 10.8. Seuls les éléments nécessaires au premier incrément sont repris ; aucun socle exploratoire de la PR #3 n'est importé.

## 1. Schémas

| Schéma | Usage | État |
|---|---|---|
| \`raw\` | Réservation pour l'atterrissage brut ; les fichiers originaux restent immuables à l'extérieur de PostgreSQL | Schéma créé, tables à arbitrer avec le pipeline |
| \`stg\` | Contrat d'échange normalisé | Deux tables créées |
| \`dw\` | Dimensions et faits historisés | Premier incrément créé |
| \`mart\` | Vues analytiques Q2–Q3 | Première vue créée |
| \`infra\` | Journal des migrations | Initialisé par le lanceur |

## 2. Dimensions

| Table | Grain / clé métier | PK | Attributs / contraintes essentielles |
|---|---|---|---|
| \`dw.dim_source\` | Un jeu de données et un périmètre logique identifié ; \`source_code\` | \`source_sk\` | Code unique, producteur, diffuseur, URL catalogue, référence de licence |
| \`dw.dim_extraction\` | Un fichier/lot, année et périmètre ; SHA-256 + \`scope_hash\` | \`extraction_sk\` | FK source ; complétude complete/partial/unknown ; statut TLS ; version parseur ; métadonnées JSONB |
| \`dw.dim_extraction_reference\` | Une photographie de référence par source × année × périmètre | PK composite | FK composite vers extraction ; trigger refuse une extraction non complète |
| \`dw.dim_date\` | Une date civile | \`date_key\` (DATE) | Année, mois, jour, trimestre, jour ISO ; fonction d'alimentation d'intervalle |
| \`dw.dim_departement\` | Une version temporelle d'un département | \`departement_sk\` | Code texte, libellé, région, [valid_from, valid_to), version courante ; exclusion GiST anti-chevauchement |

## 3. Tables de staging

| Table | Grain | Clé d'unicité | Usage |
|---|---|---|---|
| \`stg.bdiff_event\` | Événement BDIFF dans une extraction | extraction × année × numéro source | Ligne parsée, code département/INSEE brut, date d'alerte, payload et hash |
| \`stg.mdf_prevision\` | Département × date de validité × échéance × extraction | extraction × département × validité × échéance | Prévision, date de référence, niveau 1–4 et payload |

Les chargeurs Python ne sont pas développés dans cette PR : le contrat doit être validé avec Stéphane pour éviter deux mécanismes concurrents.

## 4. Faits

| Table | Grain | PK technique | Unicité métier | Mesures / traçabilité |
|---|---|---|---|---|
| \`dw.f_bdiff_event_version\` | Événement source × extraction | \`event_version_sk\` | source × année × numéro × extraction | Codes source, date première alerte, payload JSONB, hash métier, FK source/extraction/département/date |
| \`dw.f_prevision_danger\` | Département × date validité × échéance × extraction | \`prevision_sk\` | département × date validité × échéance × extraction | Niveau 1–4, date de référence, extraction, FK département et dates |

\`F_JOUR_FEU\` n'est pas dupliquée physiquement dans ce premier incrément : \`dw.v_jour_feu_reference\` agrège les événements de la seule photographie BDIFF sélectionnée. Cela évite de maintenir un second fait dérivé sans besoin immédiat.

## 5. Vues

| Vue | Grain | Règle |
|---|---|---|
| \`dw.v_bdiff_event_reference\` | Une version d'événement dans la photographie complète sélectionnée | Jointure explicite à \`dim_extraction_reference\` |
| \`dw.v_jour_feu_reference\` | Département × date locale de première alerte | Nombre d'événements distincts, pas somme des versions |
| \`dw.v_prevision_danger_reference\` | Département × date de validité × échéance | Prévisions issues de l'extraction météo complète de référence |
| \`mart.v_q2_q3_j1_j2\` | Année × territoire × horizon × seuil | Cohorte limitée aux jours où J+1 ET J+2 existent ; seuils 2, 3, 4 |

La vue Q2–Q3 expose le nombre de jours éligibles, jours avec feu observé, jours de surveillance, jours avec feu couverts, jours non couverts, jours de surveillance sans feu observé, taux de couverture et taux de mobilisation. Le proxy de coût reste la journée-département, sans montant monétaire.

## 6. Dépendances non intégrées

- \`DIM_COMMUNE\` SCD2, instantanés COG et mouvements : dépendance PR #30 de Maeva ; ne pas coder une correspondance territoriale fictive.
- \`F_FEU_ANNEE\` : nécessite le COG communal validé et les clés historiques.
- \`F_SURFACE_FORET\` : dépend d'une source IGN identifiée, licenciée et profilée.
- \`DIM_CENTRE\`, \`DIM_RESSOURCE\`, \`F_INTERVENTION\`, \`F_ENGAGEMENT\` : dépendent de sources SDIS autorisées et d'identifiants vérifiés.
- Q5–Q6 réels : non calculables sans ces sources ; aucune fixture n'est injectée dans les tables analytiques.

## 7. Points de conception à revoir

- La correspondance des archives météo \`date\` avec \`Reference_time\` reste une réserve métier.
- Les codes département et INSEE restent des chaînes afin de préserver les zéros initiaux et codes spéciaux.
- Les codes COG historiques restent conservés dans les faits ; les mouvements ne sont jamais joints directement aux faits.
- Les périodes territoriales utilisent des intervalles semi-ouverts [début, fin[.
