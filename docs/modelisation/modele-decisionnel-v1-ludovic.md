# Proposition de modèle décisionnel V1 — ticket #6

**Auteur :** Ludovic Tuekam — référent modèle décisionnel  
**Statut :** proposition de conception à relire par l'équipe ; non approuvée et non destinée à une mise en production.  
**Périmètre :** questions Q1 à Q6 du cas pédagogique SDIS 31, avec comparaison Occitanie lorsque les sources le permettent.  
**Dépendances :** spécification V1, README, glossaire, fiches BDIFF et Météo des forêts, résultats Q2–Q3 et PR #3.

## 1. Principes de modélisation

1. Définir le grain avant les clés, les relations et les mesures.
2. Séparer les faits incendie, prévision, surface forestière, intervention et engagement de moyens : ils n'ont pas le même grain.
3. Conserver les dates de référence, dates de validité et échéances météo comme des notions distinctes.
4. Conserver les extractions et leurs empreintes ; une correction de source ne doit pas écraser l'historique.
5. Ne pas joindre deux tables de faits directement sans passer par des dimensions conformes et sans vérifier la cardinalité.
6. Ne jamais dupliquer une prévision départementale sur les communes du département.
7. Distinguer zéro, absence d'observation, donnée inconnue et donnée hors période de publication.
8. Ne pas déclarer les données Q5–Q6 disponibles tant que l'accès aux sources opérationnelles SDIS n'est pas établi.

## 2. UML conceptuel

Le diagramme représente les objets métier et les liens candidats. Les liens en pointillés restent des hypothèses tant qu'une clé commune n'a pas été vérifiée.

~~~mermaid
classDiagram
 direction LR
 class Source {
  +id_source
  +producteur
  +diffuseur
  +licence
  +url_catalogue
 }
 class Extraction {
  +id_extraction
  +date_collecte_utc
  +empreinte_sha256
  +url_ressource
  +statut_validation
 }
 class Departement {
  +code_departement
  +libelle
  +millesime
 }
 class Commune {
  +code_insee
  +libelle
  +millesime_cog
  +date_debut_validite
  +date_fin_validite
 }
 class Jour {
  +date_civile
  +annee
  +mois
  +saison
 }
 class Incendie {
  +id_incendie_source
  +date_premiere_alerte
  +surface_parcourue_m2
  +type_feu
 }
 class PrevisionDanger {
  +date_reference_source
  +date_validite
  +echeance
  +niveau_danger
 }
 class SurfaceForet {
  +surface_forestiere_km2
  +millesime
  +source_mesure
 }
 class Intervention {
  +id_intervention
  +date_alerte
  +date_premiere_arrivee
  +centre
 }
 class Engagement {
  +id_engagement
  +type_engin
  +competence
  +debut_engagement
  +fin_engagement
 }
 class Scenario {
  +id_scenario
  +seuil
  +horizon
  +version_regle
 }
 Source "1" --> "0..*" Extraction : publie
 Extraction "1" --> "0..*" Incendie : trace
 Extraction "1" --> "0..*" PrevisionDanger : trace
 Departement "1" --> "0..*" Commune : contient
 Departement "1" --> "0..*" PrevisionDanger : niveau departemental
 Departement "1" --> "0..*" Incendie : localisation agregee
 Commune "1" --> "0..*" Incendie : localisation source
 Commune "1" --> "0..*" SurfaceForet : mesure
 Jour "1" --> "0..*" Incendie : date alerte
 Jour "1" --> "0..*" PrevisionDanger : date validite
 Incendie "0..*" ..> "0..*" Intervention : lien a confirmer
 Intervention "1" --> "0..*" Engagement : mobilise
 Scenario "1" --> "0..*" PrevisionDanger : applique regle
~~~

**Règle de prudence :** l'association Incendie–Intervention n'est pas une relation acquise. Elle nécessite un identifiant commun vérifié ou une méthode de rapprochement géotemporel approuvée et auditée. Une simple proximité de dates et de communes ne suffit pas à affirmer qu'une intervention correspond à un feu.

## 3. Flux brut → transformation → décision

~~~mermaid
flowchart TD
 A[Sources publiques et sources SDIS autorisees] --> B[Extraction versionnee]
 B --> C[Manifestes : URL, date, licence, SHA-256]
 C --> D[Profilage : schema, grain, periode, couverture]
 D --> E{Qualite et cles admissibles ?}
 E -- Non --> F[Quarantaine ou indicateur non calculable]
 E -- Oui --> G[Normalisation des dates et codes]
 G --> H[Dedoublonnage selon identifiants documentes]
 H --> I[Agregation au grain cible]
 I --> J[Tests de cardinalite et de non-multiplication]
 J --> K[Tables de faits historisees et dimensions conformes]
 K --> L[Calculs Q1 a Q6 et scenarios]
 L --> M[Restitution avec denominateurs, exclusions et limites]
 F --> M
~~~

Une jointure n'est publiée que si le grain, les clés, la cardinalité attendue, les doublons et les non-raccordés sont documentés.

## 4. Schéma décisionnel — constellation de faits

Le modèle est une constellation : plusieurs tables de faits partagent les mêmes dimensions conformes.

~~~mermaid
erDiagram
 DIM_DEPARTEMENT ||--o{ F_PREVISION_DANGER : departement
 DIM_DATE ||--o{ F_PREVISION_DANGER : validite
 DIM_DATE ||--o{ F_PREVISION_DANGER : reference
 DIM_ECHEANCE ||--o{ F_PREVISION_DANGER : horizon
 DIM_EXTRACTION ||--o{ F_PREVISION_DANGER : provenance

 DIM_DEPARTEMENT ||--o{ F_JOUR_FEU : departement
 DIM_DATE ||--o{ F_JOUR_FEU : jour_feu
 DIM_EXTRACTION ||--o{ F_JOUR_FEU : provenance

 DIM_COMMUNE ||--o{ F_FEU_ANNEE : commune
 DIM_ANNEE ||--o{ F_FEU_ANNEE : annee
 DIM_EXTRACTION ||--o{ F_FEU_ANNEE : provenance

 DIM_COMMUNE ||--o{ F_SURFACE_FORET : commune
 DIM_ANNEE ||--o{ F_SURFACE_FORET : millesime
 DIM_EXTRACTION ||--o{ F_SURFACE_FORET : provenance

 DIM_DEPARTEMENT ||--o{ F_SCENARIO_SURVEILLANCE : departement
 DIM_DATE ||--o{ F_SCENARIO_SURVEILLANCE : validite
 DIM_ECHEANCE ||--o{ F_SCENARIO_SURVEILLANCE : horizon
 DIM_SCENARIO ||--o{ F_SCENARIO_SURVEILLANCE : scenario

 DIM_CENTRE ||--o{ F_INTERVENTION : centre
 DIM_DATE ||--o{ F_INTERVENTION : alerte
 DIM_DATE ||--o{ F_INTERVENTION : arrivee

 DIM_INTERVENTION ||--o{ F_ENGAGEMENT : intervention
 DIM_RESSOURCE ||--o{ F_ENGAGEMENT : ressource
 DIM_DATE ||--o{ F_ENGAGEMENT : debut
 DIM_DATE ||--o{ F_ENGAGEMENT : fin
~~~

### 4.1 Dimensions conformes

| Dimension | Clé technique | Attributs utiles | Historisation |
|---|---|---|---|
| DIM_DATE | date_key | date civile, année, mois, jour, saison | Calendrier stable ; rôle joué pour validité, référence, alerte, arrivée, début et fin |
| DIM_ANNEE | annee_key | année civile, année de campagne | Une ligne par année |
| DIM_DEPARTEMENT | departement_key | code département en texte, libellé, millésime | SCD2 si les attributs territoriaux évoluent |
| DIM_COMMUNE | commune_key | code INSEE en texte, libellé, département, millésime COG, validité | SCD2 ; ne pas fusionner deux millésimes sans table de correspondance |
| DIM_ECHEANCE | echeance_key | J+1 ou J+2, décalage en jours | Dimension statique |
| DIM_EXTRACTION | extraction_key | source, URL, date de collecte, SHA-256, statut TLS, version du traitement | Append-only ; une extraction n'est jamais écrasée |
| DIM_SCENARIO | scenario_key | seuil, horizon, version de règle, hypothèse, statut de validation | Nouvelle version à chaque changement de règle |
| DIM_CENTRE | centre_key | identifiant et libellé du centre, secteur | À construire uniquement avec une source SDIS autorisée |
| DIM_RESSOURCE | ressource_key | identifiant pseudonymisé, type d'engin, compétence, capacité | Historisation des changements de disponibilité et de caractéristiques |
| DIM_INTERVENTION | intervention_key | identifiant opérationnel, type, statut | À construire uniquement si les données sont accessibles et diffusable |

Les codes département et commune restent des chaînes : les zéros initiaux ne doivent jamais disparaître. Pour les communes, le code INSEE seul n'est pas toujours une clé historique suffisante ; le millésime COG et les dates de validité sont conservés.

### 4.2 Tables de faits et grains

| Fait | Grain exact — une ligne représente | Mesures principales | Questions |
|---|---|---|---|
| F_PREVISION_DANGER | Département × date de validité × échéance × date de référence / extraction | niveau de danger, indicateur de validité | Q2, Q3, Q4 |
| F_JOUR_FEU | Département × date de première alerte locale | nombre de feux type F distincts, indicateur jour avec feu, statut de couverture BDIFF | Q2, Q3, Q4 |
| F_FEU_ANNEE | Commune × année × extraction BDIFF | nombre de feux distincts, surfaces parcourues agrégées si pertinentes | Q1, Q4 |
| F_SURFACE_FORET | Commune × millésime forestier × source / extraction | surface forestière en km², statut de mesure | Q1, Q4 |
| F_SCENARIO_SURVEILLANCE | Département × date de validité × échéance × seuil × version de scénario | jour activé, jour avec feu couvert, jour activé sans feu observé | Q2, Q3, Q4 |
| F_INTERVENTION | Une intervention opérationnelle identifiée | délai alerte-arrivée, statut, secteur | Q5 |
| F_ENGAGEMENT | Une ressource engagée sur un intervalle d'intervention | début, fin, durée, type de moyen, compétence | Q6 |

**Point d'attention sur la prévision historisée :** la date de validité ne suffit pas à identifier une prévision. Il faut conserver la date de référence (heure de production) et l'extraction. Deux prévisions successives peuvent viser le même jour de validité ; elles ne doivent pas être fusionnées ou écrasées.

**Point d'attention sur l'incendie :** plusieurs événements le même jour dans un département donnent plusieurs incendies dans F_FEU_ANNEE, mais une seule journée avec feu dans F_JOUR_FEU. Ces mesures ne sont pas interchangeables.

### 4.3 Historisation

- **Sources et extractions :** conserver chaque extraction avec URL, horodatage, licence, empreinte SHA-256, résultat des contrôles et version du script.
- **Prévisions :** conserver les versions successives ; clé métier candidate = département + date de validité + échéance + date de référence. Une correction de prévision crée une nouvelle observation.
- **BDIFF :** conserver l'identifiant source de l'incendie et l'identifiant d'extraction. Une mise à jour de la base ne doit pas effacer l'état antérieur.
- **Communes :** historiser les libellés, rattachements et codes selon les millésimes COG (SCD type 2).
- **Surfaces forestières :** conserver le millésime et la source de mesure ; une surface inconnue n'est jamais remplacée par zéro.
- **Scénarios :** versionner le seuil, l'horizon et la règle ; un résultat ancien doit rester reproductible avec la version de scénario qui l'a produit.
- **Interventions et engagements :** conserver les horodatages originaux, le fuseau, les corrections et les statuts de qualité ; aucune donnée personnelle inutile dans le modèle analytique.

## 5. Registre des jointures

| Jointure candidate | Clés et cardinalité attendue | Statut observé | Risque principal | Contrôle obligatoire |
|---|---|---|---|---|
| Incendie → F_JOUR_FEU | département + date ; plusieurs incendies vers un jour (N:1) | Testé dans le script BDIFF : identifiants d'événements contrôlés puis agrégation département-jour | Compter les feux comme des journées | Comparer nombre d'événements et nombre de clés distinctes |
| F_JOUR_FEU → F_PREVISION_DANGER J+1 | département + date de validité + horizon J+1 + version de prévision ; au plus 1 prévision par clé sélectionnée | Test technique disponible ; alias date / Reference_time encore à confirmer | Décalage de date, doublons, mauvaise version | Vérifier la clé unique, la période et le nombre de non-raccordés |
| F_JOUR_FEU → F_PREVISION_DANGER J+2 | mêmes clés avec horizon J+2 | Test technique disponible ; alias date / Reference_time encore à confirmer | Mélanger J+1 et J+2 | Calculer séparément les ensembles puis leur intersection réelle |
| J+1 ↔ J+2 | département + date de validité | Intersection à documenter par le rapport d'audit dédié | Déduire l'intersection du minimum des effectifs | Publier A, B, A∩B, A privé de B et B privé de A |
| Commune → département | code département + millésime COG ; N:1 | À vérifier avec le référentiel INSEE | Mauvais rattachement historique | Contrôler les codes orphelins et les changements de communes |
| F_FEU_ANNEE → F_SURFACE_FORET | commune + année / millésime compatible ; 1:1 après contrôle | À vérifier ; source IGN et COG non profilées dans ce lot | Multiplier les feux ou utiliser une surface non comparable | Unicité commune-millésime, couverture et unité km² |
| F_INTERVENTION → incendie | identifiant source commun ; cardinalité à déterminer | Bloqué : identifiant commun non établi | Faux rapprochement d'une intervention à un feu | Ne pas joindre avant preuve d'identifiant ou protocole validé |
| F_ENGAGEMENT → intervention | identifiant intervention ; 1:N attendu | Non testé : données SDIS non accessibles/confirmées | Double compte des moyens et chevauchements d'intervalles | Unicité, intervalles, fuseau, ressources simultanément indisponibles |

### 5.1 Règles anti-duplication

1. Agréger les événements BDIFF au département × jour avant la jointure météo.
2. Vérifier l'unicité de la prévision par département × validité × échéance × référence retenue.
3. Sélectionner une échéance déterminée par le scénario ; ne pas choisir a posteriori J+1 ou J+2 selon le résultat le plus favorable.
4. Pour une comparaison commune, calculer explicitement l'intersection des couples département-jour disposant des deux échéances.
5. Contrôler le nombre de lignes avant et après chaque jointure ; toute multiplication inexpliquée bloque le KPI.
6. Ne pas relier directement deux faits à des grains différents ; agréger d'abord au grain commun ou utiliser une table de correspondance validée.

## 6. Traçabilité des questions Q1–Q6

| Question | Faits et dimensions | Mesure / formule proposée | Source attendue | État et limite |
|---|---|---|---|---|
| Q1 — Où prioriser les secteurs ? | F_FEU_ANNEE, F_SURFACE_FORET, DIM_COMMUNE, DIM_ANNEE | Feux distincts / (surface forestière en km² × années complètes observées) ; publier aussi le nombre brut de feux | BDIFF + IGN + INSEE COG | BDIFF disponible ; surfaces IGN et COG à collecter/profiler |
| Q2 — Quel seuil couvre les jours avec feu ? | F_JOUR_FEU, F_PREVISION_DANGER, DIM_ECHEANCE, DIM_SCENARIO | Numérateur : jours avec feu et niveau de l'horizon choisi ≥ seuil ; dénominateur : jours avec feu de la cohorte admissible, en affichant sa taille | BDIFF + archives Météo des forêts | Résultats exploratoires ; sémantique de la colonne d'archive date à confirmer |
| Q3 — Combien de jours de surveillance ? | F_PREVISION_DANGER, F_SCENARIO_SURVEILLANCE | Nombre de département-jours avec niveau ≥ seuil ; distinguer les jours avec feu observé et sans feu observé | Archives Météo des forêts + BDIFF | Proxy en journées-département ; pas de coût financier ni de preuve d'inefficacité |
| Q4 — Les résultats sont-ils stables ? | Faits Q1–Q3 + dimensions date, territoire, extraction | Recalcul des mêmes mesures par année, saison et territoire sur une fenêtre commune ; publier effectifs et exclusions | BDIFF, Météo des forêts, IGN, INSEE | Comparabilité à établir par source et millésime |
| Q5 — Quels sont les délais de première intervention ? | F_INTERVENTION, DIM_CENTRE, DIM_DATE | Délai = première arrivée − alerte ; médiane et P90 sur les interventions ayant deux horodatages valides ; publier n | Données opérationnelles SDIS autorisées | Accès et définition des horodatages non confirmés |
| Q6 — Les moyens couvrent-ils plusieurs départs simultanés ? | F_ENGAGEMENT, DIM_RESSOURCE, DIM_INTERVENTION, DIM_DATE | Par intervalle : besoin simulé − ressources disponibles, plafonné à zéro ; distinguer engins et compétences | Disponibilités et engagements SDIS | Données non confirmées ; les dates d'incendie seules ne mesurent pas la simultanéité |

## 7. Définitions de cohortes et d'indicateurs Q2–Q3

Pour une année donnée, toutes les clés sont des couples (département, jour) :

- **E** : journées départementales avec au moins un feu BDIFF type F.
- **A** : clés de E pour lesquelles J+1 est disponible.
- **B** : clés de E pour lesquelles J+2 est disponible.
- **I = A ∩ B** : clés de E disposant simultanément des deux échéances.
- **Jours feu hors cohorte** : nombre de clés de E privées de I. C'est un volume ; il n'a pas de dénominateur.
- **Taux de jours feu hors cohorte** : nombre de clés de E privées de I / nombre de clés de E. Dénominateur : toutes les journées départementales avec feu BDIFF.
- **Taux de couverture de cohorte feu** : nombre de clés de I / nombre de clés de E. Il mesure la part des journées avec feu qui entrent dans la cohorte commune.
- **Couverture conditionnelle au seuil s et horizon h** : nombre de clés de I dont le niveau prévu à l'horizon h est supérieur ou égal à s / nombre de clés de I. Le dénominateur est la cohorte commune avec feu, identique pour comparer les seuils et les horizons.
- **Taux de disponibilité météo global** : nombre de couples département-jour attendus avec les deux échéances valides / nombre de couples département-jour où la publication est attendue. Le calendrier attendu doit être défini à partir des règles officielles et de la période de publication ; il ne doit pas être remplacé par le seul intervalle min/max observé.

La définition complète et la preuve exécutable de A, B et A∩B sont publiées dans [l'audit d'intersection J+1/J+2](../resultats/intersection_j1_j2_feux.md), avec le détail des clés non communes dans le CSV associé.

## 8. Sources, statut et limites

| Source | Champs utiles observés / attendus | Usage | Limite à conserver |
|---|---|---|---|
| BDIFF officiel type F 2024–2025 | Année, Numéro, Département, Code INSEE, Date de première alerte, surfaces et dommages | Incendie, jour avec feu, Q1–Q4 | Manifeste : transport TLS initial non vérifié indépendamment |
| Météo des forêts 2024–2026 | Archive : date, num_dep, niveau_j1, niveau_j2, nom du département | Prévisions départementales, Q2–Q4 | La documentation producteur nomme Reference_time ; l'équivalence avec date reste à confirmer |
| INSEE COG | Codes, libellés, rattachements et millésimes | Conformation des communes et départements | Collecte officielle à finaliser |
| IGN | Surface forestière et millésime | Dénominateur Q1 | Ressource et méthode d'intersection géographique à profiler |
| SDIS 31 | Alertes, arrivées, interventions, centres, ressources et intervalles d'engagement | Q5–Q6 | Accès, autorisation, schéma et règles de diffusion non confirmés |

La documentation primaire Météo-France décrit une information départementale pour J+1 et J+2, diffusée à 17 h pendant la saison, et les niveaux 1 à 4. Elle précise aussi que le produit est destiné à la sensibilisation du public, et non à remplacer l'assistance opérationnelle spécialisée des SIS. Les scénarios Q2–Q3 restent donc pédagogiques.

Références : [documentation technique Météo-France — Météo des forêts](https://confluence-meteofrance.atlassian.net/wiki/spaces/OpenDataMeteoFrance/pages/874741792/Donn%2Bes%2Bexpertis%Bes) ; [explication Météo-France, mise à jour 23 juillet 2026](https://meteofrance.com/actualites/la-meteo-des-forets-sinformer-sur-le-danger-de-feux).

## 9. Checklist ticket #6

- [x] Diagramme conceptuel Mermaid et liens candidats.
- [x] Diagramme du flux brut → transformation → décision.
- [x] Constellation de faits et dimensions avec grains explicités.
- [x] Historisation des sources, extractions, prévisions, territoires et scénarios.
- [x] Registre des jointures, cardinalités attendues, statuts et risques.
- [x] Traçabilité Q1–Q6 vers faits, mesures et sources.
- [ ] Faire relire les grains et cardinalités par Stéphane et Steve.
- [ ] Faire confirmer les définitions et les limites par Chantal.
- [ ] Finaliser les ressources INSEE/IGN et leur couverture.
- [ ] Confirmer l'accès et le schéma des données opérationnelles SDIS pour Q5–Q6.

**Aucune validation humaine n'est présumée.** Cette V1 est une proposition structurée à soumettre au groupe ; les points non vérifiés restent explicitement ouverts.


## 10. Corrections issues de la seconde revue — 28 novembre 2026

Cette section complète la proposition initiale sans effacer son historique. Elle traite les remarques de la seconde revue de la PR #29. Le modèle reste conceptuel/logique ; le schéma physique et son implémentation relèvent du ticket #16.

### 10.1 Fait élémentaire BDIFF avant toute agrégation

**Nouvelle table : F_BDIFF_EVENT_VERSION.**

- **Grain :** une version d'un événement BDIFF tel qu'il apparaît dans une extraction complète identifiée.
- **Clé primaire technique :** event_version_sk.
- **Clé métier de l'événement :** (source_code, annee_source, numero_source). Le script de profilage contrôle l'unicité de (Année, Numéro) dans chaque extraction annuelle ; cette clé doit rester surveillée à chaque nouvelle livraison.
- **Clé d'unicité de la version :** (source_sk, annee_source, numero_source, extraction_sk).
- **Clé de détection de changement :** event_payload_sha256, calculée sur une représentation canonique des colonnes source retenues, sans les métadonnées propres au chargement.
- **Clés étrangères :** source_sk → DIM_SOURCE, extraction_sk → DIM_EXTRACTION. commune_sk et departement_sk sont les clés territoriales résolues à la date de première alerte ; les codes bruts BDIFF restent également conservés.

Champs source minimum déjà identifiés dans le code : Année, Numéro, Département, Code INSEE, Date de première alerte. Les autres colonnes (surfaces, dommages, etc.) sont ajoutées après validation du schéma réel et de leurs unités ; elles ne sont pas supposées présentes à partir d'un nom de champ.

**Règle de versionnement et de non-double-comptage :**

1. Chaque extraction est enregistrée dans DIM_EXTRACTION avec source, périmètre, filtres, horodatage, SHA-256, statut de complétude et version du parseur.
2. Chaque ligne source est chargée dans une zone de staging puis contrôlée sur l'unicité (Année, Numéro) dans cette extraction.
3. Une même clé métier présente dans deux extractions donne deux observations de version rattachées à deux extraction_sk. Si le hash métier est identique, la ligne est inchangée ; si le hash diffère, une nouvelle version est conservée. Aucune version précédente n'est écrasée.
4. Les agrégations F_JOUR_FEU et F_FEU_ANNEE sont calculées à partir d'une extraction complète explicitement sélectionnée pour chaque périmètre/année, jamais en sommant toutes les versions historiques.
5. La vue analytique courante doit d'abord sélectionner l'extraction complète de référence par source, année et filtre, puis lire uniquement les événements de cette extraction. Elle ne doit pas faire un MAX(extraction_sk) indépendant par événement : cela pourrait conserver un événement supprimé de la dernière photographie.
6. Si l'extraction est partielle ou si son statut de complétude est inconnu, elle ne remplace pas la photographie de référence. Une disparition d'événement n'est interprétée comme retrait de source que si deux extractions complètes et comparables le démontrent.
7. Une relivraison au même SHA-256 est idempotente : elle ne crée pas une nouvelle version métier inutile. Un nouveau fichier, même si les lignes sont identiques, est conservé comme nouvelle extraction si son horodatage ou son périmètre a une valeur de traçabilité.

Ce modèle distingue donc l'identité stable de l'événement, sa représentation dans une extraction, et la photographie choisie pour les KPI. Il empêche qu'un événement répété dans plusieurs extractions soit compté plusieurs fois.

### 10.2 Clés primaires, clés métier et grains des faits

| Table de faits | Grain exact | Clé primaire technique | Clé métier / contrainte d'unicité candidate |
|---|---|---|---|
| F_BDIFF_EVENT_VERSION | Événement source × extraction complète | event_version_sk | (source_sk, annee_source, numero_source, extraction_sk) |
| F_JOUR_FEU | Département × date locale de première alerte × extraction BDIFF de référence | jour_feu_sk | (departement_sk, date_feu_key, extraction_sk) |
| F_FEU_ANNEE | Commune historisée × année civile × extraction BDIFF de référence | feu_annee_sk | (commune_sk, annee, extraction_sk) |
| F_PREVISION_DANGER | Département × date de validité × échéance × date de référence source × extraction | prevision_sk | (departement_sk, date_validite, echeance_sk, date_reference_source, extraction_sk) |
| F_SURFACE_FORET | Commune historisée × millésime forestier × source × extraction | surface_sk | (commune_sk, millesime_forestier, source_sk, extraction_sk) |
| F_SCENARIO_SURVEILLANCE | Département × date de validité × échéance × seuil × version de scénario × exécution | scenario_result_sk | (departement_sk, date_validite, echeance_sk, seuil, scenario_version, run_id) |
| F_INTERVENTION | Une intervention identifiée par la source et sa version d'extraction | intervention_sk | (source_sk, intervention_bk, extraction_sk) |
| F_ENGAGEMENT | Une ressource engagée sur un intervalle d'une intervention et une extraction | engagement_sk | (source_sk, engagement_bk, extraction_sk) |

Les clés métier indiquées sont des contraintes candidates à vérifier sur les fichiers et règles producteurs avant migration physique. Les identifiants techniques sont générés par l'entrepôt et ne remplacent jamais les identifiants source.

### 10.3 Contrat territorial INSEE — PR #30 de Maeva

La PR #30 (branche data/8-cog-insee-occitanie, commit 61a61564) apporte les ressources officielles et sorties dérivées suivantes. Elle est encore ouverte au moment de cette revue ; les chemins cités sont ceux de sa branche, pas encore ceux de main.

| Ressource PR #30 | Grain | Clé métier candidate | Règle de conservation |
|---|---|---|---|
| occitanie_communes_2024.csv | Commune active au 1er janvier 2024 | (millesime=2024, COM) | COM, DEP, REG en texte ; TYPECOM=COM, REG=76 |
| occitanie_communes_2025.csv | Commune active au 1er janvier 2025 | (millesime=2025, COM) | Même contrat ; ne pas écraser le millésime 2024 |
| occitanie_departements_2025.csv | Département actif au 1er janvier 2025 | (millesime=2025, DEP) | La PR #30 ne fournit pas un instantané départemental 2024 distinct |
| mouvements_communes_2024_2025.csv | Une relation INSEE avant/après à une date d'effet | Identifiant technique + hash de ligne ; unicité naturelle candidate sur l'ensemble des colonnes de mouvement et la source | Conserver DATE_EFF, MOD, TYPECOM_AV, COM_AV, TYPECOM_AP, COM_AP ; ne pas joindre directement les mouvements aux faits |
| ecarts_communes_2024_2025.csv | Un code dont présence, libellé ou département diffère entre instantanés | (COM) dans le périmètre de comparaison | Table d'audit, pas une table de correspondance de remplacement |

Résultats documentés par Maeva : 4 453 communes en 2024, 4 446 en 2025, 586 dans le 31 aux deux millésimes, 4 445 codes communs, 8 disparus, 1 apparu et 6 codes communs dont les attributs évoluent. Le fichier des mouvements contient 26 lignes régionales retenues. Le raccord exploratoire BDIFF/COG du même millésime est rapporté à 413/413 lignes pour 2024 et 472/472 pour 2025. Ces chiffres sont des preuves de la PR #30, pas une validation indépendante supplémentaire de cette branche.

**Règles d'intégration territoriale :**

- Les codes COM, DEP, REG sont des chaînes ; conserver les zéros initiaux (09088, 09).
- Conserver les instantanés COG 2024 et 2025 séparément et leurs SHA-256 de manifeste. Le millésime du fichier n'est pas la date de collecte ni la date d'effet d'un mouvement.
- Garder COM distinct de COMD. Les lignes COMD restent dans la table de mouvements pour la traçabilité mais ne deviennent pas des communes actives dans DIM_COMMUNE.
- Les codes historiques ne sont jamais réécrits dans les faits BDIFF. Les correspondances vers un code post-mouvement sont portées par la dimension historisée et les mouvements.
- Les mouvements ne sont pas des relations 1:1 garanties : plusieurs lignes peuvent partager un code avant ou après, notamment à cause des communes déléguées. Un JOIN direct de BDIFF vers le CSV de mouvements peut multiplier les événements.
- Exemple documenté : 12076 → 12218 avec date d'effet 2024-03-04. Exemples au 2025-01-01 : 09287 → 09088 et 34093 → 34144. La résolution dépend de la date de l'événement et du type de commune, pas du seul millésime annuel.
- Pour une analyse en géographie constante 2025, appliquer une table de correspondance explicitement versionnée et contrôlée ; ne pas remplacer silencieusement le code historique.

### 10.4 Règles SCD type 2 et rattachement temporel

DIM_COMMUNE est une dimension à évolution lente de type 2. Sa clé primaire est une clé substitut commune_sk. Le code INSEE est une clé métier qui peut avoir plusieurs versions dans le temps.

Colonnes minimales :
- commune_sk BIGINT PRIMARY KEY ;
- code_insee VARCHAR(5) NOT NULL ;
- type_com VARCHAR(4) NOT NULL (valeur active COM pour la dimension des communes) ;
- libelle, code_departement, code_region, millesime_cog ;
- valid_from DATE NOT NULL (borne incluse) ;
- valid_to DATE NULL (borne exclue ; NULL signifie sans fin connue / version courante) ;
- is_current BOOLEAN NOT NULL ;
- recorded_at TIMESTAMPTZ NOT NULL et extraction_sk pour la traçabilité système.

Contraintes :
1. valid_from < valid_to lorsque valid_to n'est pas nul.
2. is_current = TRUE si et seulement si valid_to IS NULL.
3. Au plus une version courante par code_insee.
4. Aucune période de validité ne se chevauche pour un même code_insee ; intervalles semi-ouverts [valid_from, valid_to) afin qu'un changement au 1er janvier ne rattache jamais un fait à deux versions.
5. Chaque changement de libellé, de département ou de périmètre documenté crée une nouvelle version à la date d'effet. Une fusion/suppression ferme l'ancienne version et ouvre la nouvelle selon les mouvements INSEE ; les codes antérieurs restent conservés.
6. Un chargement rejoué avec les mêmes empreintes et le même contenu est idempotent : il ne crée pas une nouvelle version SCD2.
7. Une correction tardive de source doit conserver la date de connaissance/chargement (recorded_at, extraction) distincte de la date d'effet territoriale. Pour un besoin de reconstitution complète « connu à la date », ajouter les bornes système system_from/system_to ou conserver les snapshots d'extraction.

**Rattachement temporel d'un fait :**

Un événement BDIFF est rattaché à une et une seule version de commune en recherchant son code INSEE source et sa date de première alerte dans l'intervalle [valid_from, valid_to). Le contrôle attend exactement une correspondance. Zéro correspondance signifie « non rapproché / quarantaine » ; plusieurs correspondances signifient une violation de non-chevauchement. Aucun fallback automatique vers la commune courante n'est autorisé.

Pour une prévision Météo des forêts, le rattachement est départemental : elle rejoint DIM_DEPARTEMENT et DIM_DATE au grain département × validité × échéance. Elle ne doit jamais être propagée aux communes par duplication.

**Implémentation SQL indicative :** PostgreSQL peut faire respecter l'absence de chevauchement avec une contrainte d'exclusion sur code_insee et daterange(valid_from, valid_to, '[)') (extension btree_gist). Si le moteur retenu ne supporte pas cette contrainte, un contrôle transactionnel équivalent et un test d'intégration bloquant sont obligatoires.

### 10.5 Clés des dimensions conformes

| Dimension / référence | Clé primaire technique | Clé métier / unicité | Règle |
|---|---|---|---|
| DIM_SOURCE | source_sk | source_code | Une ligne par producteur/jeu de données identifié |
| DIM_EXTRACTION | extraction_sk | (source_sk, sha256, scope_hash, collected_at) | Une extraction immuable ; conserver filtres, URL, licence, statut TLS, complétude et parseur |
| DIM_DATE | date_key | date_civile | Une ligne par date ; rôle distinct pour référence, validité, alerte, arrivée et engagement |
| DIM_ANNEE | annee_key | annee | Une ligne par année civile |
| DIM_DEPARTEMENT | departement_sk | (code_departement, valid_from) | Code texte ; SCD2 si libellé/rattachement change |
| DIM_COMMUNE | commune_sk | (code_insee, valid_from) | SCD2 décrit ci-dessus |
| DIM_ECHEANCE | echeance_sk | code_echeance | J+1/J+2, décalage calendaire |
| DIM_SCENARIO | scenario_sk | (scenario_code, version) | Seuil, horizon, règle, version et statut de validation |
| DIM_CENTRE | centre_sk | (source_sk, centre_bk, valid_from) | Non alimentée sans référentiel SDIS autorisé |
| DIM_RESSOURCE | ressource_sk | (source_sk, resource_bk, valid_from) | Non alimentée sans inventaire SDIS autorisé |
| DIM_INTERVENTION | intervention_sk | (source_sk, intervention_bk) | Dimension dégénérée/descriptive seulement si un identifiant source existe |

Les contraintes physiques exactes (index partiels, exclusion, contraintes différées) seront précisées dans le livrable du ticket #16 après arbitrage du moteur SQL.

### 10.6 Correction de Q6 — déficit de ressources

Pour chaque intervalle de temps, secteur et compétence/type de moyen :

\[
\text{déficit}=\max(0,\ \text{besoin}-\text{ressources disponibles})
\]

besoin et ressources disponibles sont évalués dans le même périmètre temporel et par catégorie de ressource/compétence. Les ressources déjà engagées ou indisponibles ne sont pas comptées comme disponibles. Le déficit est un volume de moyens manquants, pas un coût monétaire.

Aucune valeur Q6 réelle n'est calculée tant que les données d'effectifs, d'engins, de compétences, d'indisponibilités et d'intervalles d'engagement du SDIS ne sont pas accessibles et autorisées. Les dates de feux seules ne prouvent pas une simultanéité opérationnelle.

### 10.7 Registre des jointures — preuves et statuts actualisés

| Jointure / contrôle | Clés et cardinalité attendue | Preuve / résultat connu | Statut et risque résiduel |
|---|---|---|---|
| BDIFF événement → extraction | (source, année, numéro, extraction) ; N:1 vers extraction | Script de profilage : unicité (Année, Numéro) contrôlée dans chaque extraction annuelle ; 413 événements 2024 et 472 en 2025 selon la seconde revue | Contrôle d'unicité dans les extractions examinées ; stabilité de la clé entre nouvelles livraisons à revalider |
| BDIFF événement version → événement courant | Une version par événement et extraction ; photographie complète choisie par source/année/périmètre | Règle de versionnement décrite en 10.1 ; aucune somme de versions | Contrat logique à implémenter au #16 ; extraction partielle interdite comme photographie de référence |
| Événement BDIFF → DIM_COMMUNE | Code INSEE brut + date de première alerte dans [valid_from, valid_to) ; exactement 1 version | PR #30 rapporte 413/413 (2024) et 472/472 (2025) raccordés avec le COG du même millésime | Raccord annuel exploratoire ; résolution exacte aux dates d'effet et mouvements à tester |
| DIM_COMMUNE → mouvement INSEE | Liens avant/après, types, motif et DATE_EFF ; relation potentiellement N:N | 26 lignes retenues ; plusieurs lignes partagent des codes et COMD apparaît | Ne pas joindre directement aux faits ; transformer en événements de validité et tester |
| Événement → F_JOUR_FEU | Département + date de première alerte ; N:1 | 413/472 événements contre 289/340 clés département-jour dans le périmètre annuel | Agrégation à partir d'une seule extraction complète ; aucun comptage de versions |
| F_JOUR_FEU → prévisions J+1 et J+2 | Département + date de validité + échéance ; au plus 1 prévision par clé sélectionnée | Intersection calculée sur clés département-jour : 2024 E=289, A=160, B=159, A∩B=159 ; 2025 E=340, A=208, B=210, A∩B=208. 1 clé J+1 seule en 2024 ; 2 clés J+2 seules en 2025 ; aucune incohérence d'appartenance dans le recomptage indépendant de Steve | Calcul technique exécuté et revu ; la sémantique date/Reference_time des exports annuels et le calendrier de publication restent à confirmer |
| F_FEU_ANNEE → DIM_COMMUNE | Commune historisée + année et extraction ; N:1 par version territoriale datée | Clés COG annuelles 2024/2025 documentées par Maeva | Intégration de la PR #30 et validation des mouvements à effectuer |
| F_FEU_ANNEE → F_SURFACE_FORET | Commune/millésime compatible ; 1:1 après agrégation de la source | Aucune source IGN profilée dans ce lot | Bloqué par la disponibilité et la licence de la source IGN |
| F_PREVISION_DANGER → DIM_DEPARTEMENT | Code département texte + date de validité | 13 départements et codes en texte dans les archives ; prévision au grain départemental | Pas de descente vers la commune ; version de référence à conserver |
| F_INTERVENTION → incendie | Identifiant source commun ; cardinalité à établir | Aucun identifiant commun SDIS/BDIFF vérifié | Bloqué ; pas de rapprochement probabiliste implicite |
| F_ENGAGEMENT → intervention | Identifiant intervention ; 1:N attendu | Aucune donnée d'engagement SDIS accessible dans le dépôt | Bloqué ; pas de données opérationnelles fictives |

**Preuve détaillée de l'intersection :** [rapport et détail département-jour](../resultats/intersection_j1_j2_feux.md). Les effectifs 159 et 208 sont des intersections effectivement calculées, et non le minimum des deux effectifs marginaux.

### 10.8 Critères de passage au modèle physique (#16)

Le modèle logique est prêt à être traduit en tables après arbitrage de coordination, sous réserve des dépendances suivantes :

- **Réalisable avec les données actuellement versionnées sur la branche synchronisée :** DIM_SOURCE, DIM_EXTRACTION, DIM_DATE, DIM_ANNEE, DIM_DEPARTEMENT, F_BDIFF_EVENT_VERSION, F_JOUR_FEU, F_PREVISION_DANGER, F_SCENARIO_SURVEILLANCE (résultats pédagogiques Q2–Q3).
- **Dépend de l'intégration et de la revue de la PR #30 :** REF_COG_COMMUNE_SNAPSHOT, REF_MOUVEMENT_COMMUNE, DIM_COMMUNE SCD2 et le rattachement temporel des faits communaux.
- **Dépend d'une source IGN identifiée, téléchargée, licenciée et profilée :** F_SURFACE_FORET.
- **Dépend d'un accès SDIS autorisé et d'un schéma réel :** DIM_CENTRE, DIM_RESSOURCE, DIM_INTERVENTION, F_INTERVENTION, F_ENGAGEMENT.
- **Ne pas créer de lignes de production fictives** pour les domaines IGN ou SDIS absents. Des fixtures synthétiques strictement isolées dans les tests sont possibles pour valider des contraintes, mais ne doivent jamais être chargées dans les tables analytiques ni présentées comme observations.

Le moteur SQL, les migrations, le mode de chargement, les contraintes physiques et le plan de recette seront fixés dans une PR distincte du ticket #16, après confirmation de Steve (coordination) et Stéphane (pipelines). Cette PR #29 ne contient pas l'implémentation physique.
