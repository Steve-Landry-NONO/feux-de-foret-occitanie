# Glossaire métier — Feux de forêt Occitanie / SDIS 31

**V1 proposée le 8 décembre 2026 — coordination assistée par ChatGPT ; revue humaine et métier à effectuer.** Le SDIS 31 est le commanditaire du cas pédagogique, non un client ayant validé ces règles. Ce document remplace la V0 de dix termes (conservée dans l'historique Git). 70 notions ; les termes techniques détaillés restent dans le [complément de Chantal](pedagogie/glossaire-qualite-territoire.md), dont les propositions restent à valider. Les définitions sont des reformulations, pas des citations de doctrine ni des consignes d'intervention.

## Statuts et références

- **S** [Lexique SDIS 31](https://www.sdis31.fr/lexique/) : sigles documentés ; leur rôle est expliqué à des fins pédagogiques. [Prévention feux SDIS 31](https://www.sdis31.fr/conseils-prevention/les-feux-de-forets/).
- **B** [Définitions BDIFF](https://bdiff.agriculture.gouv.fr/aide/definitions) : définition producteur documentée ; couverture, droits et provenance des exports non qualifiés.
- **M** [Météo des forêts, Météo-France](https://meteofrance.com/actualites/la-meteo-des-forets-sinformer-sur-le-danger-de-feux) ; **A** [Appui opérationnel Météo-France](https://meteofrance.com/actualites/meteo-france-en-appui-a-la-lutte-contre-les-feux-de-forets).
- **G** [Géorisques — feux](https://www.georisques.gouv.fr/minformer-sur-un-risque/feu-de-foret) et [glossaire](https://www.georisques.gouv.fr/glossaire).
- **T** [Catalogue des guides de techniques opérationnelles](https://www.securite-civile.interieur.gouv.fr/documentation/doctrines-et-techniques-professionnelles/sapeurs-pompiers-guides-de-techniques-operationnelles.html) : orientation documentaire, définitions de travail à confronter au guide et à un professionnel ; le PDF n'a pas été analysé dans cette contribution.
- **I** [Arbitrage IGN du 8 décembre](sources/arbitrage-2026-12-08.md).
- **P** Convention/proposition du projet, **à valider** ; si associée à une source, la règle de calcul ou l'interprétation locale reste à valider. Sources web consultées le 08/12/2026. Aucune validation SDIS obtenue. Les données absentes ne doivent pas être simulées comme des observations.

## Question centrale : qu'est-ce qu'un feu dangereux ?

Il n'existe pas dans les preuves du projet de seuil local validé. Distinguer quatre axes : (1) dynamique du feu (propagation, intensité, météo, combustible, relief), (2) enjeux menacés et vulnérabilité (personnes, habitats, infrastructures), (3) difficulté de réponse (accessibilité, ressources, sécurité des intervenants, simultanéité), (4) dommages constatés (surface et autres conséquences). Les trois premiers éclairent l'anticipation ou la priorité ; le quatrième relève du bilan. Exemple **fictif** : deux hectares près d'habitations et en progression rapide peuvent appeler une attention plus urgente que cent hectares déjà maîtrisés sans enjeu immédiat identifié. Ce n'est pas une règle d'engagement. Aucun score composite, poids ou seuil arbitraire n'est retenu. Notre fréquence Q1 ne mesure pas cette criticité.

**Alerte essentielle :** la MDF publique informe et sensibilise ; Météo-France indique explicitement qu'elle ne vise pas les services de secours, qui bénéficient d'outils spécialisés. Nos seuils sont des scénarios exploratoires, pas une prescription opérationnelle. Un jour rouge sans feu n'invalide pas la prévention ; un jour vert n'exclut pas un incendie.

## Incendie et comportement

| ID | Terme | Définition de travail | Application / mesure / limite | Réf. |
|---|---|---|---|---|
| GLO-001 | Départ de feu | Éclosion d'un incendie ; l'heure réelle peut précéder sa détection. | Q1/Q2 ; utiliser la première alerte comme approximation temporelle, pas l'heure d'éclosion. | B, P |
| GLO-002 | Feu de forêt | Incendie né en forêt ou qui atteint forêt ou autres terres boisées ; en aire méditerranéenne, les maquis et garrigues sont aussi inclus selon BDIFF. | Q1/Q2 ; filtre type F à contrôler ; ne pas assimiler tout feu végétal à F. | B |
| GLO-003 | Feu de végétation | Incendie touchant des végétaux, y compris des milieux non forestiers. | Q1 ; hors filtre F si la classification source l'exclut. | B, G |
| GLO-004 | Feu naissant | Incendie à un stade initial, avant développement important ; aucun seuil universel retenu ici. | Q5 ; enjeu d'arrivée rapide ; stade non observé. | T, P |
| GLO-005 | Combustible végétal | Matière végétale susceptible de brûler, dont l'état hydrique influence le comportement. | Q2 ; données de végétation détaillées absentes. | M |
| GLO-006 | Propagation | Extension du feu dans l'espace et le temps. | Q5 ; vitesse en m/min ou km/h si mesurée ; non disponible. | T, P |
| GLO-007 | Intensité du feu | Importance du dégagement d'énergie de la combustion ; distincte de la surface finale. | Q5/Q6 ; intensité de front en kW/m si mesurée ; absente. | T, P |
| GLO-008 | Feu de surface | Feu progressant principalement dans les combustibles proches du sol. | Q5/Q6 ; comportement non identifié dans nos données. | T, P |
| GLO-009 | Feu de cimes | Feu affectant les houppiers des arbres. | Q5/Q6 ; comportement non identifié dans nos données. | T, P |
| GLO-010 | Reprise de feu | Nouvelle activité de combustion après une diminution ou maîtrise apparente. | Q6 ; besoin de suivi ; distinguer reprise et nouvel événement avec identifiants. | T, P |

## Danger, risque et enjeux

| ID | Terme | Définition de travail | Application / mesure / limite | Réf. |
|---|---|---|---|---|
| GLO-011 | Danger météorologique | Conditions favorisant l'éclosion et le développement du feu, indépendamment de la présence d'un incendie. | Q2/Q3 ; catégorie MDF, pas probabilité calibrée. | M |
| GLO-012 | Aléa | Possibilité d'un phénomène dangereux en un lieu donné, avec intensité et occurrence. | Q1/Q4 ; la fréquence historique n'en est qu'un indicateur partiel. | G |
| GLO-013 | Enjeux | Personnes, biens, activités ou milieux susceptibles d'être affectés. | Q1/Q5 ; inventaire géolocalisé absent. | G |
| GLO-014 | Exposition | Présence d'enjeux dans un espace susceptible d'être affecté. | Q1 ; notre exposition forestière est un dénominateur, pas une carte des personnes menacées. | G, P |
| GLO-015 | Vulnérabilité | Sensibilité des enjeux aux dommages et capacité à y faire face. | Q1/Q5 ; non mesurée. | G |
| GLO-016 | Risque | Combinaison du phénomène dangereux et des enjeux exposés, en tenant compte de leur vulnérabilité. | Q1/Q4 ; ne pas confondre avec fréquence seule. | G |
| GLO-017 | Gravité constatée | Importance des dommages réellement observés, humains, matériels ou environnementaux. | Q4 ; superficie finale = proxy partiel, pas bilan complet. | G, P |
| GLO-018 | Criticité opérationnelle | Priorité d'attention d'une situation au regard de sa dynamique, des menaces et des capacités de réponse. | Q5/Q6 ; définition analytique proposée, pas échelle officielle SDIS. | P |
| GLO-019 | Feu dangereux | Expression contextuelle : feu pouvant menacer des enjeux ou les intervenants, ou dépasser les capacités de maîtrise ; évaluation évolutive. | Q5/Q6 ; aucun label ni seuil de dangerosité validé. | P |
| GLO-020 | IFM | Indice Forêt Météo : indicateur de danger lié aux conditions météorologiques. | Q2 ; ne pas convertir directement en catégorie MDF ; valeur brute absente. | A |
| GLO-021 | Météo des forêts (MDF) | Information publique départementale de prévention pour les deux jours suivants. | Q2/Q3 ; proxy pédagogique, non outil de commandement SDIS. | M |
| GLO-022 | Danger faible / modéré / élevé / très élevé | Quatre catégories MDF, codées 1/2/3/4 dans nos archives ; 3 et 4 sont deux niveaux distincts. | Q2/Q3 ; scénarios >=2, >=3, >=4 ; aucune règle SDIS confirmée. | M, P |
| GLO-023 | Échéance J+1 / J+2 | Jour de validité suivant ou deuxième jour suivant la production. | Q2/Q3 ; champs niveau_j1/j2 ; équivalence date/Reference_time à confirmer. | M, P |

## Territoire et prévention

| ID | Terme | Définition de travail | Application / mesure / limite | Réf. |
|---|---|---|---|---|
| GLO-024 | Massif forestier | Ensemble forestier territorial ; son contour dépend du référentiel retenu. | Q1 ; aucun découpage opérationnel de massif validé. | P |
| GLO-025 | Interface habitat-forêt | Zone de contact entre constructions et végétation susceptible de propager un incendie. | Q1/Q5 ; données spécifiques absentes. | G, P |
| GLO-026 | Surface forestière | Superficie du couvert forestier défini par une source et un millésime. | Q1 ; ha ; pilote IGN, pas superficie administrative. | I, P |
| GLO-027 | Surface parcourue | Étendue totale traversée par le feu, toutes catégories de végétation confondues. | Q1/Q4 ; ha ; distincte de la seule surface forestière touchée. | B |
| GLO-028 | Surface administrative | Superficie du territoire communal ou départemental, tous usages du sol confondus. | Q1 ; repli distinct du ratio par forêt. | P |
| GLO-029 | Exposition forestière | Superficie forestière de référence utilisée comme dénominateur territorial. | Q1 ; événements pour 1 000 ha ; millésime et couverture à indiquer. | P |
| GLO-030 | DFCI | Défense des forêts contre l'incendie : ensemble de mesures et aménagements de prévention et de lutte. | Q1/Q5 ; inventaire des équipements non disponible. | G, P |
| GLO-031 | Accessibilité | Possibilité pour les moyens de rejoindre et d'opérer dans un secteur, selon réseau et terrain. | Q5 ; distances routières seules insuffisantes. | P |
| GLO-032 | Point d'eau | Ressource utilisable pour l'alimentation en eau, sous réserve d'accessibilité et disponibilité. | Q5/Q6 ; localisation et capacité non disponibles. | P |
| GLO-033 | Guet | Observation d'un secteur pour détecter et signaler rapidement un départ de feu. | Q1/Q3 ; modalités locales à confirmer. | P |
| GLO-034 | Patrouille | Surveillance mobile d'un secteur à des fins de prévention ou détection. | Q1/Q3 ; durée, effectifs et itinéraires locaux inconnus. | P |
| GLO-035 | Emprise géographique | Territoire effectivement couvert par une observation ou un référentiel. | Q1–Q6 ; département MDF ≠ localisation précise d'un feu. | P |

## Organisation et intervention

| ID | Terme | Définition de travail | Application / mesure / limite | Réf. |
|---|---|---|---|---|
| GLO-036 | SDIS | Service départemental d'incendie et de secours ; organisation départementale des secours. | Q1–Q6 ; SDIS 31, organisme réel pris comme commanditaire du cas pédagogique, sans mandat opérationnel. | S |
| GLO-037 | CIS | Centre d'incendie et de secours ; implantation de moyens et d'équipes. | Q5/Q6 ; inventaire et disponibilité nécessaires. | S |
| GLO-038 | CTA | Centre de traitement de l'alerte ; réception et traitement des demandes de secours. | Q5 ; horodatages internes nécessaires. | S |
| GLO-039 | CODIS | Centre opérationnel départemental d'incendie et de secours ; coordination opérationnelle départementale. | Q5/Q6 ; heure de réception BDIFF distincte de l'arrivée. | S, B |
| GLO-040 | COS | Commandant des opérations de secours ; responsable de la conduite opérationnelle des secours. | Q5/Q6 ; décisions sur intervention réelle hors modèle. | S |
| GLO-041 | SDACR | Schéma départemental d'analyse et de couverture des risques. | Q1/Q5/Q6 ; document local et objectifs de couverture à obtenir. | S |
| GLO-042 | Première alerte | Horodatage où l'information du départ parvient au CODIS selon BDIFF. | Q2/Q5 ; pas heure certaine d'éclosion, départ engin ou arrivée. | B |
| GLO-043 | Intervention | Opération de secours mobilisant des moyens ; relation avec événement à qualifier. | Q5/Q6 ; identifiants opérationnels absents. | P |
| GLO-044 | Engagement | Affectation de moyens à une opération. | Q5/Q6 ; horodatage et convention SDIS à obtenir. | P |
| GLO-045 | Délai de départ | Durée entre un instant de référence d'alerte/engagement et le départ du moyen. | Q5 ; minutes ; origine du chronomètre à valider. | P |
| GLO-046 | Délai d'arrivée | Durée entre l'origine choisie et l'arrivée du premier moyen pertinent sur place. | Q5 ; minutes ; définition et objectif locaux à valider. | P |
| GLO-047 | Maîtrise du feu | État où la progression est contrôlée selon critères opérationnels ; distinct de l'extinction. | Q6 ; statut et heure non disponibles. | T, P |
| GLO-048 | Extinction | Fin de combustion selon constat opérationnel ; ne signifie pas automatiquement fin d'engagement. | Q6 ; horodatage et critères locaux à confirmer. | T, P |
| GLO-049 | Simultanéité | Chevauchement d'intervalles d'activité ou d'engagement explicitement définis. | Q6 ; deux alertes le même jour ne prouvent pas le chevauchement. | P |

## Moyens et arbitrages

| ID | Terme | Définition de travail | Application / mesure / limite | Réf. |
|---|---|---|---|---|
| GLO-050 | CCF | Camion-citerne feux de forêts, engin spécialisé. | Q6 ; disponibilité, capacité et qualifications à obtenir. | S |
| GLO-051 | GIFF | Groupe d'intervention feux de forêts. | Q6 ; composition locale non déduite du sigle. | S |
| GLO-052 | Renfort | Moyen supplémentaire engagé pour soutenir les ressources déjà mobilisées. | Q6 ; provenance, temps et capacité non disponibles. | P |
| GLO-053 | Disponibilité opérationnelle | Capacité réelle d'un moyen et de son équipage qualifié à être mobilisés à un instant donné. | Q5/Q6 ; ne pas confondre inventaire et disponibilité. | P |
| GLO-054 | Prépositionnement | Placement anticipé des moyens dans des secteurs choisis avant une intervention. | Q1/Q5 ; recommandation conditionnelle à la couverture et aux moyens. | P |
| GLO-055 | Dispositif renforcé | Surveillance ou moyens supplémentaires par rapport à une organisation de référence. | Q3 ; définition, durée et composition locales inconnues. | P |
| GLO-056 | Couverture opérationnelle | Capacité de réponse d'un dispositif sur un territoire et une période selon critères de service. | Q5/Q6 ; distincte de la couverture statistique Q2. | P |
| GLO-057 | Seuil d'activation | Niveau choisi dans un scénario pour déclencher une mobilisation simulée. | Q2/Q3 ; 2, 3 ou 4 ; aucun seuil réel prescrit. | P |
| GLO-058 | Journée avec feu | Département × jour civil avec au moins un événement type F recensé ; date première alerte sous convention à confirmer. | Q2 ; dédoublonner les événements ; couverture BDIFF requise. | B, P |
| GLO-059 | Jour éligible | Jour-département pour lequel les observations nécessaires au calcul sont qualifiées. | Q2/Q3 ; préciser intersection J+1/J+2 et période. | P |
| GLO-060 | Faux déclenchement opérationnel | Libellé historique à éviter : préférer journée activée sans feu recensé, si observation qualifiée. | Q3 ; ne prouve ni inutilité ni fausse alerte. | P |
| GLO-061 | Charge de mobilisation | Nombre de jours-départements activés dans nos scénarios ; proxy de charge, non effectifs/heures réels. | Q3 ; aucun montant financier déduit. | P |
| GLO-062 | Coût de mobilisation | Coût incrémental des ressources réellement engagées, selon périmètre et comptabilité. | Q3/Q6 ; euros, heures et tarifs nécessaires ; inconnu. | P |
| GLO-063 | Grain | Objet et période représentés par une ligne : événement, commune-version ou jour-département-échéance. | Q1–Q6 ; voir complément qualité ; éviter les multiplications de lignes. | P |

## Validation et maintenance

Chantal : revue des définitions et statuts ; Maeva : sources et millésimes ; Ludovic : métriques ; Stéphane : champs, granularité et limites ; Steve : arbitrages et cohérence. Ces missions de revue sont proposées dans cette PR, non attestées comme réalisées. Chaque modification substantielle renvoie au [journal](decisions/journal.md). Exemples fictifs et liens de calcul dans la [fiche métier](pedagogie/comprehension-metier-sdis.md). Les règles exactes de qualification opérationnelle, délais, seuils et composition du dispositif sont à demander à un interlocuteur SDIS ; aucune réponse n'est présumée.

## Qualification locale complémentaire — sources consultées le 8 décembre

**L** : [organisation territoriale du SDIS 31](https://www.sdis31.fr/le-sdis-31/notre-fonctionnement/lorganisation-territoriale/) (page mise à jour 17/01/2025), [SDACR](https://www.sdis31.fr/le-sdis-31/nos-documents-de-reference/le-schema-departemental-danalyse-et-de-couverture-des-risques-sdacr/) (16/12/2024), [règlement opérationnel](https://www.sdis31.fr/le-sdis-31/nos-documents-de-reference/le-reglement-operationnel-ro/) (20/01/2025). Pages institutionnelles consultées ; leurs PDF et leur validité 2027 ne sont pas certifiés.

| ID | Terme | Définition de travail | Application / mesure / limite | Réf. |
|---|---|---|---|---|
| GLO-064 | RO | Règlement opérationnel : règles d'organisation des secours et de mobilisation des moyens. | Q5/Q6 ; vérifier version applicable et règles spécialisées feux de forêt. | L |
| GLO-065 | CSP | Centre de secours principal ; catégorie de centre avec exigences de capacité simultanée. | Q5/Q6 ; catégorie ne prouve pas disponibilité instantanée. | L |
| GLO-066 | CS | Centre de secours ; catégorie définie par les capacités de départ. | Q5/Q6 ; inventaire et effectifs à distinguer. | L |
| GLO-067 | Garde | Personnel susceptible de partir immédiatement selon organisation locale. | Q5/Q6 ; horodatages et disponibilité effective nécessaires. | L |
| GLO-068 | Astreinte | Personnel mobilisable selon délai fixé par le règlement. | Q5/Q6 ; ne pas assimiler à présence au centre. | L |
| GLO-069 | Centre de premier appel | Centre désigné comme le plus prompt à intervenir pour une commune ; plusieurs centres peuvent la couvrir. | Q5 ; ne pas affecter automatiquement selon distance à vol d'oiseau. | L |
| GLO-070 | Indice de danger intégré | Indicateur professionnel élaboré par Météo-France à partir notamment de l'IFM, transmis à la Sécurité civile. | Q2 ; distinct de la MDF publique ; accès et échelle locale à confirmer. | A |

### Précisions BDIFF vérifiées

La page Définitions distingue les conventions de surfaces selon la zone et le changement de modèle en 2023 ; les départements 11, 30, 34, 48, 66 relèvent de l'aire méditerranéenne dans cette documentation, contrairement au 31. Distinguer estimation et mesure de surface. Ne pas comparer des séries antérieures à 2023 sans harmonisation, ni assimiler la surface forestière de référence IGN à la superficie forestière touchée par un incendie. La date d'alerte est une réception d'information au CODIS, non la date certaine d'éclosion. Source : [BDIFF](https://bdiff.agriculture.gouv.fr/aide/definitions), sections Évolution du modèle, Incendie de forêt, Données temporelles, Surfaces parcourues. 
