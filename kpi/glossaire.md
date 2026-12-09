# Glossaire KPI — définitions de calcul et de décision
Édition candidate du 9 décembre 2026, coordination Steve Landry NONO, assistance ChatGPT. Sources de convention : consigne KPI de Marine Prost, séances S3/S4, fiches et sources du groupe. Les règles de calcul sont des conventions pédagogiques, non des définitions opérationnelles validées localement. Les liens renvoient à la pièce qui porte le calcul. 

| Terme | Définition et convention retenue | Application / limite |
|---|---|---|
| Stratégie | Orientation générale de l'organisation | Prévention et détection des feux |
| Enjeu | Contrainte ou intérêt qui motive l'arbitrage | Ressources et sécurité |
| Objectif | Résultat recherché, distinct de l'action | O1–O4 |
| Action | Intervention ou décision susceptible de modifier un résultat | Comparer des règles de surveillance |
| SMART | Spécifique, mesurable, atteignable, réaliste/pertinent, temporel | Référence, cible, échéance, condition ; pas de cible fictive |
| Hypothèse réfutable | Proposition dont une observation définie pourrait contredire le résultat attendu | Gain de charge sans perte de couverture |
| Indicateur | Mesure définie par formule, unité, grain et périmètre | [Fiches](02_fiches_indicateurs.md) |
| KPI principal | Mesure prioritaire répondant à une question de décision | Un par Q |
| KPI secondaire | Mesure complémentaire explicative | Volume manqué, P90 |
| Contexte | Mesure explicative sans action de pilotage propre | Pas un KPI de performance |
| RACER | Relevant, Accepted, Credible, Easy, Robust | Pertinence, acceptation, crédibilité, facilité, robustesse ; un critère non satisfait empêche la finalisation |
| Détournement | Modification de mesure, de périmètre ou de comportement qui améliore artificiellement le KPI | Exclusion sélective de jours |
| Garde-fou | Contrôle distinct empêchant une interprétation ou décision dangereuse | Q2 pour O1 ; couverture et volume |
| Risque résiduel | Risque non détecté ou non couvert par le garde-fou | Sous-déclaration, dérogations |
| Pré-mortem | Examen anticipé de raisons d'échec, gravité et vraisemblance | [Fiches](02_fiches_indicateurs.md) |
| Situation de référence | Valeur comparée à une situation définie à période et périmètre comparables | O1 historique simulé, pas doctrine SDIS |
| Baseline | Situation sans nouvelle intervention, coûts et comportements qui auraient existé | Règle ≥2 simulée ; baseline opérationnelle à établir |
| Cohorte | Population de lignes ou dates admissibles à une comparaison | Intersection J+1/J+2, fenêtre commune |
| Grain | Une unité élémentaire représentée par une ligne | Département × jour × horizon ; événement ou intervention selon Q |
| Numérateur / dénominateur | Quantité comptée / population de référence | Publier ensemble ; dénominateur nul = non défini |
| Complétude | Part des champs/lignes requis renseignés et valides ; distincte de couverture attendue | Ne pas confondre reçu et attendu |
| Couverture | Part du périmètre attendu dont l'observation est démontrée | Absence de ligne BDIFF ≠ absence de feu |
| NULL | Valeur non calculable, manquante ou non définie selon motif | Jamais remplacée automatiquement par zéro |
| Proxy | Mesure de substitution explicitement imparfaite | Première alerte n'est pas heure réelle d'éclosion |
| Biais | Écart systématique lié à mesure/sélection ; sens à préciser ou indéterminé | Sous-déclaration, masque ancien |
| Saisonnalité | Variation régulière selon calendrier | Comparer mêmes dates |
| Tendance | Évolution de fond distincte des fluctuations | Trois saisons insuffisantes pour une tendance robuste |
| Bruit | Variabilité habituelle après prise en compte de tendance et saisonnalité | Non estimable actuellement |
| Seuil d'alerte | Borne au-delà de la variation habituelle, associée à une décision | Non estimable faute d'historique suffisant |
| Seuil d'action | Condition métier déclenchant revue ou décision | Capacité de surveillance approuvée ; distinct de seuil statistique |
| Cible SMART | Valeur de résultat visée à échéance | 50 % proposé, non seuil statistique |
| Seuil météo | Niveau de danger retenu pour un scénario ≥2/≥3/≥4 | Pas doctrine opérationnelle |
| Attribution | Évaluation de la part de variation imputable à une action | [Protocole](03_attribution.md) |
| Contrefactuel | Situation qui aurait existé sans action | Rejeu météo ne démontre pas l'effet terrain |
| Groupe de comparaison | Territoires non traités et comparables sur facteurs pertinents | Aveyron/Tarn-et-Garonne présélectionnés, non validés |
| Différence de différences | Écart avant/après traité moins écart avant/après comparateur | Hypothèses de tendances comparables à vérifier |
| Corrélation / causalité | Association observée / effet imputable à une cause | Ne pas assimiler |
| Marge de non-dégradation | Dégradation maximale admissible, à fixer avant observation | Zéro point proposé pour Q2, non approuvé |
| Point de pourcentage | Différence arithmétique entre deux taux exprimés en % | 8 % à 10 % = +2 points, pas +2 % relatif |
| Départ de feu | Éclosion d'un feu ; événement distinct selon identifiant de source | Première alerte proxy de date ; filtre BDIFF type F à qualifier |
| Feu de forêt / végétation | Catégories source distinctes ; ne pas assimiler tous feux végétaux au filtre F | BDIFF, voir [sources](sources_et_hypotheses.md) |
| Danger météo / risque | Conditions propices au feu / combinaison du phénomène et des enjeux vulnérables | MDF n'est ni probabilité calibrée ni risque territorial complet |
| MDF | Météo des forêts, prévisions publiques départementales de danger | Information préventive, pas outil de commandement SDIS |
| Date d'observation / validité / extraction | Moment enregistré / période à laquelle la mesure se rapporte / collecte du lot | Distinguer les trois ; MDF-10 non levé |
| MDF-10 | Hypothèse d'équivalence du champ date CSV et Reference_time et convention de validité | UTC vers Europe/Paris puis horizon calendaire ; non confirmé producteur |
| J+1/J+2 | Lendemain/surlendemain de la date supposée d'émission | Ne pas mélanger horizons |
| Jour-département | Une date d'un département pour un horizon donné | Ni jour d'équipe ni agent-heure |
| S, N | Jours activés, jours éligibles de la cohorte | Q3 = S ; taux S/N ×100 |
| C, F | Jours avec feu couverts, jours avec feu éligibles | Q2 = C/F ×100 ; F−C jours manqués |
| Exposition forestière | Surface du masque forestier dans une géographie donnée | IGN 2022/COG 2025, pas superficie administrative ni risque |
| Hectare / km² | 1 ha = 10 000 m² ; 1 000 ha = 10 km² | Q1 départs/1 000 ha/an |
| COG / SCD2 | Code officiel géographique / historisation des versions de dimension | Codes et validité temporelle ; pas de rétroprojection aveugle |
| Délai de première arrivée | Minutes entre alerte et première arrivée validées | Q5 ; pas délai de départ |
| Médiane / P90 | Quantile 50 % / quantile 90 % | Publier effectifs, exclusions, catégories |
| Simultanéité | Recouvrement temporel des intervalles d'engagement | Même jour ne suffit pas |
| Déficit de ressources | max(0, besoin simultané − disponibilité simultanée) par catégorie | Q6 ; pas somme d'unités incompatibles |
| Agent-heure | Une heure d'activité d'un agent | Conversion de Q3 par effectif/durée hypothétiques |
| SPP / SPV | Sapeur-pompier professionnel / volontaire | Régimes RH distincts ; tarifs locaux inconnus |
| Coût initial | Dépense incrémentale unique | Adaptation, formation |
| Coût récurrent / caché | Dépense incrémentale répétée / dépense indirecte à identifier | Maintenance, mesure, lecture ; pas double compte |
| Coût moyen / complet / marginal évitable | Dépense par volume / avec imputation de charges / dépense réellement supprimable | Seul marginal évitable valorisé comme économie |
| Bénéfice direct / évité / non monétaire | Gain immédiat / coût qui ne se produit pas / effet non converti en euros | Ne pas monétiser des feux évités non attribués |
| Temps réaffectable | Temps libéré pour autre activité | Pas automatiquement économie budgétaire |
| ROI | (Bénéfices − coûts)/coûts sur horizon défini | Simulation 2027–2029, coût positif |
| Horizon | Durée du calcul financier | Trois saisons, distinct de J+1/J+2 |
| Montée en charge | Fraction du potentiel atteinte chaque période | Hypothèse, pas probabilité |
| Flux net / cumul | Bénéfices moins coûts de la période / somme depuis investissement | Échéancier |
| Délai de retour | Première période où cumul atteint zéro ou devient positif | Central : fin 2029 en simulation |
| Plafond physique | Maximum de bénéfice possible sous périmètre et hypothèses explicités | Écart de jours × agents × durée ; pas prévision |
| Plafond de dépense | Coût maximum compatible avec bénéfices simulés | Pas autorisation de dépense |
| Sensibilité / hypothèse critique | Variation d'un paramètre à la fois / plus faible variation relative faisant basculer le verdict | Facteurs multiplicatifs ex æquo ; part économisable prioritaire à vérifier |
| Sourcé / estimé / hypothèse | Observation référencée / calcul dérivé avec règle / valeur supposée | Ne pas transformer simulation en fait |
| Oracle | Référence indépendante de comparaison des résultats | #59 météo seule, 168 clés, pas Q2 |
 
### Arbitrages de définition
BDIFF classe des événements ; MDF qualifie un danger et non des départs. IGN mesure une surface de masque, pas une surface administrative ou brûlée. L'horodatage MDF n'est pas assimilé sans réserve à sa validité. Le seuil météo, la cible SMART, l'alerte statistique et le seuil d'action sont distincts. Un coût national d'indemnité n'est pas un coût marginal local. Sources exactes et conditions : [sources](sources_et_hypotheses.md). 
