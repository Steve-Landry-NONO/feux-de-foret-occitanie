# S1 — Diagnostic et objectifs SMART (proposition du 8 décembre 2026)

Responsable de coordination : Steve Landry NONO ; rédaction assistée par ChatGPT. Cas pédagogique SDIS 31, saison 2027. À faire valider par le groupe, notamment Ludovic (KPI), Maeva (sources), Chantal (qualité) et par le décideur métier avant tout déploiement. Aucun objectif ci-dessous n'est une cible officielle du SDIS.

## A — Diagnostic

| Niveau | Formulation | Statut et fondement |
|---|---|---|
| Stratégie | Améliorer la prévention et la détection des feux de forêt en Haute-Garonne pour préparer 2027. | Établi dans la commande pédagogique et la spécification du 17 novembre. |
| Enjeu | Arbitrer des ressources humaines et financières limitées entre secteurs et niveaux de danger ; les données opérationnelles et certaines données incendie ne sont pas qualifiées. | Arbitrage établi par la commande ; niveau exact de contrainte budgétaire supposé, non mesuré. Limites constatées dans #59 et #61. |
| Objectif | Réduire les mobilisations supplémentaires évitables tout en préservant la couverture des journées avec feu ; mieux cibler les moyens. | Proposition métier, non engagement SDIS. |
| Action | Comparer les règles de déclenchement météo J+1 ≥2 et ≥3, puis envisager un pilote encadré si les garde-fous sont qualifiés. | Proposition conditionnelle, aucune mise en œuvre réelle. |

Hypothèse stratégique réfutable : relever le seuil de 2 à 3 pourrait réduire la charge supplémentaire sans dégrader la couverture des journées avec feu. Fondement : les archives météo montrent moins de déclenchements au seuil 3 sur les mêmes jours ; le gain de couverture n'est pas démontré. Confirmation : mesure prospective des heures réellement engagées et de la couverture, avec comparaison valide et marge de non-dégradation approuvée avant saison. Infirmation : absence de gain mesurable, ou détérioration de la couverture au-delà de la marge. Verdict actuel : les données ne permettent pas de trancher l'hypothèse métier ; le mécanisme de baisse des activations théoriques est vérifié sous MDF-10.

## B — Quatre objectifs candidats après fusion des doublons

### O1 — Charge de surveillance (Q3, avec garde-fou Q2)
- Action : comparer puis éventuellement expérimenter une règle J+1 ≥3 au lieu de ≥2.
- Objectif non SMART : réduire la charge de surveillance sans perdre de couverture.
- Référence météo simulée : scénario ≥2 en 2025, 51/119 = 42,86 % de jours activés ; scénario ≥3, 10/119 = 8,40 %. Il s'agit d'une référence simulée, pas de la doctrine réelle.
- Objectif SMART candidat : sur la période du 5 juin au 1er octobre 2027, réduire d'au moins 50 % le nombre de journées théoriques de surveillance J+1 par rapport au scénario ≥2 recalculé sur les mêmes dates, sous réserve d'une couverture météo complète et d'une non-dégradation de la couverture des jours avec feu par rapport à la référence (marge proposée de zéro point à faire valider). Aucun changement opérationnel tant que Q2 n'est pas qualifié.
- Justification de la cible : seuil de 50 % proposé, arrondi conservateur en dessous des réductions observées sur les deux saisons historiques indépendamment réconciliées (93,75 % en 2024, 80,39 % en 2025) et du recalcul descriptif 2026 (64,65 %, #66). Ce choix est rétrospectif, pas une cible préenregistrée sur ces années. Pour 2025, au plus 25 jours sur 119 si la référence est 51 jours (gain minimal entier 26). En 2027 la cible est relative au scénario contemporain, pas un plafond annuel fixe. Si référence nulle, réduction relative indéfinie.
- Décision : retenir ou écarter un scénario de surveillance pour un pilote, sans conclure à une économie réelle. Propriétaire métier proposé : direction SDIS 31 ; calcul Ludovic/Stéphane, revue Chantal.

### O2 — Couverture des journées avec feu (Q2)
- Action : comparer les jours avec feu captés par les deux règles.
- Objectif non SMART : préserver la couverture lors d'une modification de la règle.
- Référence : taux de couverture du scénario ≥2 non mesurable actuellement sur une cohorte BDIFF autorisée et qualifiée. Aucun zéro imputé.
- Objectif SMART conditionnel : au bilan du 1er octobre 2027 (après délai de consolidation des déclarations à convenir), maintenir au minimum le taux de couverture du scénario ≥2 sur la même cohorte département-jour, avec une marge de dégradation proposée de zéro point ; publier numérateurs, dénominateurs et incertitude. Cible relative mesurable uniquement si la référence est obtenue et le dénominateur positif. Cette formulation n'est pas encore un SMART pleinement testable.
- Décision : ne pas relever le seuil si la non-dégradation n'est pas démontrée. O2 est un garde-fou d'O1, non un bénéfice indépendant à additionner.

### O3 — Ciblage territorial (Q1 et Q4)
- Action : construire un classement des secteurs sur fréquence de départs normalisée par surface forestière.
- Objectif non SMART : mieux orienter la prévention vers les zones exposées.
- Référence : part des moyens réellement affectés aux secteurs prioritaires inconnue ; fréquence normalisée non qualifiée. Le masque IGN pilote n'est pas une mesure de risque.
- Objectif SMART conditionnel : avant la saison 2027, fixer avec le SDIS une cible chiffrée d'amélioration de la part de moyens de prévention affectée aux secteurs prioritaires, à partir de la référence mesurée de la saison précédente, puis évaluer son atteinte au bilan de saison, sous réserve d'un classement territorial qualifié et d'une capacité de couverture minimale des autres secteurs. Aucune valeur cible inventée ; objectif reporté, non SMART complet.
- Décision : réallouer les moyens seulement après validation des données et de la règle de classement.

### O4 — Capacité d'intervention (Q5 et Q6)
- Action : analyser les délais de première arrivée et les déficits de moyens simultanés.
- Objectif non SMART : améliorer la disponibilité et la rapidité de première intervention.
- Référence : médiane des délais, P90 et déficit réel inconnus (données SDIS absentes).
- Objectif SMART conditionnel : à l'issue de la saison 2027, atteindre une cible de délai et de disponibilité définie avant saison avec le SDIS à partir de la référence opérationnelle mesurée, à périmètre d'interventions constant et sans dégrader le niveau de service des autres secteurs. Aucune valeur inventée ; objectif reporté, non SMART complet.
- Décision : dimensionner et prépositionner les ressources si les données permettent de le justifier.

## Référence et limites

O1 est le seul objectif candidat dont la référence simulée et la cible sont chiffrées aujourd'hui. O2 est son garde-fou indispensable ; O3/O4 sont reportés faute de données. Le bruit interannuel n'est pas estimable de façon robuste sur deux saisons réconciliées et une troisième descriptive. La cible de réduction de 50 % n'est pas un seuil d'alerte statistique. La comparaison de deux règles sur une météo identique ne démontre ni causalité sur les incendies ni économies budgétaires. MDF-10 reste ouvert. Le plan d'attribution #66 et les fiches #67 sont intégrés dans main ; les précisions ci-dessous restent à revoir par leurs responsables ; la mesure opérationnelle des heures réellement engagées reste une condition de validation. Les coûts et bénéfices seront traités dans le dossier ROI distinct.

Sources : Météo-France, Archives de la Météo des forêts, Licence Ouverte 2.0, [oracle et manifeste #59](../docs/sources/preuves/manifest-q3-meteo-2024-2025.json), [CSV](../docs/sources/preuves/oracle-q3-meteo-2024-2025.csv) ; [recalcul 2026 #66](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/66) (preuve descriptive intégrée dans main, sans oracle indépendant) ; [arbitrage #59](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/59) ; [recette #61](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/61). Les références de départ sont reproduites par le script de calcul associé. Consignes Marine Prost, dossier KPI, section B, et séance 3 du 7 décembre 2026. La cible de 50 % est un arbitrage proposé par la coordination, non approuvé. 

## Approfondissement du 9 décembre — objectifs et critères de décision

La consigne B de Marine Prost demande 3 à 5 objectifs après fusion des doublons, chacun avec action, objectif non SMART, formulation SMART, référence mesurée et décision. Les quatre objectifs O1–O4 restent les objectifs métier candidats. Seul O1 possède une cible quantitative appuyée sur un calcul historique de scénario ; même O1 ne constitue pas un objectif opérationnel testable tant que Q2 n'est pas qualifié. Ne pas remplacer un résultat métier absent par un nombre de documents ou de tickets livrés.

### Deux critères analytiques complémentaires, rattachés à O1 et Q4

Ces critères sont des propositions de robustesse et non deux nouveaux objectifs métier indépendants. Ils complètent le choix de scénario et de calendrier. Les seuils de décision sont proposés par la coordination après observation historique, à geler avant 2027, sans prétendre mesurer un bruit statistique.

| Critère | Action → objectif non SMART → formulation mesurable | Référence calculée sur oracle #59 | Décision et limite |
|---|---|---|---|
| R1 — Q3/Q4, robustesse à l'horizon | Rejouer J+2 → conserver une réduction de charge calendaire utile même avec anticipation supplémentaire → sur les 119 dates communes du 5 juin au 1er octobre 2027, vérifier une réduction relative d'au moins 50 % à J+2 entre ≥2 et ≥3, si N=119 et S2>0. Même cible proposée qu'O1 pour éviter un seuil opportuniste différent par horizon. | 2024 : 12→1, 91,67 % ; 2025 : 47→10, 78,72 %. | Si R1 échoue, revoir le choix d'horizon et la planification, sans modifier la règle de secours. Q2 reste obligatoire. |
| R2 — Q4, stabilité du gain par comparaison territoriale | Comparer le 31 et les 13 départements occitans → vérifier si le gain local se maintient dans le contexte régional → sur la même fenêtre 2027 et J+1, vérifier que la réduction relative simulée de la région atteint également 50 %, avec 1547 jours-département éligibles et S2>0 ; calculer séparément l'écart de gain 31–région en points. | 2024 : 403→77/1547, réduction 80,89 % ; 2025 : 651→177/1547, réduction 72,81 %. | Si le test régional échoue, ne pas généraliser le résultat local ; analyser les 13 départements, dont le 31, et ne pas traiter la région comme contrôle causal indépendant. Pas de résultat national démontré. |

Le calcul est reproductible par `python kpi/calculs/reference_q3.py` après le complément associé. R1/R2 réutilisent une cible de gain proposée et ne prouvent ni sécurité, ni causalité, ni robustesse statistique. Ils ne sont pas comptés artificiellement comme des SMART métier supplémentaires. Les références opérationnelles d'O2/O3/O4 restent manquantes : obtenir les séries autorisées, les plannings et les horodatages avant de fixer un seuil local. Pour O3, Q1 renseigne un classement potentiel, pas la part de moyens affectés ; une mesure d'allocation distincte est nécessaire. Pour O4, suivre séparément délai Q5 et déficit par catégorie Q6 ; ne pas agréger les deux en un chiffre unique. Voir [questions analytiques](questions_analytiques_racer.md) après intégration du dossier, et [attribution](03_attribution.md).
