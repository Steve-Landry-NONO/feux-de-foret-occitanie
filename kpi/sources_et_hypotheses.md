# Sources et hypothèses économiques des KPI

HETIC MD5 · SDIS 31 · saison 2027 · Maeva QUENUM, référente Sources, avec assistance Codex · 8 décembre 2026.

**État pédagogique.** La consigne du dossier KPI, « Séance 3 — Mesurer un indicateur » et « Séance 4 — Chiffrer une recommandation » restent à lire. Les trois titres n’ont pas été retrouvés dans le dépôt, les copies locales ou le dossier Drive partagé « 01 — Cours et consignes ». Le document applique les exigences relayées dans #9, #69 et #70. La conformité aux supports originaux reste à valider. Échéance communiquée pour le dossier du groupe : 11 décembre 2026, 23 h 59, heure de Paris.

## Sources et usages par indicateur

Disponible signifie qu’une ressource précise a été contrôlée pour l’usage indiqué. Candidate signifie que la ressource ou la méthode reste à qualifier. Réservée signifie que la diffusion ou l’usage analytique final attend une preuve. Absente signifie qu’aucune donnée exploitable pour cet usage n’a été obtenue.

| KPI | Ressource, grain et champs | Période, couverture, statut et conditions |
|---|---|---|
| Q1 · départs par 1 000 ha forestiers et par an | IGN Masque Forêt V1, couche WFS `IGNF_MASQUE-FORET.2021-2023:masque_foret`, champs `id, code_dpt, millesime, nature, usage, geometry`. ADMIN EXPRESS COG `ADMINEXPRESS-COG.2025:commune`, code INSEE et géométrie. Sortie à une ligne par commune COG 2025 et masque 2022, surfaces en m² à convertir en hectares (division par 10 000). Numérateur BDIFF distinct. | **Disponible sous conditions**, dénominateur pilote Haute-Garonne, 586 communes et 18 310 entités forestières source. Intersection puis union par commune en Lambert-93. Toutes catégories de nature Forêt incluses. Attribution IGN et Licence Ouverte 2.0. **Réservé**, numérateur BDIFF. Le couvert forestier seul mesure une surface. Pilote statique, sans extension nationale ni reconstitution annuelle. [Catalogue Masque Forêt](https://www.data.gouv.fr/datasets/masque-foret) · [ADMIN EXPRESS](https://geoservices.ign.fr/adminexpress) · [CSV et manifeste #56](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/tree/6442c4376f5d7d6de84a8ec40d321e5aac137b00/datasets/public/exposition_forestiere_31) |
| Q2 · jours feu couverts et manqués | Archives MDF + exports portail BDIFF Occitanie type F, `Incendies.csv`, champs Année, Numéro, Département, Code INSEE, Date de première alerte. Dédupliquer les événements sur l’identifiant source dans son périmètre, agréger au département × jour civil avant jointure à l’horizon MDF sélectionné. | **Réservé** pour les feux 2024–2025. Catalogue Licence Ouverte 2.0, clauses du portail et annexes à clarifier pour les CSV exacts et leurs dérivés. Premier transfert sans vérification TLS. Droits de redistribution des ZIP, CSV, PDF et résultats dérivés non établis. Garder NULL hors couverture BDIFF démontrée. Réserve MDF-10 et fuseau de la première alerte à lever avant validation du raccord. [Catalogue BDIFF](https://www.data.gouv.fr/datasets/base-de-donnees-sur-les-incendies-de-forets-en-france-bdiff) · [Conditions du portail](https://bdiff.agriculture.gouv.fr/mentions-legales) · [Revue #27](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/27) |
| Q3 · jours activés par seuil | MDF, une ligne brute par département × horodatage, `date,num_dep,niveau_j1,niveau_j2` et libellé `nom_dep` / `dep_nom`. Après transformation, département × jour valide supposé × horizon. Compter niveau ≥ seuil et donner le nombre de jours éligibles. | **Disponible sous conditions** pour Q3 météo. La Météo des forêts publique informe et sensibilise le public à la prévention. Elle ne constitue pas à elle seule un outil opérationnel ou une doctrine de mobilisation des services de secours. Référence historique 2024–2025 sur intersection des horizons. 2026 disponible pour contrôle de présence et cohérence, hors oracle historique. **Réservée** pour la ventilation avec ou sans feu. Archives et agrégations météo sous Licence Ouverte 2.0 avec attribution. |
| Q4 · stabilité et comparaisons | Même MDF et même oracle que Q3, mêmes dates et horizons par département. COG pour les codes. Même produit IGN à extraire pour les autres départements et historique incendie harmonisé à qualifier. | **Disponible** pour comparaison descriptive des compteurs météo sur les deux saisons historiques, sous MDF-10. **Candidats** pour le couvert forestier hors 31 et les tendances longues. **Réservé** pour le rapprochement avec les feux BDIFF. |
| Q5 · première arrivée | Données SDIS à obtenir. Grain intervention et première arrivée validée. Champs identifiant, alerte, arrivée, centre, commune et type d’intervention. | **Absente** pour l’analyse de délais. Le rapport annuel public est agrégé. Les alertes BDIFF ne donnent pas la première arrivée. Médiane et percentile 90 après validation des horodatages et du périmètre. [Publications SDIS 31](https://www.sdis31.fr/publications/) |
| Q6 · manque de moyens sur départs simultanés | Données SDIS à obtenir. Grain engagement par agent/équipe/engin et plage de disponibilité. Champs identifiant intervention, début/fin d’engagement, compétences, catégorie d’engin et capacité disponible. | **Absente** pour la mesure réelle. Scénarios paramétrés possibles avec hypothèses déclarées. Deux alertes le même jour ne prouvent pas le chevauchement des interventions. |

**Référentiel commun.** COG INSEE sous Licence Ouverte. Millésimes 2024 et 2025 au 1er janvier, `COM, DEP, REG, TYPECOM, LIBELLE`, avec mouvements datés `DATE_EFF, MOD, COM_AV, COM_AP` et types avant/après. Codes texte et clé commune (millésime, code). Le rattachement communal à la date exacte d’un feu requiert une preuve de validité propre. La preuve départementale #52 borne les 13 départements d’Occitanie pour MDF sur [2024-01-01, 2026-10-08[. [Lot COG #30](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/30) · [Décret et CSV INSEE #52](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/52)

### Archives MDF et réutilisation de l’oracle

| Ressource exacte | Mise à jour catalogue | Horodatages bruts observés | Périmètre observé |
|---|---|---|---|
| [MDF 2024](https://www.data.gouv.fr/api/1/datasets/r/59f2c103-f8d5-4216-9e46-de2327f4dc5a) | 24/06/2026 | 03/06–30/09/2024 | 96 codes, 120 lignes par département occitan |
| [MDF 2025](https://www.data.gouv.fr/api/1/datasets/r/c1f8f7c8-e8cc-4d70-9372-43da3c878c81) | 25/06/2026 | 03/06–30/09/2025 | 96 codes, 120 lignes par département occitan |
| [MDF 2026](https://www.data.gouv.fr/api/1/datasets/r/14f5607c-68b1-4b91-be36-b1265f309c51) | 05/10/2026 | 28/05–05/10/2026 | 96 codes, 131 lignes par département occitan |

Collecte du projet le 19/11/2026. SHA et tailles contrôlés dans #46. L’oracle #59 a six champs `annee, territoire, horizon, seuil, jours_eligibles, jours_surveillance`, avec 168 clés et 3 094 jours-départements communs. SHA-256 du CSV revérifié pour ce dossier `a25727228b12532c2dbcf7b76b57ebbd8a148b6e94e205a477e2ecb2dfd2eed7`. Réutilisation sous conditions : citer Météo-France, le jeu, les URLs, les mises à jour 2024 et 2025, la Licence Ouverte 2.0 et le calcul du groupe. Conserver le manifeste et limiter la reprise à ce couple météo. [Archives #46](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/46) · [CSV et manifeste #59](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/tree/a384f678f38d1487f19fa9b10ce5e8ceca82865b/docs/sources/preuves) · [Licence](https://www.etalab.gouv.fr/wp-content/uploads/2017/04/ETALAB-Licence-Ouverte-v2.0.pdf)

**MDF-10.** Les horodatages bruts portent Z. La documentation définit Reference_time comme instant de production et J+1/J+2 comme lendemain/surlendemain. Le lien avec la colonne CSV date reste une hypothèse. Pour la simulation, convertir l’instant UTC en Europe/Paris, prendre le jour civil supposé d’émission et ajouter l’horizon calendaire. L’oracle historique a utilisé le jour UTC des lignes observées, identique au jour local pour les heures constatées. Le fuseau BDIFF reste à confirmer. [Documentation Météo-France](https://confluence-meteofrance.atlassian.net/wiki/spaces/OpenDataMeteoFrance/pages/1492025345/)

## Comparabilité avec le 31

Test descriptif effectué le 08/12 sur les 12 autres départements occitans. Pour chaque saison 2024 et 2025, chaque horizon et chaque seuil 2, 3 et 4, diviser les jours activés par les jours éligibles. Pour chaque département, prendre la moyenne des 12 écarts absolus avec le 31, en points de pourcentage. Les seuils imbriqués résument le profil météo et ne constituent pas des observations indépendantes. Les deux saisons ont la même fenêtre commune, 119 jours par département. La saisonnalité intra-saison n’est pas évaluée par ces totaux.

| Département | Écart moyen en points | Interprétation |
|---|---:|---|
| Aveyron 12 | 2,52 | Premier candidat météo |
| Tarn-et-Garonne 82 | 3,01 | Deuxième candidat météo |
| Gers 32 | 4,06 | Candidat de sensibilité |
| Lot 46 | 4,20 | Candidat de sensibilité |
| Tarn 81 | 5,18 | Candidat secondaire |
| Lozère 48 | 6,51 | Écart supérieur |
| Ariège 09 | 7,35 | Écart supérieur |
| Hautes-Pyrénées 65 | 9,31 | Écart supérieur |
| Gard 30 | 17,02 | Écart élevé |
| Hérault 34 | 18,63 | Écart élevé |
| Pyrénées-Orientales 66 | 18,63 | Écart élevé |
| Aude 11 | 26,82 | Écart élevé |

Source et preuve de calcul : oracle #59 ci-dessus, uniquement les lignes départementales. Méthode reproductible : indexer les rapports par (territoire, année, horizon, seuil), exclure l’agrégat Occitanie, calculer `100 × moyenne(abs(taux_dep − taux_31))`. Ces chiffres attestent une proximité sur Q3 historique. Avant de retenir un groupe, comparer les profils de danger par mois et les dates manquantes, extraire le couvert forestier avec le même produit et le même millésime pour chaque candidat, puis vérifier les séries d’incendie sous mêmes critères et droits, et la disponibilité des KPI SDIS. Aucun groupe toutes dimensions n’est validé.

## Hypothèses économiques

Un coût **moyen** rapporte une dépense agrégée à un volume. Le coût **complet** impute coûts directs et quote-part des charges fixes. Le coût **marginal évitable** est la dépense supplémentaire effectivement supprimée si l’on annule une activation, à organisation et période données. Un agent déjà en service peut être réaffecté. Son temps libéré a une valeur opérationnelle, avec économie de trésorerie seulement si une dépense est réellement évitée.

| Chiffre ou poste | Statut, date, unité et périmètre | Source et usage |
|---|---|---|
| 8,77 / 9,42 / 10,63 / 13,21 | **Sourcé**, euros par heure d’indemnité de base nationale SPV, respectivement sapeur, caporal, sous-officier et officier. Arrêté du 29/09/2026, en vigueur le 01/11/2026. | [Légifrance, art. 1](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000054940356). Qualifier la nature exacte de la garde, astreinte ou mission et la délibération applicable avant emploi. [Décret SPV, régime d’indemnisation](https://www.legifrance.gouv.fr/loda/id/LEGIARTI000047777251) |
| 1,25 puis 1,27 | **Sourcé**, coefficients du régime IHTS sur les 14 premières heures puis les suivantes, pour les agents éligibles. Décret du 14/01/2002, article consulté le 08/12/2026. Base horaire : traitement brut annuel et éventuelle indemnité de résidence divisés par 1 820. | [Légifrance, art. 7](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000018196586). Applicabilité aux agents concernés, récupération, régime local, majorations et charges employeur à vérifier. Aucun coût SPP local déduit. |
| 111 409 122,40 | **Sourcé**, euros de dépenses réelles agrégées du SDIS 31 en 2025, rapport publié en 2026. | [Rapport d’activité 2025, p. 2, données budgétaires](https://www.sdis31.fr/wp-content/uploads/2026/03/Rapport-dactivite-2025.pdf#page=2). Contexte budgétaire. Une division par les interventions donnerait un ratio global, impropre au calcul marginal. |
| 0,00898 €/h ou environ 6,55 €/mois HT | **Sourcé**, tarif public indicatif DEV1-S PAR-1, calcul d’un pilote léger, consulté le 08/12/2026. | [Scaleway, Instances de développement](https://www.scaleway.com/en/pricing/virtual-instances/). Hébergement de calcul uniquement. Revalider pour 2027, ajouter stockage, sauvegardes, réseau et support selon devis. |
| Indemnité locale de garde/patrouille, heures supplémentaires payées, renfort et poste SI | **Absent** au 08/12/2026 pour le SDIS 31. Unités attendues : €/agent-heure, €/engin-heure ou €/km, €/jour activé, €/mois et heures d’administration/mesure. | Publications SDIS ci-dessus. Demander délibération, règles RH, journaux de mobilisation, coût variable véhicule et devis SI. Aucun tarif réel SDIS 31 ni chiffrage complet déduit. |

**Scénario à renseigner.** Coût variable d’une activation = somme des heures supplémentaires effectivement payées × coût employeur marginal, plus indemnités SPV additionnelles, carburant, péages et consommables évitables. La référence est le planning normal pour la même date. Pour le dispositif décisionnel, distinguer mise en place, hébergement, heures de maintenance et heures de mesure (revue des données, contrôle du KPI et enquête d’évaluation). Conserver le temps agent et la trésorerie sur deux lignes. Sans coûts validés, livrer les jours et heures de charge, puis un seuil de rentabilité symbolique : jours évités nécessaires = coût incrémental du dispositif / coût évitable par jour, si ce dernier est strictement positif. Les jours activés en moins sont une différence de scénarios. Des bénéfices incendie ou un ROI causal exigent une évaluation contre un scénario de référence avec données de feux qualifiées.

### Hypothèses communes au ROI 2027–2029

Les seuils testés simulent une décision pédagogique à partir d’un produit public d’information et de prévention. Toute règle opérationnelle de mobilisation relève des services de secours et de leurs dispositifs spécialisés. [Précisions de Météo-France](https://meteofrance.com/actualites/la-meteo-des-forets-sinformer-sur-le-danger-de-feux)

**Référence sourcée sous MDF-10.** Le script #69 a été exécuté le 08/12/2026 sur l’oracle #59 pour le 31, horizon J+1, 119 dates communes par saison. Les seuils ≥2 puis ≥3 activent 16 puis 1 jour en 2024 (écart 15, baisse 93,75 %) et 51 puis 10 en 2025 (écart 41, baisse 80,39 %). Le recalcul descriptif #66 fournit un écart de 64 jours pour 2026. La transposition de ces écarts en 2027–2029 est une hypothèse. La cible de réduction de 50 % est une proposition #69 et le garde-fou Q2 reste conditionnel. [Calcul #69](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/8af21e0cc5352e8a946c70ae9c180946023e5b41/kpi/calculs/reference_q3.py) · [Plan #66](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/66)

| Poste | Valeur, statut et périmètre |
|---|---|
| Garde SPV en centre | **Sourcé**, régime national de garde en centre de 35 à 75 % de l’indemnité horaire, art. 6 du décret du 16/04/2012 dans sa version consolidée consultée le 08/12/2026. **Estimé**, enveloppe arithmétique 3,07–9,91 €/agent-heure avec les extrêmes du barème de novembre 2026. Applicabilité à une patrouille et coefficient local inconnus. [Décret SPV, art. 6](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000047777272/2024-01-21) · [Barème national, art. 1](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000054940356) |
| Agent-heure évitable | **Hypothèse** prudent/central/optimiste de #70 au 08/12, 9 / 10 / 13 €/agent-heure effectivement évitable. Aucun tarif de patrouille, mix de grades, coût employeur ou taux d’heures payées SDIS 31 établi. |
| Mobilisation | **Hypothèse** #70, 4 / 4 / 6 agents, 8 heures par activation et 25 / 60 / 85 % du potentiel qui donne lieu à une dépense effectivement évitée. La cohorte Q3 mesure des jours-département. La conversion en agent-heures suppose un effectif et une durée. |
| Dispositif décisionnel | **Hypothèse** #70, 9 000 / 7 000 / 5 500 € de mise en place et 4 000 / 3 000 / 2 500 €/an de coûts supplémentaires. Enveloppes sans devis incluant maintenance, mesure et coordination. Aligner HT/TTC et vérifier notamment sauvegardes, sécurité et temps de mesure. |

[Source des hypothèses et des montants simulés, #70, section ROI](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/9bb6974162a09cdef372affe9eb6b3d434fe0677/kpi/05_roi.md)

Agent-heures théoriques = écart de jours × agents × heures. Économie budgétaire simulée = agent-heures théoriques × fraction effectivement évitable × coût marginal de cette fraction × montée en charge. Mesurer séparément le temps réaffectable avec les heures enregistrées. Une heure déplacée vers une autre tâche peut laisser le budget inchangé. Les tarifs SPV nationaux et l’hébergement public sont des repères partiels. Il manque plannings, paies et règles RH locales, frais véhicules évitables et devis SI pour valoriser le dispositif réel. Le budget annuel agrégé sert de contexte.

**Sensibilité simulée, scénario central #70.** En Haute-Garonne, 41 × 4 × 8 = 1 312 agent-heures théoriques par saison à maturité. Sur 2027–2029, la montée cumulée de 2,3 et le coût incrémental de 16 000 € donnent un seuil de 5,3022 € par agent-heure théorique pour le produit coût horaire × fraction évitable. À 10 € par heure évitable, le seuil est 53,0223 %. Ces repères restent pédagogiques tant que l’évitabilité, la sécurité et le garde-fou Q2 ne sont pas validés. [Modèle #70](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/70)

## Diffusion

La preuve #61 porte sur les SHA documentés. Au SHA b50c941 de #68, le nouveau SQL requiert une référence privée et les deux fichiers de l’oracle sont météo seul. L’arbre complet hérite de documents contenant des agrégats BDIFF réservés, ce qui bloque sa diffusion intégrale. Conserver les sorties de la recette privée dans le périmètre habilité. [Revue #68](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/68#pullrequestreview-6244677700)
