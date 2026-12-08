# Compréhension métier — préparer la décision du SDIS 31

Version de travail 08/12/2026, coordination assistée par ChatGPT ; à relire collectivement. Cas pédagogique, aucune validation SDIS ni recommandation d'intervention réelle. Voir [glossaire](../glossaire.md), [journal](../decisions/journal.md), [faisabilité](faisabilite-q1-q6-occitanie.md), [arbitrage Sources actualisé](../sources/arbitrage-2026-12-08.md).

## Le métier avant la donnée

Avant la saison : la direction prépare la couverture, les capacités et les ressources. À l'approche d'une journée à risque : les responsables opérationnels évaluent les informations professionnelles et adaptent le dispositif. Lors d'une alerte : le CTA reçoit les demandes, le CODIS coordonne, les moyens sont engagés et le COS conduit les secours sur le terrain. Après l'événement : le retour d'expérience décrit l'activité et les conséquences. Cette chaîne est une vue simplifiée, non une procédure locale validée. Le projet se limite à l'aide à la planification, pas au commandement en temps réel.

## Questions, indicateurs, décisions et garde-fous

| Q | Besoin et acteur envisagé | Indicateur / unité / grain | Exemple fictif et interprétation | Limite et état au 08/12 |
|---|---|---|---|---|
| Q1 | Direction / prévention : où surveiller en priorité ? | Événements F recensés / ha forestiers × 1 000 ; territoire × période | 4 événements / 2 000 ha = 2 pour 1 000 ha ; comparer à 4 / 8 000 = 0,5. Pas un classement de dangerosité. | IGN pilote 31 sous conditions ; BDIFF provenance/droits et couverture non qualifiés ; aucun classement définitif. |
| Q2 | Planification : quel compromis de couverture des journées feu ? | 100 × jours feu activés / jours feu éligibles ; département × jour × horizon ; seuil 2/3/4 | 6 sur 8 jours feu = 75 %, 2 non couverts. Zéro au dénominateur = taux indéfini. | MDF publique non opérationnelle ; BDIFF et date de référence non qualifiées ; résultat conditionnel, pas seuil préconisé. |
| Q3 | Direction / planification : quelle charge de surveillance ? | Jours-départements MDF activés ; part des jours éligibles ; horizon fixé | 30 jours activés sur 100 = 30 %, pas 30 interventions ou 30 jours de personnels. | Repli météo seul conditionnel ; coût réel et ventilation sans feu inconnus ; pas d'activation prescrite. |
| Q4 | Direction : stratégie stable ou à adapter ? | Comparaison des mêmes métriques sur cohortes, géographies et millésimes compatibles | 20 % puis 30 % n'est pas une tendance robuste si couverture ou périmètre diffèrent. | Pas de série nationale ou cinq années qualifiées ; comparaison descriptive conditionnelle. |
| Q5 | Couverture / opérations : où renforcer la première réponse ? | Distribution alerte–arrivée en minutes, médiane/P90, part sous objectif local ; intervention | Si alerte à 10 h et arrivée à 10 h 18, délai 18 min sous cette convention ; sans objectif local on ne conclut pas insuffisance. | Aucune donnée SDIS qualifiée d'arrivée, d'objectif, de capacité ou d'accessibilité. Non calculable. |
| Q6 | Opérations / ressources : répondre à plusieurs feux en cours ? | Pic d'engagements simultanés et moyens qualifiés disponibles ; intervalle horodaté × secteur | Deux alertes le même jour peuvent se succéder sans chevauchement ; deux engagements simultanés exigent des ressources distinctes. | Intervalles, inventaire et disponibilités absents ; besoins et coûts non calculables. |

## Trois scénarios météo à expliquer à l'oral

Comparer >=2, >=3 et >=4 à cohorte et horizon identiques. Un seuil plus bas active au moins autant de jours qu'un seuil plus haut ; à population fixe il ne couvre pas moins de jours feu. Cela ne démontre ni causalité, ni efficacité de la prévention, ni coût réel. La MDF publique n'est pas l'outil opérationnel utilisé par les secours ; consulter [Météo-France](https://meteofrance.com/actualites/la-meteo-des-forets-sinformer-sur-le-danger-de-feux) et [son appui professionnel](https://meteofrance.com/actualites/meteo-france-en-appui-a-la-lutte-contre-les-feux-de-forets). Pas de recommandation de seuil tant que la cohorte incendie et le contexte SDIS ne sont pas validés.

## Questions de validation métier (non posées à ce stade)

1. Quels critères distinguent un feu préoccupant d'un feu maîtrisable et à quel moment sont-ils évalués ?
2. Quelles informations météo professionnelles, échelles et règles d'activation utilisez-vous ?
3. Quel délai de première réponse mesurez-vous, entre quels instants et pour quel objectif ?
4. Quels moyens, qualifications, contraintes géographiques et disponibilités déterminent la couverture ?
5. Comment identifiez-vous les feux distincts, reprises et interventions simultanées ?
6. Comment mesurez-vous le coût marginal et l'efficacité de la surveillance ?

## Contrôle de soutenance

Chaque membre doit expliquer un cas métier, sa mesure et une limite sans réciter le code. Montrer d'abord la commande, les concepts, les arbitrages, puis les données et le modèle comme moyens de preuve. Chantal (glossaire), Maeva (sources), Ludovic (KPI), Stéphane (traçabilité des traitements), Steve (journal et récit) : revue proposée, aucun accord individuel présumé. Les exemples ci-dessus sont inventés uniquement pour expliquer les calculs, ne constituent pas des résultats du projet. Les notions et conventions sont qualifiées individuellement dans le [glossaire](../glossaire.md) ; les arbitrages clés sont indexés en tête du [journal](../decisions/journal.md).

## Ancrage local et alignement KPI

Le SDIS 31 publie un [SDACR](https://www.sdis31.fr/le-sdis-31/nos-documents-de-reference/le-schema-departemental-danalyse-et-de-couverture-des-risques-sdacr/), un [règlement opérationnel](https://www.sdis31.fr/le-sdis-31/nos-documents-de-reference/le-reglement-operationnel-ro/) et une [organisation territoriale](https://www.sdis31.fr/le-sdis-31/notre-fonctionnement/lorganisation-territoriale/) : ces pages permettent de comprendre les objectifs et le maillage, pas de déduire une disponibilité instantanée. La version applicable à 2027 reste à confirmer. Q4 : écart interannuel des taux météo à conditions constantes ; Q5 : médiane alerte–première arrivée, P90 secondaire ; Q6 : déficit maximal de ressources requises simultanément par compétence/engin, pic d'engagement comme information intermédiaire. Alignement proposé avec [#67](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/67). [#69](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/69) propose O1/O2 (charge et garde-fou couverture), O3/O4 reportés. Aucun objectif officiel ni économie réelle. Voir [trame orale](soutenance-argumentaire-metier.md).
