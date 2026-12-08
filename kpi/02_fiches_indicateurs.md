# KPI-IND-01 — Jeu d’indicateurs et fiches KPI

**Statut :** proposition structurée pour coordination et revue ; aucune cible SMART ni seuil d’alerte SDIS n’est présumé validé.  
**Périmètre :** questions Q1–Q6 du projet pédagogique HETIC, cas SDIS 31, saison 2027.  
**Rédaction :** Ludovic Tuekam — référent modèle décisionnel et KPI.  
**Date de référence documentaire :** 8 décembre 2026.

> **Règle de lecture.** Une formule spécifiée n’est pas nécessairement calculable. Les statuts « calculable », « conditionnel » et « bloqué » qualifient les preuves actuellement disponibles, pas l’intérêt métier de l’indicateur. Aucune valeur absente n’est remplacée par zéro. Les exemples numériques du cas fictif Val-de-Lauze des supports pédagogiques ne sont jamais transposés au SDIS 31.

## 1. Synthèse décisionnelle — un KPI principal par question

| Question | Décision à éclairer | KPI principal retenu | KPI secondaire utile | Garde-fou distinct | Statut actuel |
|---|---|---|---|---|---|
| Q1 | Prioriser les territoires | Départs recensés pour 1 000 ha de forêt | Nombre de départs recensés | Part des communes / surfaces sans donnée exploitable | **Bloqué** : BDIFF non qualifiée pour provenance/droits ; surface forestière non qualifiée pour un classement annuel |
| Q2 | Choisir le seuil de surveillance | Couverture des jours avec feu éligibles (%) | Nombre de jours avec feu manqués | Couverture de la cohorte météo et effectif du dénominateur | **Bloqué pour le calcul final** : oracle Q3 MDF seul ne contient aucun événement BDIFF ; MDF-10 reste une hypothèse |
| Q3 | Arbitrer la charge de surveillance | Jours-département activés par seuil et horizon | Taux d’activation météo (%) | Taux de disponibilité / complétude MDF | **Reproductible sous réserve MDF-10** : oracle météo 2024–2025, 168 clés, sans BDIFF |
| Q4 | Vérifier stabilité et comparabilité | Écart interannuel du taux d’activation météo, à seuil/horizon constants | Étendue territoriale du taux d’activation | Nombre d’années et dénominateurs comparables | **Descriptif conditionnel** : deux saisons météo seulement ; ne démontre pas une tendance |
| Q5 | Prépositionner les moyens | Médiane du délai alerte–première arrivée | 90e percentile du délai | Part des interventions avec horodatages exploitables | **Non calculable** : données opérationnelles SDIS absentes |
| Q6 | Dimensionner renforts et matériel | Déficit maximal de ressources simultanément requises, par compétence/type d’engin | Nombre de scénarios/plages avec déficit | Couverture des inventaires de disponibilité et taux de chevauchement temporel observé | **Non calculable en réel** : données SDIS et règles de besoin absentes |

**Règle d’arbre :** chaque Q possède un seul KPI principal. Les secondaires expliquent ou décomposent ce KPI ; les garde-fous contrôlent sa qualité ou empêchent une interprétation abusive. Les indicateurs de contexte ne sont pas des KPI de performance. Un KPI ne sera promu en cible SMART qu’après validation de l’objectif, du propriétaire métier, de la référence et de la capacité d’action.

### 1.1 Typologie du portefeuille

- **KPI principal :** mesure prioritaire qui répond directement à la décision Q correspondante.
- **KPI secondaire :** volume ou dimension complémentaire nécessaire à l’interprétation ; il ne remplace pas le principal.
- **Garde-fou :** mesure indépendante de qualité, d’équité ou de risque d’interprétation. Il ne doit pas être une simple reformulation arithmétique du principal.
- **Contexte :** mesure utile à l’explication, mais non pilotable directement par la décision considérée.
- **Écarté / reporté :** indicateur redondant, causalement ambigu, non pertinent pour la décision ou impossible à mesurer sans source supplémentaire.

### 1.2 Objectifs SMART — état de préparation

Les six questions du README constituent le périmètre décisionnel retenu. Elles ne constituent pas encore six objectifs SMART complets. Steve doit faire valider, pour chaque question, le résultat métier attendu, l’échéance, le périmètre de responsabilité et le niveau d’ambition. Aucun objectif chiffré du SDIS 31 n’est disponible dans les éléments vérifiés.

| Q | Formulation d’objectif de travail (non cible) | Élément SMART restant à arbitrer par Steve |
|---|---|---|
| Q1 | Disposer d’un classement territorial défendable pour orienter la prévention | Territoires prioritaires, horizon, seuil de couverture et arbitrage d’exposition |
| Q2 | Comparer les seuils météo sur une cohorte documentée de journées avec feu | Niveau de couverture jugé acceptable et compromis opérationnel |
| Q3 | Quantifier la charge théorique de surveillance induite par chaque seuil | Capacité réellement mobilisable, coût unitaire et période de revue |
| Q4 | Évaluer si les comparaisons restent stables entre saisons et territoires | Nombre minimal d’années et règle d’homogénéité |
| Q5 | Repérer les secteurs / plages où les délais d’arrivée appellent un repositionnement | Objectif de délai métier, catégories d’intervention et périmètre |
| Q6 | Identifier les scénarios simultanés qui créent un déficit de moyens | Scénarios de dimensionnement, compétences, engins et niveau de service |

Les seuils météo 2, 3 et 4 sont des **scénarios de danger** hérités des calculs Q2/Q3 ; ils ne sont ni des cibles SMART ni des seuils d’alerte KPI. Le seuil d’alerte d’un KPI est une règle de gestion à décider séparément et à associer à une action.

## 2. Socle de calcul, données et modèle décisionnel

### 2.1 Sources et statut d’usage

| Source exacte | Champs / attributs nécessaires | Usage et statut |
|---|---|---|
| **Météo-France — Archives de la Météo des forêts**, catalogue data.gouv.fr, Licence Ouverte 2.0 | En-têtes observés : `date`, `num_dep`, `niveau_j1`, `niveau_j2` ; les valeurs d’échéance sont des niveaux 1–4. `date` est conservée brute. | Archives 2024, 2025 et 2026 présentes dans le manifeste. Pour l’oracle Q3 retenu : uniquement 2024–2025. MDF-10 : l’équivalence entre `date` et `Reference_time`, puis la convention de date civile de validité, n’est pas confirmée par le producteur. Toute interprétation J+1/J+2 reste conditionnelle à cette hypothèse. Attribution et lien producteur à conserver. |
| **BDIFF — Base de données sur les incendies de forêt en France**, portail du ministère / catalogue data.gouv.fr | Attributs métier nécessaires : identifiant d’événement, date/heure de première alerte, code commune INSEE, surface parcourue, type d’événement. Les noms exacts des colonnes doivent être confirmés sur un export qualifié. | **NON QUALIFIÉE** pour la provenance et les droits des exports filtrés utilisés. La redistribution des ZIP/CSV et l’usage des agrégats restent soumis à clarification. Ne pas calculer ni diffuser des KPI BDIFF comme résultats validés ; conserver NULL pour les mesures dépendantes d’une couverture non autorisée/démontrée. |
| **IGN — Masque Forêt V1** et **ADMIN EXPRESS COG**, Licence Ouverte 2.0 | Code INSEE texte, géométrie, surface en projection adaptée, millésime / version géographique. | Pilote communal Haute-Garonne décrit dans l’arbitrage #59/#56 : 586 communes ; surface de masque calculée avec une référence orthophoto 2022 et COG 2025. Usage conditionnel à l’attribution et au millésime. Ce pilote n’autorise pas un classement annuel 2024–2025 ni une extrapolation à toute l’Occitanie. |
| **Données opérationnelles SDIS 31** (source interne à identifier et autoriser) | Identifiant intervention/événement, horodatages d’alerte/départ/arrivée, localisation, centre, équipe, compétence, type d’engin, intervalle d’engagement, état de disponibilité horodaté. | Aucun jeu opérationnel versionné dans le périmètre audité. Accès, dictionnaire, qualité, droits et règles de minimisation à établir avant calcul Q5/Q6. |

Liens producteurs : [BDIFF](https://www.data.gouv.fr/datasets/base-de-donnees-sur-les-incendies-de-forets-en-france-bdiff) · [Archives MDF](https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets) · [Masque Forêt V1](https://www.data.gouv.fr/datasets/masque-foret) · [ADMIN EXPRESS COG](https://geoservices.ign.fr/adminexpress).

### 2.2 Grains et règles de raccord

- **Q1 :** événement distinct en source, agrégé en commune × année, puis éventuellement département × année. Le dénominateur de surface forestière doit porter sur la même géographie, le même millésime et la même définition de forêt. La superficie administrative n’est pas un substitut à la surface forestière.
- **Q2 :** département × jour de validité météo, après agrégation de la BDIFF en présence d’au moins un événement sur le jour, uniquement si la couverture BDIFF est démontrée. Cohorte de comparaison : intersection des échéances J+1 et J+2, sans assimiler absence de correspondance à absence de feu.
- **Q3 :** département × jour × horizon météo, puis agrégation par territoire × année × horizon × seuil. Pour les comparaisons Q2/Q3, utiliser la cohorte commune et publier son dénominateur.
- **Q4 :** mêmes grains, mêmes seuils, mêmes horizons, mêmes définitions et mêmes règles d’exclusion pour chaque année et territoire comparés. Ne pas comparer une valeur régionale à une valeur départementale sans exposer l’effet d’agrégation.
- **Q5 :** intervention × première arrivée, avec une seule définition validée de l’horodatage de départ du délai. Les interventions multiples liées à un événement ne doivent pas être dédupliquées arbitrairement.
- **Q6 :** ressource × compétence/type d’engin × intervalle de disponibilité, rapproché des besoins simultanés du scénario sur la même plage temporelle. Un comptage de départs le même jour ne prouve pas leur simultanéité.

Le modèle décisionnel doit préserver les faits élémentaires et les clés de source avant agrégation. Les dimensions calendrier, territoire géographique historisé, horizon météo, seuil/scénario, événement et ressource/intervention ne sont conformées que lorsque les clés et temporalités sont démontrées. Ne pas inventer de table ou de colonne physique non présente dans le dictionnaire validé. Les agrégats KPI sont dérivés des faits et restent traçables jusqu’aux lignes sources et aux lots d’extraction.

### 2.3 Complétude — convention commune

La part de lignes utilisables est calculée sur la population source réellement reçue, après identification des doublons et des lignes hors périmètre, mais avant exclusion silencieuse. Pour chaque champ requis :

`Taux de renseignement = lignes du périmètre avec valeur valide / lignes reçues du périmètre × 100`

Pour une jointure, publier séparément : lignes source éligibles, lignes appariées, lignes non appariées, doublons, lignes rejetées et dénominateur final. Le taux de renseignement d’un champ n’est pas un taux de couverture du phénomène. Une absence de ligne ne signifie jamais zéro feu, zéro ressource ou absence d’intervention.

## 3. Fiches KPI

Les fiches reprennent les treize champs du support de cours, complétés par la faisabilité, le jugement RACER, le détournement possible, le garde-fou et le risque résiduel. Les champs **Référence**, **Bruit** et **Seuil d’alerte** sont volontairement préparés pour la seconde étape coordonnée par Chantal.

### KPI-Q1 — Départs recensés pour 1 000 hectares de forêt

**Rôle :** KPI principal Q1 · résultat observé / levier de ciblage territorial (non causal).  
**Question et objectif associé :** Q1 — quels secteurs présentent la plus forte fréquence de départs rapportée à l’exposition forestière ? Objectif de travail : hiérarchiser les territoires de prévention à partir d’un taux normalisé et de ses volumes. Objectif SMART chiffré à définir par Steve après qualification des données.

**Définition et formule :**

`Taux Q1 = nombre d’événements BDIFF distincts localisés dans le territoire et l’année / surface forestière du même territoire et millésime en ha × 1 000`

- Numérateur : nombre d’identifiants d’événements distincts, après filtres de type et de période approuvés.
- Dénominateur : surface forestière en hectares, géographie et millésime compatibles.
- Unité : départs recensés pour 1 000 ha de forêt et par année.
- Une surface nulle/inconnue, un événement non localisé ou une géographie non raccordée rendent le taux non calculable ; ils ne sont pas imputés à zéro.

**Paramètres et sens de variation :** filtre de type d’événement, règle de dédoublonnage, année, périmètre communal/départemental, définition de forêt et millésime du masque. À numérateur constant, une surface forestière plus grande diminue le taux ; à surface constante, davantage d’événements l’augmente. Une évolution du taux peut provenir d’un changement de déclaration, de géographie ou de masque, pas seulement du risque réel.

**Périmètre, période, granularité, fréquence :** Haute-Garonne d’abord ; commune × année puis agrégation départementale. Période candidate 2024–2025 seulement si BDIFF est autorisée, qualifiée et comparable. Mise à jour annuelle après clôture et contrôle des sources.

**Source et champs :** BDIFF, attributs nécessaires identifiés en §2.1 ; noms techniques exacts à confirmer sur l’extraction autorisée. Dénominateur IGN Masque Forêt V1 + COG 2025, code INSEE et surface calculée ; référence forestière 2022. Le repli par superficie administrative de l’atelier ne répond pas à Q1.

**Part des lignes utilisables :** non mesurée pour la BDIFF, car provenance/droits et export ne sont pas qualifiés. Le pilote IGN décrit 586 communes et une somme de surfaces dans l’arbitrage #59, mais cela ne démontre pas la complétude des événements BDIFF ni une surface forestière annuelle. Part utilisable finale : **non calculable à ce stade**.

**Proxy, biais et sens du biais :** aucun proxy chiffré n’est promu. Le nombre brut d’événements peut être présenté comme contexte seulement : il favorise mécaniquement les territoires plus grands ou plus peuplés et ne corrige pas l’exposition forestière. Le taux calculé avec un masque forestier ancien pourrait surestimer ou sous-estimer le taux courant selon les changements réels de couverture ; le sens n’est pas déterminable sans millésime actualisé.

**Décision éclairée :** comparer les territoires pour orienter l’étude de la prévention et prioriser les analyses locales, jamais décider seul d’une allocation de moyens ou attribuer une causalité.

**Propriétaire et responsabilités :** propriétaire métier de la décision : direction du SDIS 31 (cas pédagogique), à confirmer. Calcul/modèle : Ludovic Tuekam. Qualification des données et des droits : Maeva Quenum. Ingestion et historisation : Stéphane Domi. Revue qualité, biais et conformité : Chantal Camara. Arbitrage et objectif : Steve Landry Nono.

**RACER :**
- **Relevant — conditionnel :** directement relié à la priorisation territoriale, mais ne mesure pas à lui seul la vulnérabilité ni l’efficacité de la prévention.
- **Accepted — à valider :** définition de forêt, échelle communale et période doivent être acceptées par Steve et la revue métier.
- **Credible — faible à ce stade :** BDIFF non qualifiée ; le dénominateur IGN est un pilote à version historique.
- **Easy — conditionnel :** formule simple, mais raccords événement/commune et surface/millésime exigent des contrôles.
- **Robust — à renforcer :** petits effectifs, sous-déclaration, communes fusionnées et variation du masque peuvent changer le classement.

**Détournement possible :** classer les communes sur le taux sans publier les volumes, ou choisir un dénominateur favorable pour faire apparaître un territoire moins prioritaire.

**Garde-fou :** afficher côte à côte le nombre brut d’événements, la surface forestière utilisée, la couverture géographique et les intervalles / effectifs ; ne publier aucun rang si la complétude diffère fortement entre territoires.

**Risque résiduel :** un taux descriptif historique ne représente pas nécessairement l’exposition actuelle et ne prouve pas l’effet d’une action de prévention.

**Référence :** à compléter par Chantal après première extraction autorisée et recalcul reproductible (valeur, période, version, effectifs).  
**Bruit :** à compléter par Chantal (variabilité interannuelle, petits nombres, incertitude de surface et de déclaration).  
**Seuil d’alerte :** à définir par Chantal avec Steve ; aucune valeur proposée ici.

---

### KPI-Q2 — Couverture des jours avec feu par le seuil météo

**Rôle :** KPI principal Q2 · résultat aval / levier de choix du seuil.  
**Question et objectif associé :** Q2 — quelle part des journées avec départ de feu serait couverte par chaque seuil de la Météo des forêts ? Objectif de travail : comparer la capacité de chaque scénario à couvrir les journées avec feu sur une cohorte commune documentée.

**Définition et formule :**

`Couverture Q2(s,h) = jours-département éligibles avec feu et niveau météo ≥ s / jours-département éligibles avec feu × 100`

- Numérateur : journées-département avec au moins un feu observé et niveau météo de l’horizon h supérieur ou égal au seuil s.
- Dénominateur : journées-département avec au moins un feu observé, présentes dans la cohorte météo éligible commune.
- Unité : % de jours avec feu couverts.
- Paramètres : seuil météo s ∈ {2,3,4}, horizon h ∈ {J+1,J+2}, territoire, année, règle de date de validité et cohorte commune.
- Dénominateur nul : taux **non défini**, jamais 0 %.

**KPI secondaire complémentaire : jours avec feu manqués**

`Jours feu manqués(s,h) = jours éligibles avec feu et niveau météo < s`

Le taux de jours avec feu manqués peut également être exprimé en pourcentage du même dénominateur. Il complète le taux de couverture : le premier donne un volume directement interprétable ; le second donne une proportion. Ce n’est pas un indicateur redondant à supprimer. Sur un même dénominateur exhaustif, couverture + part manquée = 100 %, mais les volumes restent nécessaires pour interpréter l’ampleur.

**Paramètres et conséquence d’une variation :** abaisser s augmente ou maintient le nombre de jours activés et ne peut normalement pas diminuer la couverture observée ; relever s diminue ou maintient la charge, mais peut accroître les jours manqués. J+1 et J+2 ne sont pas interchangeables. Un changement de cohorte ou de règle de date peut modifier le résultat indépendamment du seuil.

**Périmètre, période, granularité, fréquence :** Haute-Garonne en analyse principale, Occitanie en comparaison ; département × jour de validité × horizon. Fenêtre de données croisées candidate 2024–2025, sous réserve de qualification BDIFF et de levée de MDF-10. Revue annuelle après saison ; calcul exploratoire par seuil/horizon.

**Source et champs :** BDIFF, date de première alerte et code commune pour agréger au département × jour ; champs techniques exacts à vérifier sur extraction autorisée. MDF : `date`, `num_dep`, `niveau_j1`, `niveau_j2`. Pour les calculs historiques, la convention de décalage calendaire J+1/J+2 à partir de `date` est une hypothèse MDF-10 non confirmée. L’oracle Q3 MDF seul ne contient aucune colonne feu et ne permet pas de calculer Q2.

**Part des lignes utilisables :** MDF : deux archives 2024–2025 comptent chacune 11 520 lignes hors en-tête selon le manifeste ; le jeu Q3 comporte 168 clés, 3 094 jours-département communs J+1/J+2, dont 119 par département et par année. Ces chiffres décrivent la disponibilité météo de l’oracle, pas la couverture des jours avec feu. BDIFF : part utilisable non calculable et source non qualifiée. Le taux Q2 final reste donc non calculable.

**Proxy, biais et sens du biais :** aucun proxy météo seul ne remplace la couverture des jours avec feu. Utiliser uniquement le nombre de jours météo au-dessus d’un seuil mesure une charge théorique, pas la capacité à couvrir les feux. Sans BDIFF qualifiée, le biais de couverture ne peut pas être quantifié ; traiter les jours sans correspondance comme sans feu sous-estimerait artificiellement le nombre de jours avec feu manqués et surestimerait la couverture.

**Décision éclairée :** comparer le compromis couverture/charge entre les seuils, après qualification des deux sources et validation de la règle de validité. Ne pas recommander un seuil à partir de l’oracle météo seul.

**Propriétaire et responsabilités :** propriétaire métier : direction du SDIS 31, à confirmer. Calcul/modèle : Ludovic. BDIFF et MDF : Maeva. Raccords, cohorte et pipelines : Stéphane. Contrôle des dénominateurs, rejets et interprétation : Chantal. Choix final / cible : Steve avec le groupe.

**RACER :**
- **Relevant — oui :** mesure directement la couverture de journées où un feu a été observé.
- **Accepted — à valider :** le choix du seuil, l’horizon et la convention de validité doivent être acceptés par le décideur.
- **Credible — conditionnel/faible :** dépend d’une source incendie non qualifiée et de MDF-10 non résolue.
- **Easy — conditionnel :** calcul simple après harmonisation des jours et territoires ; la preuve de cohorte est exigeante.
- **Robust — conditionnel :** sensible aux petits effectifs, à la déclaration des feux, à l’horizon et à l’alignement temporel.

**Détournement possible :** afficher uniquement la couverture en abaissant le seuil, sans rendre visible la charge de surveillance supplémentaire.

**Garde-fou :** publier systématiquement le nombre de jours activés (KPI Q3), les jours manqués en volume, les effectifs du dénominateur et les jours exclus ; ne jamais interpréter « activation sans feu observé » comme une activation inutile.

**Risque résiduel :** un feu enregistré le même jour qu’un niveau météo élevé n’établit ni capacité prédictive ni causalité. Le résultat ne décrit que les événements recensés dans la cohorte et la convention retenues.

**Référence :** à compléter par Chantal après qualification BDIFF, levée de MDF-10 et calcul reproductible.  
**Bruit :** à compléter par Chantal (variabilité des saisons, faibles effectifs, sensibilité à l’horizon et au seuil).  
**Seuil d’alerte :** à définir par Chantal avec Steve ; à ne pas confondre avec s = 2/3/4, qui est le seuil météo de scénario.

---

### KPI-Q3 — Jours-département de surveillance activés

**Rôle :** KPI principal Q3 · réalisation amont / levier de charge théorique.  
**Question et objectif associé :** Q3 — combien de journées de surveillance renforcée chaque seuil imposerait-il ? Objectif de travail : quantifier la charge calendaire théorique induite par un seuil et un horizon avant d’en discuter la faisabilité opérationnelle.

**Définition et formule :**

`Jours-département activés(s,h) = nombre de couples distincts (département, jour éligible) pour lesquels niveau_h ≥ s`

- Numérateur : nombre de jours-département éligibles activés.
- Dénominateur : sans objet pour le compte absolu ; indicateur secondaire de taux :
  `Taux activation = jours-département activés / jours-département éligibles × 100`.
- Unité principale : jours-département / période ; taux secondaire en %.
- Un jour dans deux départements compte comme deux jours-département. Ne pas présenter ce total comme un nombre de jours calendaires uniques.

**Paramètres et conséquence d’une variation :** seuil s ∈ {2,3,4}, horizon J+1/J+2, année, département, cohorte, fenêtre d’analyse. Abaisser le seuil augmente ou maintient les jours activés ; étendre le territoire ou la période augmente généralement le volume. Une variation du taux peut provenir du dénominateur de jours météo disponibles.

**Périmètre, période, granularité, fréquence :** 13 départements d’Occitanie et agrégat Occitanie, 2024–2025, département × jour × horizon. L’oracle comprend 168 combinaisons (14 territoires × 2 années × 2 horizons × 3 seuils). Mise à jour lors de chaque archive validée, revue saisonnière.

**Source et champs :** Météo-France — Archives de la Météo des forêts ; champs observés `date`, `num_dep`, `niveau_j1`, `niveau_j2`. Le CSV oracle Q3 comporte `annee`, `territoire`, `horizon`, `seuil`, `jours_eligibles`, `jours_surveillance`. Il est généré exclusivement depuis MDF. L’interprétation des jours de validité est conditionnée par MDF-10. Attribution Licence Ouverte 2.0 requise.

**Part des lignes utilisables :** 168 clés uniques dans l’oracle, avec 3 094 jours-département éligibles communs aux deux horizons (1 547 en 2024 et 1 547 en 2025 à l’échelle Occitanie ; 119 par département et par année). Ces contrôles valident la structure de l’oracle et ses compteurs météo, pas l’exhaustivité opérationnelle des jours réellement surveillés. Pour chaque extraction future, le taux de lignes MDF valides doit être recalculé et publié.

**Proxy, biais et sens du biais :** le jour-département activé est un proxy de charge de surveillance théorique, pas un coût, une vacation, un nombre d’agents ni une mobilisation constatée. Il peut surestimer la charge si une seule équipe couvre plusieurs secteurs, ou la sous-estimer si plusieurs équipes/compétences sont requises simultanément. Le sens net dépend de l’organisation locale.

**Décision éclairée :** comparer la charge théorique entre seuils et horizons, puis demander au SDIS de traduire ces jours en dispositif réellement mobilisable. Aucun coût monétaire ne doit être calculé sans coûts unitaires et ressources locales vérifiés.

**Propriétaire et responsabilités :** propriétaire métier : direction du SDIS 31, à confirmer. Calcul/modèle : Ludovic. Source et attribution : Maeva. Ingestion, disponibilité et historisation : Stéphane. Revue qualité et cohérence des dénominateurs : Chantal. Arbitrage de capacité et objectif : Steve avec le groupe.

**RACER :**
- **Relevant — oui :** renseigne directement le volume de journées associé à une règle d’activation.
- **Accepted — à valider :** l’unité jours-département et l’horizon de décision doivent être compris et acceptés par le SDIS.
- **Credible — conditionnel :** 168 clés et compteurs concordants ; la convention MDF-10 et la représentativité de l’archive restent à qualifier.
- **Easy — oui après ingestion :** comptage simple sur données météo contrôlées ; les contrôles d’extraction restent nécessaires.
- **Robust — conditionnel :** robuste au comptage si clés stables, mais sensible à la couverture météo, aux jours manquants et à l’interprétation de la date.

**Détournement possible :** présenter les jours-département comme des journées d’équipe ou comme un coût certain, ou réduire artificiellement la charge en omettant les départements/jours absents.

**Garde-fou :** publier le taux de disponibilité/complétude météo et les jours éligibles avec chaque compte ; faire valider séparément par le SDIS la conversion en effectifs, vacations et coûts. Le garde-fou est distinct du nombre de jours activés.

**Risque résiduel :** la charge opérationnelle réelle dépend des modalités de patrouille, de mutualisation et de simultanéité qui ne sont pas représentées dans le seul indicateur météo.

**Référence :** à compléter par Chantal après revue de l’oracle et de la convention MDF-10 (valeur, version, période, clés).  
**Bruit :** à compléter par Chantal (variabilité entre saisons, changements de couverture et de calendrier).  
**Seuil d’alerte :** à définir par Chantal avec Steve après traduction métier en capacité ; aucune limite de jours n’est inventée.

---

### KPI-Q4 — Écart interannuel du taux d’activation météo

**Rôle :** KPI principal Q4 · stabilité descriptive / contexte de robustesse des choix Q2–Q3.  
**Question et objectif associé :** Q4 — les résultats sont-ils stables dans le temps et comparables à ceux d’Occitanie et de France ? Objectif de travail : vérifier si le taux d’activation d’un même scénario varie fortement entre saisons sur un périmètre homogène.

**Définition et formule :**

`Écart interannuel (points) = | taux_activation_année_B − taux_activation_année_A |`

avec, pour chaque année, `taux_activation = jours-département activés / jours-département éligibles × 100`, à territoire, seuil et horizon identiques.

- Numérateur de chaque taux : jours-département activés.
- Dénominateur : jours-département météo éligibles de la même cohorte et du même périmètre.
- Unité : points de pourcentage (écart absolu entre deux taux).
- Une année ou un dénominateur nul rend l’écart non calculable. Ne pas substituer un écart de comptes à un écart de taux.

**Paramètres et conséquence d’une variation :** années comparées, seuil, horizon, territoire, règle de cohorte et disponibilité. Un écart élevé signale une saisonnalité ou une différence de couverture à investiguer ; il ne signifie pas automatiquement une dégradation de performance. Un écart faible sur deux saisons ne prouve pas la stabilité à long terme.

**Périmètre, période, granularité, fréquence :** départements et Occitanie, comparaison 2024–2025 seulement dans l’oracle MDF. Grain de calcul : territoire × année × seuil × horizon ; revue annuelle. La comparaison France entière est reportée faute de données compatibles qualifiées.

**Source et champs :** même source MDF et mêmes champs que Q3 ; oracle météo limité aux six champs décrits dans la fiche Q3. Pour une stabilité Q2 liée aux feux, BDIFF qualifiée serait indispensable ; cette version ne prétend donc mesurer que la stabilité du taux d’activation météo, pas celle de la couverture des feux.

**Part des lignes utilisables :** 168 clés structurées sur deux années, 14 territoires, deux horizons et trois seuils. Deux saisons seulement sont disponibles dans cet oracle. L’utilisation pour Q4 est descriptive et conditionnée par MDF-10 ; la complétude des ressources futures doit être recalculée.

**Proxy, biais et sens du biais :** proxy limité à la stabilité de la charge météo. Il ne mesure pas la stabilité de la couverture des feux ni l’évolution du risque réel. Avec deux années, l’écart peut être dominé par une saison atypique ; l’orientation du biais n’est pas déterminable.

**Décision éclairée :** déterminer si un scénario mérite une analyse saisonnière approfondie et si une comparaison territoriale est défendable. Ne pas généraliser à la France ni déclarer une tendance sur deux points temporels.

**Propriétaire et responsabilités :** propriétaire métier : Steve pour la coordination de la comparaison, sous validation du décideur pédagogique. Calcul/modèle : Ludovic. Données et disponibilité : Stéphane avec Maeva. Revue de comparabilité, bruit et limites : Chantal.

**RACER :**
- **Relevant — conditionnel :** éclaire la robustesse des arbitrages Q2/Q3, mais ne tranche pas seul le seuil.
- **Accepted — à valider :** le nombre minimal d’années et la comparaison interterritoriale doivent être acceptés.
- **Credible — conditionnel :** les 168 clés sont documentées, mais seulement deux saisons et une hypothèse de date non levée.
- **Easy — oui :** calcul simple à partir de taux comparables déjà établis.
- **Robust — faible pour tendance :** deux saisons ne suffisent pas à caractériser une tendance ; comparabilité des périmètres primordiale.

**Détournement possible :** choisir les deux années qui produisent le plus petit écart, ou présenter un écart faible comme preuve de stabilité durable.

**Garde-fou :** afficher le nombre d’années, les dénominateurs, la couverture des archives, la série annuelle complète disponible et les changements de périmètre ; interdire toute conclusion de tendance avec deux saisons.

**Risque résiduel :** une faible variabilité du taux d’activation météo peut coexister avec une forte variabilité des feux, de leur déclaration ou des moyens disponibles.

**Référence :** à compléter par Chantal après calcul sur une période plus longue et périmètres qualifiés.  
**Bruit :** à compléter par Chantal (saisonnalité, année atypique, effet de cohorte et faibles dénominateurs).  
**Seuil d’alerte :** à définir par Chantal avec Steve ; l’écart observé n’est pas un seuil d’action par défaut.

---

### KPI-Q5 — Délai médian entre alerte et première arrivée

**Rôle :** KPI principal Q5 · résultat opérationnel aval / levier partiel de prépositionnement.  
**Question et objectif associé :** Q5 — où les délais et capacités de première intervention sont-ils insuffisants ? Objectif de travail : repérer les secteurs et périodes où le délai de réponse est long au regard d’un objectif opérationnel validé.

**Définition et formule :**

`Délai_i = horodatage première arrivée_i − horodatage alerte de référence_i`  
`KPI-Q5 = médiane(Délai_i) sur les interventions éligibles`

- Numérateur : non applicable à une médiane de durées ; les durées valides sont calculées intervention par intervention.
- Dénominateur : nombre d’interventions avec les deux horodatages valides et raccordés, publié comme effectif n.
- Unité : minutes.
- La définition de l’alerte de référence (appel, alerte opérationnelle ou autre événement) et de la première arrivée doit être fixée par le SDIS avant tout calcul.

**KPI secondaire :** 90e percentile des mêmes durées, pour rendre visibles les délais extrêmes sans remplacer la médiane.

**Paramètres et conséquence d’une variation :** type d’intervention, nature du feu, période, secteur, centre, niveau de priorité, définition des horodatages, fuseau et règles d’exclusion. Une médiane plus élevée signale un délai typique plus long ; une baisse n’est favorable que si les catégories d’intervention et la couverture des horodatages restent comparables.

**Périmètre, période, granularité, fréquence :** Haute-Garonne, intervention × première arrivée, puis agrégation par secteur × période et catégorie validée. Revue mensuelle en saison et bilan annuel, si la source est autorisée et stable.

**Source et champs :** système opérationnel SDIS 31 à identifier. Champs nécessaires : identifiant d’intervention, type/catégorie, horodatage d’alerte retenu, horodatage de première arrivée, secteur/localisation, statut et motifs d’exclusion. Aucun nom technique de champ n’est disponible dans le dépôt ; le dictionnaire doit être fourni par le propriétaire de la source.

**Part des lignes utilisables :** aucune table d’interventions ni aucun horodatage opérationnel n’est versionné dans le périmètre audité. Part exploitable : **inconnue / non mesurable**. Ne pas calculer de délai depuis la date de première alerte BDIFF : elle ne contient pas l’heure de départ ni d’arrivée des moyens.

**Proxy, biais et sens du biais :** aucun proxy temporel public ne remplace le délai opérationnel. La distance géographique entre secteur et centre, si elle est calculée plus tard, ne serait qu’un proxy de trajet théorique et tendrait à sous-estimer le délai réel en ignorant disponibilité, circulation, préparation et accès. Ce proxy est reporté jusqu’à validation de son utilité.

**Décision éclairée :** examiner les secteurs/plages horaires qui nécessitent un repositionnement, un renfort ou une analyse de capacité, après validation d’un objectif de délai par le SDIS.

**Propriétaire et responsabilités :** propriétaire métier : fonction opérationnelle SDIS 31 à nommer. Calcul/modèle : Ludovic. Accès et dictionnaire : Steve coordonne avec le SDIS ; Maeva qualifie la source et les droits ; Stéphane ingère et historise. Chantal contrôle minimisation, complétude, fuseaux et exclusions.

**RACER :**
- **Relevant — oui :** répond directement à la question des délais de première intervention.
- **Accepted — bloqué :** définition du point de départ, catégories et objectif de délai non validés.
- **Credible — faible :** aucune source opérationnelle n’est accessible dans le dépôt.
- **Easy — faible :** nécessite plusieurs horodatages, rapprochements et règles métier.
- **Robust — conditionnel :** médiane moins sensible aux valeurs extrêmes que la moyenne, mais dépend des interventions manquantes et des catégories comparées.

**Détournement possible :** exclure les interventions les plus longues ou les dossiers incomplets pour réduire artificiellement le délai médian.

**Garde-fou :** publier la part des interventions avec horodatages complets, le nombre d’exclusions, le P90, les effectifs par catégorie et les règles de censure ; le P90 est secondaire, la complétude est le garde-fou.

**Risque résiduel :** les délais observés reflètent aussi la gravité, l’accessibilité, le trafic, la disponibilité des équipes et les priorités opérationnelles ; une comparaison brute peut pénaliser des secteurs plus difficiles.

**Référence :** à compléter par Chantal après ouverture autorisée et profilage des données SDIS.  
**Bruit :** à compléter par Chantal (dispersion, catégories d’intervention, valeurs extrêmes, données censurées).  
**Seuil d’alerte :** à définir par Chantal et le propriétaire opérationnel après fixation d’un objectif de délai documenté.

---

### KPI-Q6 — Déficit maximal de ressources simultanément requises

**Rôle :** KPI principal Q6 · résultat de scénario / levier de dimensionnement.  
**Question et objectif associé :** Q6 — quels effectifs, compétences et engins faut-il pour couvrir plusieurs départs simultanés ? Objectif de travail : identifier, par compétence et type d’engin, le déficit maximal entre le besoin simultané d’un scénario validé et les ressources réellement disponibles sur la même plage.

**Définition et formule :**

Pour chaque plage t, compétence c et type d’engin e :

`Déficit(t,c,e) = max(0, besoin_scenario(t,c,e) − ressources_disponibles(t,c,e))`

`KPI-Q6 = max_t Déficit(t,c,e)`, publié séparément pour chaque couple (c,e) et scénario.

- Numérateur : nombre d’unités de ressource manquantes au pic, par compétence/type d’engin.
- Dénominateur : sans objet pour un déficit absolu ; si un taux de déficit est étudié ultérieurement, son dénominateur devra être le besoin de scénario strictement positif et il restera secondaire.
- Unité : personnes qualifiées ou engins, jamais additionnés dans une même unité.
- Le besoin doit être produit par une règle métier validée ; la disponibilité doit être horodatée et dédupliquée pour empêcher qu’une ressource soit comptée sur deux engagements simultanés.

**Paramètres et conséquence d’une variation :** nombre et localisation des départs simultanés, durée de chevauchement, compétence, type d’engin, disponibilité, indisponibilité, délai de relève et règles de mobilisation. À besoin constant, plus de ressources disponibles réduit le déficit ; à disponibilité constante, un scénario de besoin plus élevé augmente le déficit.

**Périmètre, période, granularité, fréquence :** événements/interventions × plage temporelle × centre/secteur × compétence/type d’engin. Scénarios historiques ou de stress explicitement étiquetés. Revue avant saison et après exercice / saison.

**Source et champs :** données opérationnelles SDIS et référentiel des moyens : identifiant d’engagement, ressource, type d’engin, compétence, centre, début/fin d’indisponibilité ou d’engagement, état de disponibilité horodaté, règles de besoin et scénario. Aucun de ces jeux ni dictionnaire n’est versionné dans le dépôt audité.

**Part des lignes utilisables :** aucune source de disponibilité ou de besoins n’est présente dans le périmètre audité. Part exploitable : **inconnue / non mesurable**. Un nombre de départs BDIFF par jour ne démontre pas la simultanéité et ne permet pas de déduire le besoin en engins ou personnels.

**Proxy, biais et sens du biais :** le nombre de journées avec plusieurs alertes BDIFF peut décrire une multiplicité journalière, mais pas un chevauchement temporel. L’utiliser comme proxy de simultanéité tendrait à surestimer le besoin si les événements sont éloignés dans le temps ; il pourrait aussi le sous-estimer si un événement exige plusieurs moyens. Il est donc reporté et ne remplace pas le KPI.

**Décision éclairée :** dimensionner les renforts, compétences, engins ou mutualisations nécessaires pour les scénarios validés, et identifier les plages où une ressource critique manque.

**Propriétaire et responsabilités :** propriétaire métier : direction opérationnelle SDIS 31 à nommer. Définition du scénario et validation métier : Steve avec le SDIS. Calcul/modèle : Ludovic. Données, disponibilité et historisation : Stéphane. Qualification des sources et droits : Maeva. Revue des règles, dédoublonnage, minimisation et risque : Chantal.

**RACER :**
- **Relevant — oui :** répond directement au dimensionnement des moyens pour plusieurs départs simultanés.
- **Accepted — bloqué :** scénarios, règles de besoin et unités doivent être validés par les responsables opérationnels.
- **Credible — faible :** aucune donnée de disponibilité ou de besoin n’est disponible dans le dépôt.
- **Easy — faible :** nécessite historisation des intervalles, règles d’allocation et résolution des chevauchements.
- **Robust — conditionnel :** résultat sensible aux hypothèses de scénario, à la disponibilité horodatée et au non-double-comptage.

**Détournement possible :** gonfler les besoins de scénario ou compter une ressource indisponible comme disponible afin de justifier ou minimiser un déficit.

**Garde-fou :** publier le taux de couverture des inventaires de disponibilité par plage, les hypothèses de scénario, les ressources non affectables et les contrôles de chevauchement ; faire signer la règle de besoin par le métier.

**Risque résiduel :** le maximum d’un scénario peut être dominé par un cas extrême peu représentatif ; il ne doit pas être interprété comme un besoin permanent ni comme une preuve de sous-dimensionnement sans validation opérationnelle.

**Référence :** à compléter par Chantal après accès autorisé, validation du dictionnaire et exécution de scénarios tracés.  
**Bruit :** à compléter par Chantal (variabilité des scénarios, plages rares, incertitude des disponibilités).  
**Seuil d’alerte :** à définir par Chantal avec le propriétaire opérationnel ; le seuil dépend de la tolérance métier au déficit, pas d’un niveau météo.

## 4. Indicateurs secondaires, garde-fous et contexte transversaux

| Indicateur | Classement | Question | Formule / unité | Statut et usage |
|---|---|---|---|---|
| Jours avec feu manqués | Secondaire complémentaire | Q2 | Compte des jours éligibles avec feu et niveau < seuil ; jours et, si souhaité, % du même dénominateur que la couverture | Non calculable tant que BDIFF et MDF-10 ne sont pas qualifiées. À publier avec la couverture, pas à supprimer comme doublon. |
| Taux d’activation météo | Secondaire | Q3 | Jours-département activés / jours-département éligibles × 100 | Dérivé de l’oracle Q3 ; utile pour comparer des périmètres de taille différente. |
| P90 du délai alerte–arrivée | Secondaire | Q5 | 90e percentile des durées valides ; minutes | Reporté à l’accès SDIS ; révèle la queue de distribution, ne remplace pas la médiane. |
| Nombre de scénarios/plages avec déficit | Secondaire | Q6 | Nombre de plages t où Déficit(t,c,e) > 0 ; plages | Non calculable sans ressources et besoins horodatés. |
| Disponibilité / complétude MDF | Garde-fou | Q2–Q4 | lignes météo valides / lignes attendues ou reçues du périmètre × 100 | À calculer à chaque ingestion ; distingue baisse d’activation et manque de données. |
| Couverture BDIFF démontrée | Garde-fou | Q1–Q2 | lignes/jours BDIFF qualifiés et raccordés / population attendue, si cette population est définie | Bloquée par la qualification des exports et l’exhaustivité ; pas de dénominateur inventé. |
| Part d’interventions avec horodatages complets | Garde-fou | Q5 | interventions avec horodatages valides / interventions éligibles × 100 | Non calculable sans données SDIS ; garde-fou contre l’exclusion des cas longs. |
| Couverture de l’inventaire des ressources | Garde-fou | Q6 | ressources avec statut daté et exploitable / ressources attendues du référentiel × 100 | Non calculable sans référentiel et historique SDIS. |
| Nombre brut de départs | Contexte | Q1 | nombre d’événements distincts ; événements | BDIFF non qualifiée ; utile avec le taux Q1, jamais seul pour classer l’exposition. |
| Niveau météo et nombre de jours par niveau | Contexte | Q2–Q4 | distribution des niveaux 1–4 ; jours-département | Décrit les conditions météo, pas les feux ni l’efficacité de la surveillance. |
| Surface brûlée | Contexte / impact multicausal | Q1–Q4 | somme des surfaces renseignées ; ha | Écartée comme KPI principal de seuil : dépend de la météo, du comportement du feu, des moyens et d’autres facteurs ; BDIFF non qualifiée. |
| Nombre de jours avec plusieurs alertes | Contexte exploratoire | Q6 | jours avec au moins deux alertes distinctes ; jours | Ne mesure pas la simultanéité ; ne pas le présenter comme déficit de moyens. |

## 5. Indicateurs écartés ou reportés — justification

| Indicateur candidat | Décision | Motif |
|---|---|---|
| Nombre brut de départs comme KPI Q1 | Écarté comme KPI principal ; conservé en contexte | Dépend de la taille du territoire et de l’exposition ; ne répond pas à la comparaison normalisée demandée. |
| Surface brûlée annuelle comme KPI Q1/Q2 | Écartée comme KPI principal | Impact multicausal, fortement influencé par la météo et la dynamique des grands feux ; ne permet pas d’isoler l’effet du seuil météo. |
| Jours météo de niveau élevé comme KPI Q2 | Reporté en contexte / Q3 | Mesure l’exposition météo ou la charge théorique, pas la couverture des jours avec feu. |
| Jours activés sans feu observé comme KPI de « fausse alerte » | Reporté | BDIFF non qualifiée et couverture incendie non démontrée ; absence de feu recensé ≠ absence de risque ni inutilité de la surveillance. À réexaminer seulement après preuve de couverture. |
| Coût monétaire de la surveillance | Reporté | Pas de coûts unitaires, temps-agent, organisation ni ressources SDIS validés. Les jours-département ne sont pas des euros. |
| Moyenne du délai comme seul KPI Q5 | Écartée au profit de la médiane | Sensible aux valeurs extrêmes ; P90 reste secondaire pour ne pas masquer les délais longs. |
| Distance centre–commune comme KPI Q5 | Reportée comme proxy éventuel | Distance géographique ≠ délai réel ; circulation, accès, disponibilité et départ des moyens absents. |
| Nombre de départs dans la même journée comme KPI Q6 | Écarté comme mesure de simultanéité | La simultanéité exige des intervalles horodatés qui se chevauchent. |
| Score composite Q1–Q6 | Écarté | Mélanger des unités, des niveaux de preuve et des décisions distinctes créerait une pondération arbitraire et masquerait les données manquantes. |
| Score unique couverture × coût | Écarté à ce stade | Pas de coûts validés ni de préférence métier pondérée ; garder couverture et charge visibles côte à côte. |
| Nombre de publications sur les réseaux sociaux | Écarté | Aucun lien direct démontré avec une décision Q1–Q6 ou une mesure de résultat opérationnel. |
| Nombre d’engins disponibles comme KPI autonome Q6 | Reporté comme contexte / composante | Sans compétence, disponibilité horodatée et besoins simultanés, un stock total ne révèle pas le déficit utile. |

## 6. Règles d’interprétation et pré-mortem

### 6.1 Règles impératives

1. **Pas de cible inventée.** Une cible SMART doit être datée, attribuée et justifiée par une décision et une méthode de fixation. Elle n’est pas déduite des seuils météo 2/3/4.
2. **Pas de seuil d’alerte automatique.** Le seuil d’action KPI doit préciser une valeur, une fenêtre d’observation, un propriétaire et une action. Il sera coordonné par Chantal.
3. **Pas de zéro par défaut.** Valeur absente, source non qualifiée, jointure manquante ou dénominateur nul = NULL / non calculable avec motif.
4. **Pas de confusion des grains.** Jour, jour-département, événement, intervention et ressource sont des unités différentes.
5. **Pas de causalité abusive.** Une association entre danger météo, feu observé, mobilisation et surface brûlée ne prouve pas qu’un seuil a causé ou évité un incendie.
6. **Pas de classement sans dénominateur.** Les taux sont accompagnés des effectifs, de la couverture et des exclusions.
7. **Pas de diffusion d’exports réservés.** Les fichiers et agrégats dépendant de BDIFF restent soumis à l’arbitrage provenance/droits du 8 décembre.

### 6.2 Pré-mortem — comment le dossier pourrait conduire à une mauvaise décision

| Scénario d’échec | Signal précurseur | Conséquence | Prévention / responsable |
|---|---|---|---|
| La couverture Q2 est présentée comme validée alors que seule MDF est disponible | Un taux Q2 est calculé à partir de l’oracle Q3 | Le décideur croit connaître les feux manqués alors que l’oracle ne contient aucun feu | Séparer strictement MDF et BDIFF ; Maeva/Stéphane fournissent la preuve, Ludovic contrôle la formule, Chantal valide |
| Le seuil le plus bas paraît « meilleur » parce que seule la couverture est montrée | Jours activés et charge absents du tableau | Surveillance potentiellement excessive et arbitrage déséquilibré | Afficher couverture, jours manqués et jours-département activés ensemble ; Steve valide le compromis |
| Une absence de ligne BDIFF est traitée comme absence de feu | Valeurs NULL remplacées par 0 ou anti-jointures ignorées | Couverture artificiellement gonflée, jours manqués artificiellement réduits | Zéro seulement si couverture d’observation prouvée ; contrôles d’anti-jointure par Stéphane/Chantal |
| Le taux Q1 classe des communes sur des bases forestières hétérogènes | Millésimes ou définitions de forêt différents | Mauvaise allocation territoriale et faux classement | Versionner le masque, COG et dénominateurs ; Maeva qualifie, Ludovic valide |
| Le KPI Q4 est présenté comme une tendance avec deux années | Conclusion générale tirée de 2024–2025 | Généralisation non fondée | Afficher le nombre d’années et limiter la conclusion à une comparaison descriptive |
| Les jours-département sont assimilés à des équipes ou à des coûts | Conversion en euros ou en vacations sans modèle local | Sous/surestimation de la charge réelle | Séparer charge météo et mobilisation réelle ; demander les coûts et règles au SDIS |
| Les interventions les plus longues sont exclues de Q5 | Taux d’horodatages complets faible ou exclusions non publiées | Délai médian artificiellement favorable | Garde-fou de complétude, P90 et registre des exclusions ; Chantal |
| Le nombre de feux dans une journée est présenté comme simultanéité Q6 | Aucun intervalle d’engagement n’est disponible | Besoin en engins et personnels mal dimensionné | Exiger les intervalles et disponibilités horodatés ; Stéphane et propriétaire SDIS |
| Les KPI deviennent des objectifs de performance sans capacité d’action | Aucune action n’est associée à une variation | Indicateurs décoratifs ou comportements de contournement (Goodhart) | Revalider le test « qui fait quoi différemment ? » avec le propriétaire avant promotion en KPI SMART |

## 7. Répartition de la coordination et critères de clôture

| Interlocuteur | Contribution attendue sur cette version |
|---|---|
| **Steve Landry Nono — coordination** | Valider les objectifs SMART à associer aux six décisions, confirmer les propriétaires métier et les options de décision ; arbitrer les priorités sans inventer de cibles SDIS. |
| **Stéphane Domi — pipelines** | Confirmer les champs et grains réellement disponibles dans les chargeurs, les taux de lignes utilisables, les clés de raccord, les exclusions et la reproductibilité des agrégats. |
| **Maeva Quenum — sources** | Confirmer les statuts de qualification, licences, versions et champs producteurs ; rouvrir BDIFF uniquement après clarification documentée ; maintenir l’attribution MDF/IGN. |
| **Chantal Camara — qualité et conformité** | Revoir RACER, biais, détournements, risques résiduels, référence, bruit et seuil d’alerte ; vérifier que les cibles SMART restent distinctes des seuils météo. |
| **Ludovic Tuekam — modèle décisionnel et KPI** | Maintenir l’unicité des KPI principaux, valider grains/formules/dénominateurs, les relations entre indicateurs et la traçabilité du modèle aux fiches. |

**Critères de clôture KPI-IND-01 :**
- six questions couvertes, un seul KPI principal par question ;
- classification explicite des secondaires, garde-fous, contextes et exclusions ;
- formules, grains, sources, champs connus/inconnus et complétude documentés ;
- aucune cible SDIS, valeur de référence ou seuil d’alerte fabriqué ;
- chaque fiche comprend le jugement RACER, un détournement, un garde-fou distinct et un risque résiduel ;
- les réserves BDIFF et MDF-10 restent visibles ;
- revue Steve / Stéphane / Maeva / Chantal consignée avant toute promotion en dossier final.

## 8. Convergence KPI-IND-02 — objectifs O1 à O4, références et seuils

Cette section complète les six fiches précédentes sans créer de fiches concurrentes. Elle reprend le diagnostic et les quatre objectifs candidats de Steve (#69), le plan d’attribution et le recalcul descriptif de Chantal (#66), ainsi que les unités et hypothèses de sources/coûts de Maeva (#65). Les six KPI Q1–Q6 restent les mesures de décision ; O1–O4 regroupent leurs usages pour éviter de multiplier les objectifs.

### 8.1 Arbre consolidé Q1–Q6 → O1–O4

| Objectif | Question(s) | Mesure principale de l’objectif | Rôle des fiches existantes | Statut |
|---|---|---|---|---|
| **O1 — Réduire la charge théorique de surveillance** | Q3, avec garde-fou Q2 | Réduction relative des jours-département activés en scénario J+1 ≥3 vs J+1 ≥2, sur les mêmes dates | Q3 mesure le mécanisme météo théorique ; Q2 protège la couverture des journées avec feu ; les heures réellement engagées sont le KPI opérationnel à collecter pour un pilote | Candidat analytique mesurable ; cible 50 % proposée, non approuvée ; aucune décision opérationnelle tant que Q2 n’est pas qualifié |
| **O2 — Préserver la couverture des journées avec feu** | Q2 | Couverture C/F (%) et jours-feu manqués (F−C) | Q2 est le garde-fou obligatoire d’O1, pas un bénéfice additionnel | Non calculable actuellement : BDIFF et MDF-10 non qualifiées |
| **O3 — Mieux cibler la prévention territorialement** | Q1 et Q4 | Q1 : départs / 1 000 ha forestiers / an ; Q4 : écart de taux d’activation météo et comparabilité temporelle | Q1 reste bloqué par BDIFF et l’actualisation du couvert ; Q4 est descriptif, il ne prouve pas une tendance de risque ou d’efficacité | Reporté comme objectif opérationnel ; prérequis de données et de décision non satisfaits |
| **O4 — Améliorer la capacité d’intervention** | Q5 et Q6 | Q5 : médiane des délais alerte–première arrivée (min) ; Q6 : déficit maximal par catégorie de ressource | Q5/Q6 sont deux dimensions complémentaires de la capacité ; ne pas les agréger dans un score | Reporté : données SDIS et définitions opérationnelles absentes |

### 8.2 O1 — cible de 50 % : définition, preuve et limites

**Formulation analytique candidate (seule cible chiffrée actuellement calculable).** Sur la fenêtre du 5 juin au 1er octobre 2027, pour la Haute-Garonne et le scénario météo J+1, réduire d’au moins 50 % le nombre de jours-département théoriquement activés au seuil ≥3 par rapport au nombre de jours-département qui auraient été activés au seuil ≥2 sur exactement les mêmes dates, après validation de la complétude MDF et de la convention MDF-10.

`Réduction relative théorique (%) = (S₂ − S₃) / S₂ × 100`

où S₂ et S₃ sont les nombres de jours-département activés, respectivement à J+1 ≥2 et J+1 ≥3, sur la même cohorte. La cible de 50 % signifie `S₃ ≤ 0,5 × S₂` (avec arrondi entier inférieur pour une règle de conformité). Si S₂ = 0, le taux de réduction est non défini et l’objectif doit être réexaminé ; il ne faut pas afficher 100 %.

**Références météo simulées, département 31, 119 jours communs par saison :**

| Saison | J+1 ≥2 (S₂) | J+1 ≥3 (S₃) | Écart S₂−S₃ | Réduction relative | Statut |
|---|---:|---:|---:|---:|---|
| 2024 | 16 | 1 | 15 jours-département | 93,75 % | Oracle #59, sous MDF-10 |
| 2025 | 51 | 10 | 41 jours-département | 80,39 % | Oracle #59, sous MDF-10 |
| 2026 | 99 | 35 | 64 jours-département | 64,65 % | Recalcul descriptif #66 sur fenêtre commune ; pas une clé de l’oracle historique #59 |

Ces trois résultats sont des comparaisons de scénarios sur les mêmes prévisions, pas des observations de patrouilles. Les deux années 2024–2025 sont les références historiques de l’oracle ; 2026 est un recalcul descriptif documenté par Chantal. La réduction historique n’est pas une estimation de la réduction future : elle ne prouve ni adhésion à la règle, ni diminution des heures, ni baisse des dépenses, ni absence d’effet sur les feux.

**Cible 2027 :** 50 % est un seuil de performance analytique proposé par Steve, à approuver avant le pilote. Ce n’est ni une cible officielle SDIS ni un seuil statistique d’alerte. Pour rendre l’objectif testable, figer avant la saison la règle réellement en vigueur, le calendrier, le fuseau, le périmètre, la complétude requise et la méthode de calcul. La règle J+1 ≥2 doit être la référence contrefactuelle ; si la doctrine réelle diffère, redéfinir la référence avant toute lecture des résultats.

**Garde-fou Q2 obligatoire :** ne modifier aucune règle opérationnelle si la couverture des jours avec feu sous le scénario ≥3 n’est pas mesurable sur une cohorte BDIFF autorisée et suffisamment couverte. La proposition de marge de dégradation nulle (0 point de pourcentage par rapport à ≥2) est un arbitrage candidat à faire approuver ; elle n’est pas validable actuellement, car C/F ne peut pas être calculé. En cas de couverture insuffisante, de F=0 ou de données non appariées, le résultat est NULL / indéterminé, jamais zéro.

**Mesure opérationnelle à ajouter au protocole, sans créer une nouvelle fiche concurrente :** heures de surveillance réellement engagées par jour éligible, définies avec le SDIS (agents, équipes, activités, dérogations, mutualisations). Cette mesure est nécessaire pour tester l’effet opérationnel. Les jours-département simulés restent le KPI analytique du mécanisme, pas un substitut aux heures réellement mobilisées.

**SMART — appréciation :** spécifique (département 31, J+1, seuils 2 et 3, fenêtre définie), mesurable (S₂ et S₃), attribuable (équipe projet pour le calcul ; propriétaire opérationnel SDIS à confirmer), réaliste (calcul météo reproductible sous MDF-10, mais cible à faire accepter), temporel (saison 2027 et bilan après délai de consolidation fixé avant pilote). L’objectif est SMART sur le plan analytique sous réserve des validations méthodologiques ; il n’est pas un engagement opérationnel tant que le décideur n’a pas validé la règle et le garde-fou Q2.

### 8.3 O2–O4 : ce qui est SMART aujourd’hui et ce qui ne l’est pas

- **O2 — couverture des journées avec feu :** conserver l’objectif de non-dégradation de couverture comme condition de sécurité de O1. Il ne peut pas devenir un objectif SMART chiffré tant que la référence C/F n’est pas mesurée et autorisée. La cible proposée de zéro point de dégradation doit être approuvée avant observation des résultats, et accompagnée de F, C, F−C, de la couverture de collecte et de l’incertitude.
- **O3 — ciblage territorial :** objectif métier pertinent mais non SMART à ce stade. Il manque une référence validée de fréquence de départs BDIFF, un dénominateur forestier homogène et une référence mesurée de répartition des moyens de prévention. Le pilote IGN du 31 (586 communes, masque 2022, COG 2025) n’est pas un classement de risque annuel et ne suffit pas à fixer une cible d’affectation.
- **O4 — capacité d’intervention :** objectif métier pertinent mais non SMART à ce stade. Médiane/P90 des délais, disponibilité des ressources et déficit simultané ne sont pas mesurés dans les données accessibles. La cible doit être fixée par le SDIS à partir de journaux opérationnels et d’un périmètre constant.

**Nombre d’objectifs véritablement SMART :** avec les références actuellement mesurées, un objectif analytique candidat (O1) peut être spécifié et testé sous MDF-10 et après approbation. O2 reste un garde-fou conditionnel ; O3 et O4 restent des objectifs de travail non SMART faute de référence. Il serait artificiel d’en annoncer trois à cinq en inventant une référence, une capacité, une échéance de disponibilité des sources ou une cible métier. Des objectifs analytiques de qualité des données pourront être formulés après que les propriétaires auront défini les populations attendues et les critères de complétude.

### 8.4 Unités et définitions harmonisées avec Maeva (#65)

- **Q1 :** départs distincts / 1 000 ha forestiers / an. Le masque IGN fournit des surfaces en m² : convertir en hectares par division par 10 000, puis appliquer le facteur 1 000. Le dénominateur pilote est le masque 2022 sur COG 2025 ; ce dénominateur statique ne doit pas être présenté comme surface forestière annuelle. Ne pas confondre 1 000 ha et 1 km² (1 000 ha = 10 km²).
- **Q2 :** couverture en %, avec `C/F × 100` ; jours-feu manqués en nombre `F−C` (et éventuellement en % du même F). Publier C, F, F−C, jours hors cohorte et complétude ensemble.
- **Q3 :** jours-département, une date du département 31 compte une unité. Le taux S/N est un indicateur secondaire en %. Un jour-département n’est ni un jour d’équipe, ni un agent-heure, ni une dépense.
- **Q4 :** différences de taux exprimées en points de pourcentage, pas en pourcentage relatif sauf si la formule de variation relative est explicitement annoncée.
- **Q5 :** minutes entre les deux horodatages opérationnels validés ; médiane principale, P90 secondaire.
- **Q6 :** unités séparées par catégorie (personnes qualifiées, équipes, type d’engin) ; ne jamais additionner des ressources hétérogènes dans un total unique.

### 8.5 Référence, bruit et seuil d’alerte — compléments de la revue #66

| Fiche | Référence disponible | Bruit / variabilité | Seuil d’alerte ou action |
|---|---|---|---|
| Q1 | Aucune référence BDIFF autorisée et qualifiée ; le masque forestier pilote ne mesure pas le risque | Non estimable ; petits effectifs, sous-déclaration, changements de périmètre et de masque | Aucun seuil chiffré ; alerte qualité si couverture ou millésime non comparable, avec action de suspendre le classement |
| Q2 | C/F non mesuré ; pas de référence de couverture | Non estimable ; rareté des jours avec feu, sous-déclaration, dépendance temporelle, incertitude de couverture | Garde-fou décisionnel : ne pas relever le seuil tant que la non-dégradation de couverture n’est pas démontrée ; marge 0 point proposée, non approuvée |
| Q3 | Références simulées 2024–2026 du tableau O1, 119 jours par saison pour le 31 | Trois saisons décrivent des écarts mais ne permettent pas d’estimer une dispersion résiduelle robuste ; jours successifs dépendants, saisonnalité intra-saison non analysée | Pas de seuil statistique calculable. Alerte de décision si charge dépasse la capacité de surveillance fixée avant saison ou incident critique un jour hors surveillance ; capacité/incident/escalade à définir par le SDIS |
| Q4 | 2024–2026, mêmes 119 dates, écarts interannuels observés à seuil/horizon constants ; descriptif uniquement | Pas de modèle de bruit résiduel ; trois saisons insuffisantes pour calibrer un seuil robuste | Pas de seuil statistique. Déclencher une revue si changement de source, de modèle météo, de fenêtre ou de couverture ; règle de gestion à formaliser |
| Q5 | Aucune référence SDIS disponible | Non estimable sans distribution d’interventions comparable ; médiane et P90 sensibles aux changements de codage et de composition | Pas de seuil de délai inventé ; définir avec le propriétaire opérationnel après mesure de référence |
| Q6 | Aucune référence de besoins/disponibilités horodatés | Non estimable ; scénarios rares, chevauchements, changements d’inventaire et hypothèses de besoin | Alerte décisionnelle si déficit positif sur ressource critique dans un scénario validé ; catégories, criticité et escalade à faire approuver |

**Distinction impérative :**
1. le **seuil météo** (niveau ≥2 ou ≥3) définit un scénario d’activation ;
2. la **cible SMART** (réduction relative proposée de 50 %) décrit un résultat visé ;
3. le **seuil d’alerte statistique** dépend du bruit et de la distribution, non estimables actuellement ;
4. le **seuil d’action opérationnelle** déclenche une décision (capacité dépassée, incident critique, déficit ressource) et doit être défini par le SDIS.
Ces quatre notions ne sont pas interchangeables.

### 8.6 Coûts, économies et garde-fous financiers — harmonisation #65

La réduction de 50 % porte exclusivement sur les **activations météo théoriques**. Elle ne signifie pas une réduction de 50 % des heures, des effectifs, des coûts budgétaires ou des interventions. La conversion nécessite les journaux d’heures réelles, les plannings, le mix de personnels, les règles de rémunération, les coûts évitables et le coût incrémental du dispositif.

Maeva (#65) distingue correctement coût moyen, coût complet et coût marginal évitable. Les repères nationaux IHTS (coefficients 1,25 puis 1,27) et SPV (35–75 % du taux horaire, enveloppe indicative 3,07–9,91 €/agent-heure avec hypothèses nationales) ne constituent pas des tarifs SDIS 31 validés. L’hébergement indicatif ne couvre pas à lui seul le coût complet du dispositif. Les hypothèses exploratoires #70 (agents × heures × fraction évitable, enveloppes de mise en place et de fonctionnement) restent des scénarios de sensibilité, pas des coûts constatés ni une référence budgétaire.

**Règle de publication :** présenter séparément jours-département théoriques, heures de surveillance réellement enregistrées, temps réaffectable, dépense marginale effectivement évitée et coût incrémental. Une heure libérée peut être réaffectée sans économie de trésorerie. ROI et économies réelles : non estimables avant données locales et protocole d’attribution.

### 8.7 RACER, garde-fous et pré-mortem — compléments transversaux

La grille RACER reste évaluée sur ses cinq critères dans chaque fiche. La revue #66 précise les éléments suivants à appliquer aux appréciations existantes :
- **Relevant :** juger le lien avec la décision O1–O4, pas seulement la disponibilité de la donnée.
- **Accepted :** validation du décideur SDIS requise pour la doctrine de référence, l’unité d’activation, les marges et les règles de décision ; l’approbation du groupe projet n’équivaut pas à une acceptation métier.
- **Credible :** tracer la source, le manifeste, le SHA, les dates, les clés, la cohorte, les lignes exclues et les hypothèses MDF-10/BDIFF.
- **Easy :** distinguer la simplicité de la formule du coût de collecte, de contrôle et d’intégration ; Q5/Q6 sont difficiles tant que les journaux SDIS manquent.
- **Robust :** contrôler petits effectifs, saisonnalité, dépendance des jours successifs, changements de saisie, de collecte, de doctrine, de périmètre et transferts de charge.

**Pré-mortem — ajouts à la matrice §6.2 :**

| Mode d’échec complémentaire | Signal précurseur | Biais / effet | Garde-fou et propriétaire |
|---|---|---|---|
| Changement de collecte MDF ou de modèle météo entre saisons | rupture de format, d’horodatage, de fréquence ou de distribution | hausse/baisse apparente des activations non imputable à la règle | versionner les archives et tester la cohorte commune ; Maeva/Stéphane |
| Changement de déclaration ou de couverture BDIFF | rupture du nombre de lignes, retards de déclaration, nouveaux filtres | couverture Q2 artificiellement améliorée ou dégradée | publier jours hors couverture, délais de consolidation et anti-jointures ; Maeva/Chantal |
| Changement de périmètre territorial ou de géographie forestière | COG, masque ou code commune différents | faux classement Q1/Q4 | figer les versions, historiser les correspondances et recalculer une base comparable ; Maeva/Ludovic |
| Report de patrouilles ou d’activité vers une autre unité | baisse des heures dans le périmètre pilote mais hausse ailleurs | faux gain opérationnel et transfert de charge | mesurer heures totales, équipes prêtées/reçues et activités hors périmètre ; propriétaire SDIS/Chantal |
| Application partielle ou dérogations non tracées à la règle ≥3 | écart entre seuil théorique et activations réelles | cible théorique atteinte sans changement réel, ou inversement | journaliser décision, dérogation, motif et heures par activation ; propriétaire SDIS |
| Cible de 50 % interprétée comme économies | conversion directe des jours en euros | promesse budgétaire infondée | séparer jours, agent-heures, temps réaffecté, dépense évitée et coût incrémental ; Steve/Chantal |

### 8.8 Lissage, petits effectifs et matrice « si… alors… »

**Lissage et agrégation.** Le polycopié recommande de comparer des fenêtres glissantes de trois ou cinq ans pour les phénomènes irréguliers, de publier les effectifs et de vérifier les résultats à la maille inférieure avant une conclusion agrégée. Application au dossier :
- Q1 : ne pas interpréter une année isolée ; dès que BDIFF est autorisée et qualifiée sur une profondeur suffisante, publier le taux annuel et une moyenne glissante 3 ans (5 ans si l’historique le permet), avec les nombres d’événements et les surfaces sous-jacentes. À ce jour, aucun lissage Q1 n’est calculable.
- Q2 : publier C, F, F−C et les jours hors couverture ; la rareté des jours avec feu interdit de conclure à partir d’un petit dénominateur. Pas de lissage qui masquerait un jour critique non couvert.
- Q3/Q4 : les trois saisons 2024–2026 permettent un descriptif de sensibilité, pas une estimation robuste du bruit ni une tendance. Les jours successifs sont dépendants ; ne pas traiter 119 jours comme 119 observations indépendantes. Les comparaisons départementales doivent être examinées avant agrégation régionale (risque de paradoxe de Simpson).
- Q5 : médiane pour le délai typique, P90 pour la queue ; moyenne seulement en complément si la question porte sur la charge totale de temps. Comparer à composition d’interventions constante.
- Q6 : conserver le maximum par catégorie et scénario, accompagné de la distribution des plages et de leur fréquence ; ne pas laisser un scénario extrême devenir une estimation du besoin permanent.

**Matrice « si… alors… » — règles à valider par le propriétaire métier :**

| KPI / condition | Alors — action proposée | Limite avant déclenchement |
|---|---|---|
| Q1 : source BDIFF, surface ou géographie non comparable | Suspendre le classement territorial et demander la qualification/correction de la source | Pas de rang ni de cible chiffrée tant que la couverture et le millésime ne sont pas prouvés |
| Q2 : couverture C/F inconnue, insuffisante ou F=0 | Ne pas relever le seuil météo ; ouvrir une revue de données et de sécurité | Aucun taux imputé à zéro ; marge de non-dégradation de 0 point encore à approuver |
| Q3 : charge simulée supérieure à la capacité de surveillance fixée avant saison, ou incident critique un jour non activé | Transmettre au responsable opérationnel pour revue de capacité, dérogation ou règle d’activation | Capacité, incident critique, journal de dérogation et escalade à définir avant pilote |
| Q4 : rupture de format, de couverture, de périmètre ou de convention entre saisons | Suspendre la comparaison interannuelle et recalculer une cohorte homogène | Une variation de taux ne déclenche pas seule une modification de doctrine |
| Q5 : médiane ou P90 dépasse le seuil de délai approuvé par le SDIS | Analyser secteur, catégorie d’intervention et disponibilité ; proposer une revue de prépositionnement | Seuil de délai et délai de consolidation à définir par le SDIS |
| Q6 : déficit positif sur une ressource déclarée critique dans un scénario validé | Escalader au responsable opérationnel pour arbitrage de renfort / mutualisation | Règles de besoin, criticité, disponibilité et non-double-comptage à valider |

Une zone verte/orange/rouge n’est pas attribuée tant que les références, le bruit et les seuils d’action ne sont pas approuvés. Le seuil d’alerte statistique et le seuil d’action opérationnelle restent deux objets distincts.

### 8.8 Supports pédagogiques et limites d’accès

L’alignement applique le polycopié MD5 « Définition de KPIs : mesurer pour décider » (séances 1 à 4, notamment la séance 3 du 7 décembre) : normalisation, lissage, moyenne/médiane, distinction cible/seuil d’action, Goodhart, petits effectifs, agrégation, fausses alertes et matrice « si… alors… ». Il applique aussi la fiche en treize champs et la distinction RACER (qualité de l’indicateur) / SMART (formulation de l’objectif).

Les trois supports distincts S1/S2/S3 annoncés comme transmis ne sont pas tous identifiables séparément dans les ressources actuellement accessibles. Les documents #65/#66/#69 fournissent les contributions de Maeva, Chantal et Steve utilisées ici ; si les originaux S1/S2/S3 contiennent des consignes supplémentaires non reprises dans le polycopié, il faudra les confronter à cette version avant clôture pédagogique. Aucun exemple chiffré du cas fictif Val-de-Lauze n’est repris comme donnée SDIS 31.

## 9. Références de travail

- [Atelier KPI 1 — dossier A–F du 19 novembre](../docs/kpi/atelier-01-2026-11-19.md) — indicateurs candidats, GQM, trois premières fiches et faisabilité déclarée.
- [Spécification v1 du 17 novembre](../docs/specification/specification-v1-2026-11-17.md) — questions Q1–Q6, formules candidates, grains et critères.
- [Faisabilité Q1–Q6](../docs/pedagogie/faisabilite-q1-q6-occitanie.md) — état des données et statuts de calculabilité.
- [Matrice questions × sources](../docs/sources/matrice.md) — besoins de données par question.
- [Arbitrage des sources du 8 décembre (#59)](../docs/sources/arbitrage-2026-12-08.md) — BDIFF non qualifiée, MDF sous conditions, MDF-10, oracle Q3 météo seul et pilote IGN.
- [PR #59 — arbitrage Sources](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/59) — validation du périmètre météo 168 clés et réserves.
- [PR #65 — sources, unités et hypothèses de coûts](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/65).
- [PR #66 — références descriptives et plan d’attribution](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/66).
- [PR #69 — diagnostic et objectifs O1–O4](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/69).
- [Polycopié « Définition de KPIs : mesurer pour décider »](https://drive.google.com/file/d/18yw2Zou93xKSQ50-SXAaYbuRR_S_3-HL/view) — méthode GQM, arbre, fiche KPI en treize champs, RACER, cibles et seuils d’action.
- [Atelier n° 1 — séance du 19 novembre](https://drive.google.com/file/d/1K7vTtiQt3VEOidCSQe_DkUXvmRlVzEm-/view) — cadrage, tri, GQM, trois fiches et faisabilité.
- [Dossier Drive pédagogique de l’atelier](https://drive.google.com/drive/folders/1iMk2890zeldg9ekIcnssBmdgeEZ9YF-J).

**Limite documentaire :** le polycopié MD5 et les contributions #65/#66/#69 sont intégrés. Les originaux séparés S1/S2/S3 restent à rapprocher s’ils contiennent des consignes spécifiques supplémentaires ; aucune donnée du cas fictif n’est transposée au SDIS 31.


## 10. Journal des corrections du 8 décembre

Cette section consigne les contrôles complémentaires demandés par Marine et les corrections issues des revues Chantal (#66) et Maeva (#65). Elle complète les fiches Q1–Q6 sans créer de fiche parallèle. Les trois blocs sont désormais explicités pour chaque KPI : **(1) cadrage et calcul**, **(2) temporalité et statut de la donnée**, **(3) détournement, garde-fou et risque résiduel**. Les champs déjà présents dans les fiches (formule, grain, source, faisabilité, RACER, décision, responsabilités) restent applicables ; les précisions ci-dessous prévalent en cas de formulation plus ancienne ou générique.

### 10.1 Convention transversale de temporalité et de statut

- **Date d’observation :** date à laquelle le phénomène ou l’événement est constaté/enregistré dans sa source. Elle n’est pas automatiquement la date à laquelle la prévision était disponible.
- **Date de validité :** date ou intervalle auquel se rapporte le phénomène ou le niveau météo. Pour MDF, elle reste à établir par la résolution de MDF-10 ; le champ brut `date` n’est pas renommé arbitrairement en date de validité.
- **Date d’extraction / ingestion :** date technique de collecte et de chargement, à conserver pour la traçabilité ; elle ne remplace ni observation ni validité.
- **Fréquence de mesure :** cadence de calcul possible ou prévue, distincte de la fréquence réelle de publication de la source. Une fréquence annuelle de restitution ne signifie pas que les données sources sont annuelles.
- **Mesuré / simulé :** « mesuré » désigne une observation issue d’une source qualifiée sur le phénomène concerné. Les activations calculées à partir des niveaux MDF sont des **activations météo théoriques / simulées**, même si leur calcul est reproductible. Les stress tests Q6 sont des scénarios simulés. Aucun résultat simulé ne devient une observation opérationnelle par agrégation.
- **Seuil météo / cible SMART / seuil d’alerte / seuil d’action :** le niveau météo 2, 3 ou 4 définit un scénario ; une cible SMART exprime un résultat visé ; un seuil d’alerte signale une anomalie statistique ou qualité ; un seuil d’action déclenche une décision métier. Les seuils d’alerte statistique non estimables restent explicitement « non estimables ».
- **NULL et non-calculabilité :** une source absente, non autorisée, non couverte, un dénominateur nul ou une jointure non démontrée produit une valeur NULL / non calculable, jamais un zéro implicite. Toute valeur de scénario doit porter le libellé « simulée » et ses hypothèses.

### 10.2 Q1 — Départs recensés pour 1 000 ha de forêt

**Bloc 1 — cadrage et calcul.** Numérateur : événements BDIFF distincts, localisés et admissibles selon une règle de type/période validée. Dénominateur : hectares forestiers du même territoire et d’un millésime géographique compatible. Unité : départs / 1 000 ha / an. La surface IGN en m² est convertie en ha par /10 000 ; 1 000 ha = 10 km². La superficie administrative n’est jamais un substitut à la surface forestière.

**Bloc 2 — temporalité et statut.** Date d’observation : date/heure de l’événement ou de première alerte BDIFF, champ exact à confirmer sur export autorisé. Date de validité : sans objet pour un événement observé ; période de rattachement annuelle selon la date métier validée. Date d’extraction : à historiser avec le lot BDIFF. Fréquence prévue : annuelle après consolidation de la saison ; calcul réel actuellement **non disponible**. Mesure : **non calculable** tant que provenance/droits/couverture BDIFF et compatibilité annuelle du masque ne sont pas établies. Les 586 communes du pilote IGN (masque 2022 sur COG 2025) décrivent un référentiel géographique, pas une mesure de départs ni un classement annuel.

**Bloc 3 — détournement, garde-fou et risque résiduel.** Détournement : écarter des événements non localisés, modifier le périmètre ou choisir un dénominateur favorable pour améliorer artificiellement un taux. Correction : publier séparément le volume d’événements non localisés/rejetés, les doublons, les événements appariés, les communes attendues/couvertes et les hectares retenus ; distinguer le contrôle d’une ligne du jugement sur la qualité du taux agrégé. Si la complétude territoriale est insuffisante ou hétérogène, suspendre le classement. Garde-fou : afficher ensemble taux, nombre brut, surface, couverture et effectifs ; ne classer que des territoires comparables. Risque résiduel : sous-déclaration et évolution du masque peuvent déplacer le taux dans un sens indéterminé ; un taux descriptif ne prouve pas l’efficacité de la prévention.

**Référence / bruit / alerte corrigés selon Chantal.** Référence indisponible : retenir seulement des années complètes autorisées, événements distincts localisés et masque compatible, puis publier effectifs, hectares, versions et exclusions. Bruit non estimable faute de série homogène et d’historique de couverture déclarative. Seuil d’alerte non estimable : avant tout classement, Steve et le métier doivent fixer une règle de comparabilité de couverture et un minimum d’information ; un écart compatible avec l’incertitude déclenche d’abord une revue des données, pas une action territoriale automatique.

### 10.3 Q2 — Couverture des jours avec feu par seuil météo

**Bloc 1 — cadrage et calcul.** KPI principal : C/F × 100, où C est le nombre de jours-département éligibles avec feu couverts par le niveau météo ≥ s, et F le nombre total de jours-département éligibles avec feu sur la même cohorte. KPI secondaire : jours manqués F−C, en nombre et éventuellement en % de F. Publier toujours C, F, F−C, jours hors couverture, lignes non appariées et complétude. Si F=0, couverture non définie.

**Bloc 2 — temporalité et statut.** Date d’observation : date/heure de l’événement BDIFF, à confirmer sur export autorisé. Date de validité : jour départemental auquel s’applique le niveau MDF J+1/J+2, actuellement non confirmé à partir de `date` (MDF-10 ouvert). Date d’extraction : lot/version BDIFF et MDF à tracer séparément. Fréquence prévue : recalcul exploratoire par saison et seuil/horizon, bilan annuel après consolidation. Mesure réelle : **non calculable** ; l’oracle Q3 MDF seul ne contient aucun événement BDIFF. Les résultats Q3 ne sont pas une référence de couverture Q2.

**Bloc 3 — détournement, garde-fou et risque résiduel.** Détournement : exclure les jours avec feu difficiles à apparier, changer la cohorte entre seuils, ou faire passer une hausse de couverture apparente pour un gain en masquant les jours hors couverture. Correction : publier anti-jointures, C, F, F−C et couverture de collecte ; aucune absence de correspondance ne vaut absence de feu. Le biais directionnel du taux est **indéterminé** : si les feux manquants concernent surtout les jours activés, la couverture observée peut baisser ; le sous-comptage des jours manqués demeure un risque. Garde-fou : ne pas relever le seuil météo tant que la couverture des jours avec feu sous le scénario proposé n’est pas mesurable sur une BDIFF autorisée et suffisamment couverte. La marge candidate de non-dégradation de 0 point reste à approuver. Risque résiduel : une couverture source incomplète peut fausser à la fois le numérateur et le dénominateur.

**Référence / bruit / alerte corrigés selon Chantal.** Référence indisponible tant que BDIFF et MDF-10 ne sont pas qualifiées. Après qualification, figer la cohorte commune par département et jour valide, publier jours avec feu, couverts, manqués et hors couverture. Bruit non estimable sans saisons autorisées/comparables et dénominateur feu suffisant. Seuil d’alerte non estimable : le métier doit fixer une marge maximale de dégradation et une règle de lecture des jours manqués avant pilote ; franchissement avec couverture démontrée déclenche une revue de la règle.

### 10.4 Q3 — Jours-département activés par seuil et horizon

**Bloc 1 — cadrage et calcul.** KPI principal : nombre de jours-département dont le niveau météo atteint le seuil s pour l’horizon h ; KPI secondaire : S/N × 100, où N est le nombre de jours-département de la cohorte éligible. Un jour du département 31 compte une unité, quels que soient le nombre d’équipes ou d’agents. L’unité n’est ni jour d’équipe, ni agent-heure, ni coût.

**Bloc 2 — temporalité et statut.** Date d’observation : date de publication/extraction de la prévision à tracer au niveau du lot. Date de validité : jour auquel la prévision J+1/J+2 se rapporte ; convention exacte subordonnée à MDF-10, ne pas déduire la validité du seul champ brut `date`. Fréquence de source : archives par échéance disponibles dans les lots ; fréquence de calcul : par jour/horizon/seuil, agrégée par saison. Les valeurs 2024–2025 sont **simulées / théoriques**, calculées à partir de prévisions météo, et réconciliées avec l’oracle #59 ; 2026 est un recalcul descriptif sur fenêtre identique, sans oracle historique #59. Aucune de ces valeurs ne mesure des patrouilles réellement engagées.

**Bloc 3 — détournement, garde-fou et risque résiduel.** Détournement : présenter les jours-département comme des jours d’équipe, agent-heures ou économies ; choisir une fenêtre favorable ; ignorer les dérogations ou les jours hors surveillance. Garde-fou : publier seuil, horizon, fenêtre, dénominateur N, cohorte, version MDF, MDF-10 et séparation stricte avec les heures réellement enregistrées. Mesurer en complément les heures réelles par jour, les équipes, dérogations et motifs avant toute conclusion opérationnelle. Risque résiduel : dépendance des jours successifs, variabilité météo et différence entre règle théorique et application terrain.

**Référence chiffrée corrigée selon Chantal (#66), 31, 119 jours communs par saison, J+1 :**

| Saison | ≥2 (jours-département simulés) | ≥3 (jours-département simulés) | Écart absolu | Réduction relative simulée |
|---|---:|---:|---:|---:|
| 2024 | 16 | 1 | 15 | 93,75 % |
| 2025 | 51 | 10 | 41 | 80,39 % |
| 2026 | 99 | 35 | 64 | 64,65 % |

Les valeurs 2024–2025 sont réconciliées avec l’oracle MDF #59 ; 2026 est un recalcul descriptif à fenêtre identique, sans oracle. Référence sous réserve MDF-10. Bruit non estimable : à ≥3, écarts successifs +9 et +25 jours ; trois saisons et des jours potentiellement dépendants ne permettent pas de séparer tendance et variabilité résiduelle. Seuil statistique non estimable. Seuil d’action proposé : si la charge prévisionnelle dépasse la capacité de surveillance fixée avant saison en heures ou équipes disponibles, le responsable désigné révise le planning ; capacité et responsable à valider par le SDIS.

### 10.5 Q4 — Écart interannuel du taux d’activation météo

**Bloc 1 — cadrage et calcul.** Comparer le taux d’activation S/N × 100 à seuil, horizon, territoire, fenêtre et règles identiques. Exprimer l’écart absolu en **points de pourcentage**. Une variation relative en % n’est permise que si sa formule et sa base sont explicites. Le nombre de jours et le dénominateur N doivent accompagner chaque taux.

**Bloc 2 — temporalité et statut.** Date d’observation : date de publication/extraction de la prévision MDF, lot/version à tracer. Date de validité : jour prévu pour J+1/J+2, sous réserve MDF-10. Fréquence : calcul quotidien puis comparaison annuelle sur fenêtre constante. Statut : **descriptif simulé**, pas observation de charge terrain. Référence disponible : 31, J+1 ≥3, fenêtre commune de 119 jours ; 2024 et 2025 proviennent de l’oracle #59, 2026 est recalculé descriptivement à fenêtre identique, sans oracle.

**Bloc 3 — détournement, garde-fou et risque résiduel.** Détournement : présenter un écart de trois saisons comme tendance robuste, comparer des dénominateurs différents ou agréger des départements avant d’examiner les mailles. Garde-fou : comparer à seuil/horizon/fenêtre constants, publier les dénominateurs, contrôler ruptures de source/modèle/couverture et examiner d’abord les résultats départementaux. Risque résiduel : trois saisons ne caractérisent pas le bruit ; saisonnalité et dépendance temporelle peuvent expliquer une partie des écarts.

**Référence / bruit / alerte corrigés selon Chantal.** Pour le 31 à J+1 ≥3, les taux sont calculés sur 119 jours : 0,84 % en 2024 (1/119), 8,40 % en 2025 (10/119), 29,41 % en 2026 (35/119). Écarts : +7,56 points puis +21,01 points. Le second écart utilise 2026 sans oracle historique ; descriptif sous MDF-10. Bruit non estimable : deux écarts successifs sur trois saisons ne caractérisent pas une variation habituelle. Après constitution d’une série homogène plus longue, vérifier tendance et comparabilité, puis dispersion des résidus sur saisons de validation. Seuil d’alerte statistique non estimable ; après calibration, un dépassement déclenchera une revue de couverture, calendrier et régime météo avant tout changement de scénario.

### 10.6 Q5 — Médiane du délai alerte–première arrivée

**Bloc 1 — cadrage et calcul.** Unité : minutes. KPI principal : médiane des durées entre horodatage d’alerte validé et première arrivée opérationnelle validée. KPI secondaire : P90. Publier effectif, part d’horodatages complets, exclusions, catégories et secteurs comparés. Ne pas mélanger délais d’appel, de départ et d’arrivée.

**Bloc 2 — temporalité et statut.** Date d’observation : horodatage d’alerte et d’arrivée réellement enregistrés pour chaque intervention. Date de validité : intervalle opérationnel de l’intervention ; sans prévision météo associée, pas de date de validité MDF. Date d’extraction/ingestion : journal SDIS versionné. Fréquence prévue : suivi mensuel ou saisonnier après mise à disposition et qualification des journaux ; bilan annuel. Statut : **non calculable**, aucune donnée opérationnelle SDIS versionnée disponible. Toute valeur d’exemple ou simulation pédagogique doit être identifiée comme fictive et ne peut constituer une référence SDIS.

**Bloc 3 — détournement, garde-fou et risque résiduel.** Détournement : exclure les interventions lentes ou incomplètes, modifier le point de départ du délai, ou améliorer la médiane en changeant la composition des interventions. Garde-fou : publier taux d’horodatages complets, effectifs, exclusions, médiane et P90 par catégories comparables ; contrôler censure, interventions multiples et changements de codage. Risque résiduel : médiane/P90 sensibles à la composition, à la qualité de saisie et aux événements extrêmes ; le délai ne mesure pas seul la qualité de l’intervention.

**Référence / bruit / alerte corrigés selon Chantal.** Référence indisponible sans données SDIS autorisées. Figer définition des horodatages, population et catégories ; établir médiane, P90 et effectif avec taux d’horodatage complet. Bruit non estimable : examiner les catégories comparables, changements de composition, censure et dossiers incomplets avant de caractériser la dispersion. Seuil d’alerte non estimable : le propriétaire SDIS fixe objectif de délai, fenêtre et couverture minimale ; dépassement défendable entraîne une revue des catégories, secteurs et moyens par l’exploitation.

### 10.7 Q6 — Déficit maximal de ressources simultanément requises

**Bloc 1 — cadrage et calcul.** Calculer séparément par ressource/compétence/type d’engin : déficit = max(0, besoin simultané − ressources disponibles simultanément). Unités distinctes : personnes qualifiées, équipes, types d’engins ; aucune somme d’unités hétérogènes. Publier le scénario, la plage temporelle, le besoin, la disponibilité, le déficit et les règles d’affectation.

**Bloc 2 — temporalité et statut.** Date d’observation : horodatages réels des engagements et états de disponibilité si les journaux SDIS sont fournis. Date de validité : intervalle de disponibilité et plage de besoin du scénario ; ils doivent se recouvrir pour établir la simultanéité. Date d’extraction : lot des journaux et version de l’inventaire. Fréquence prévue : calcul par plage/scénario, puis revue saisonnière. Statut réel : **non calculable** faute de besoins, disponibilités horodatées et règles validées. Les scénarios de stress sont **simulés** et doivent être publiés à part, avec hypothèses ; ils ne sont pas des déficits observés.

**Bloc 3 — détournement, garde-fou et risque résiduel.** Détournement : supposer toutes les ressources disponibles, compter deux fois une ressource mutualisée, ignorer les chevauchements, ou sommer des catégories incompatibles. Garde-fou : disponibilité horodatée, affectation exclusive par centre/catégorie/plage, contrôle des personnes polyvalentes et engins mutualisés sur une même plage, règle explicite de non-double-comptage, inventaire historisé et validation des besoins. Ajouter au pré-mortem le risque qu'une ressource polyvalente ou un engin mutualisé soit compté simultanément dans plusieurs catégories ou centres. Risque résiduel : hypothèses de besoin, indisponibilités non tracées, mutualisation et scénarios extrêmes peuvent déplacer le déficit estimé.

**Référence / bruit / alerte corrigés selon Chantal.** Référence réelle indisponible sans historique des engagements, disponibilités horodatées et règles de besoin validées. Figer un catalogue de scénarios de référence et publier séparément stress tests et situations observées. Bruit réel non estimable ; pour les scénarios, tester la sensibilité aux durées, disponibilités et règles d’affectation sans convertir les écarts simulés en variabilité observée. Seuil statistique non estimable. Seuil d’action : le métier fixe la marge de déficit admissible par ressource critique et par plage ; déficit confirmé au-delà de cette marge déclenche un contrôle de disponibilité et un examen des renforts.

### 10.8 Contrôle final des quatre notions de seuil

| Notion | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 |
|---|---|---|---|---|---|---|
| Seuil météo | Sans objet | Scénarios ≥2/≥3/≥4 | Scénarios ≥2/≥3/≥4 | Scénario fixé pour comparer les saisons | Sans objet | Paramètre de scénario si utilisé, à documenter |
| Cible SMART | Aucune validée | Garde-fou de couverture candidat, non mesuré | O1 : réduction théorique de 50 % candidate, non opérationnelle | Aucune cible distincte validée | Aucune validée | Aucune validée |
| Seuil d’alerte statistique | Non estimable | Non estimable | Non estimable | Non estimable | Non estimable | Non estimable |
| Seuil d’action | Suspendre le classement si comparabilité/couverture insuffisante | Ne pas relever le seuil si couverture non démontrée | Revue planning si capacité validée dépassée | Revue données si rupture de comparabilité | Revue exploitation si délai dépasse seuil SDIS approuvé | Escalade si déficit validé dépasse marge métier approuvée |

### 10.9 Journal synthétique des corrections effectuées le 8 décembre

1. **Q1 :** référence, bruit et alerte explicitement marqués indisponibles/non estimables ; ajout du volume d’événements non localisés/rejetés et séparation entre contrôle ligne et qualité du taux agrégé.
2. **Q2 :** correction du biais directionnel : sens du biais sur la couverture indéterminé selon la distribution des feux manquants ; ajout de C, F, F−C, jours hors couverture et anti-jointures ; maintien du blocage BDIFF/MDF-10.
3. **Q3 :** séparation explicite des activations météo simulées des patrouilles/heures réelles ; précision des références 2024–2026 et de l’absence d’oracle historique 2026 ; bruit et seuil statistique non estimables ; seuil d’action relié à une capacité métier encore à valider.
4. **Q4 :** références converties en points de pourcentage ; calcul descriptif des taux sur 119 jours et distinction 2024–2025 oracle / 2026 recalcul ; aucune tendance robuste revendiquée.
5. **Q5 :** temporalités des horodatages précisées ; médiane/P90, effectifs et complétude exigés ; référence, bruit et seuil non estimables sans données SDIS.
6. **Q6 :** distinction explicite entre déficit observé et stress test simulé ; contrôle d’affectation exclusive des ressources polyvalentes et mutualisées ; aucune référence réelle inventée.
7. **Toutes les fiches :** ajout de la séparation date d’observation / date de validité / date d’extraction, fréquence source / fréquence de calcul, valeur mesurée / simulée, seuil météo / cible SMART / alerte / action ; réexamen des détournements, garde-fous et risques résiduels.
8. **Coordination :** revue Chantal #66 et Maeva #65 intégrées. Les points métier qui nécessitent encore un arbitrage (couverture minimale, capacité disponible, marges de délai/déficit, règles de dérogation) sont laissés à valider et non transformés en seuils chiffrés.
9. **Limite pédagogique :** le polycopié MD5 et les contributions #65/#66/#69 sont les supports effectivement accessibles et intégrés. Les originaux séparés S1/S2/S3 de Marine ne sont pas identifiés individuellement dans les ressources accessibles ; leur conformité intégrale ne peut donc pas être certifiée sur cette seule base.
