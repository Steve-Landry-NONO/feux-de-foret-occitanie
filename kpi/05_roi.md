# KPI-S4-01 — ROI prévisionnel du pilote de surveillance
8 décembre 2026 — Steve Landry NONO, assistance ChatGPT. Simulation pédagogique, pas devis, budget SDIS ni prévision causale. Références : séance 4 Marine Prost, pages 8–27 et 34 ; #65 sources économiques, #66 attribution, #69 objectifs.

## Périmètre et horizon
O1 : tester un scénario J+1 ≥3 contre ≥2 sur la même fenêtre 5 juin–1er octobre. O2 : non-dégradation de couverture obligatoire avant déploiement réel. Trois saisons 2027–2029, investissement en année 0, euros constants, sans actualisation ni valeur résiduelle. Les résultats météo de 2024/25 donnent 15 et 41 journées de différence sur 119 ; 2026 donne 64 selon recalcul descriptif #66, non réconcilié avec un oracle indépendant. Ces valeurs ne prédisent pas 2027. Source Météo-France, Archives MDF, Licence Ouverte 2.0, oracle et manifeste #59. MDF-10 ouvert.
 
## Coûts centraux (tous hypothèses)
Initial : adaptation 2 400 €, qualification 1 800 €, formation 1 200 €, sécurisation/déploiement 1 600 €, total 7 000 €. Annuel : hébergement et sauvegardes 300 €, maintenance 1 200 €, mesure/évaluation 900 €, coordination/lecture 600 €, total 3 000 €. Les coûts de mesure et de lecture sont les coûts cachés explicités. Aucun devis. Qualification BDIFF, collecte SDIS et exigences de sécurité susceptibles de dépasser ces enveloppes ; si non financées, ne pas déployer. Prudent initial 9 000 € et annuel 4 000 €, optimiste 5 500 € et 2 500 €, enveloppes hypothétiques et non devis détaillés.

## Bénéfices et mesure
Bénéfice direct : heures de renfort théoriquement libérables = différence de jours × agents × heures. Bénéfice évité monétaire : seules les heures marginales effectivement évitables × coût horaire marginal applicable. Le coefficient f modélise la fraction de ce potentiel donnant lieu à une économie monétaire, pas une probabilité causale. Ne pas additionner temps réaffectable et économies. Feux, hectares, vies, blessés évités : bénéfices potentiels non monétisés, pas d'effet démontré. Mesurer Q3, heures réellement mobilisées, dépenses marginales RH, transferts d'activité et Q2 ; suivre les résultats de sécurité indépendamment du ROI. Plan d'attribution #66 : comparateurs à qualifier et protocole à geler avant saison.
 
## Paramètres et trois scénarios
D = jours de différence (observations historiques météo sous MDF-10, réutilisées comme hypothèses futures), A = agents, H = heures/jour, C = €/heure marginale, f = fraction économisable, m = montée en charge. A,H,C,f,m et coûts sont des hypothèses non validées. Les taux nationaux SPV cités dans #65 ne constituent pas un tarif local applicable ; C est une hypothèse illustrative à vérifier par règles RH et coûts réellement évitables. Prudent 15/4/8/9/25%, central 41/4/8/10/60%, optimiste 64/6/8/13/85%. Montées en charge respectives 50/75/100%, 50/80/100%, 75/100/100%. Pas de bénéfice opérationnel présumé si garde-fou échoue : cas arrêt, coûts déjà engagés à distinguer, bénéfice nul.
 
Bénéfice annuel = D × A × H × C × f × m. Coût total = initial + 3 × annuel. ROI = (bénéfices − coûts)/coûts.

| Scénario | Coût total | Bénéfices | Net | ROI | Retour |
|---|---:|---:|---:|---:|---|
| Prudent | 21 000 € | 2 430 € | −18 570 € | −88,43 % | Non atteint |
| Central | 16 000 € | 18 105,60 € | 2 105,60 € | 13,16 % | Fin 2029 |
| Optimiste | 13 000 € | 93 350,40 € | 80 350,40 € | 618,08 % | Fin 2027 |
 
L'optimiste combine plusieurs hypothèses favorables, ne constitue pas un résultat probable. Aucune probabilité attribuée.

## Échéancier central
| Période | Coût | Bénéfice | Flux net | Cumul |
|---|---:|---:|---:|---:|
| Année 0 | 7 000 | 0 | −7 000 | −7 000 |
| 2027 | 3 000 | 3 936 | 936 | −6 064 |
| 2028 | 3 000 | 6 297,60 | 3 297,60 | −2 766,40 |
| 2029 | 3 000 | 7 872 | 4 872 | 2 105,60 |

Retour à la fin de la troisième saison ; pas d'interpolation mensuelle en l'absence de calendrier des encaissements.

## Plafonds et sensibilité (un paramètre à la fois)
Central : bénéfice annuel à maturité minimum 6 956,52 € (16 000 / 2,3) ; plafond total 18 105,60 €, plafond initial 9 105,60 € si annuel inchangé ; plafond annuel 3 701,87 € si initial inchangé. Plafonds de rentabilité, pas d'autorisation de dépense.
À paramètres constants, seuils de bascule : f = 53,0223 % (au lieu de 60 %), D = 36,2319 jours (37 entiers), C = 8,8370 €/h (au lieu de 10), A = 3,5348 agents (4 entiers), H = 7,0696 h (au lieu de 8). Ces cinq facteurs multiplicatifs ont la même variation relative critique de −11,63 % en modèle continu ; aucun facteur unique n'est mathématiquement dominant. Pour initial : +30,08 % ; pour récurrent : +23,40 %. Montée en charge cumulée minimale 2,0325 au lieu de 2,3 (−11,63 %), soit m2027 ≥0,2325 si autres années constantes. Si 2027 ne produit aucun bénéfice, ROI = (14 169,60−16 000)/16 000 = −11,44 %. Priorité de validation : f, car il conditionne la traduction du potentiel météo en dépense réellement évitée ; C, D et autres facteurs sont également sensibles. Un garde-fou sécurité non satisfait bloque le pilote indépendamment du ROI. 
TL;DR : à trois saisons, scénario central rentable seulement si les hypothèses économiques tiennent, notamment au moins 53,03 % du potentiel de charge monétisable et une montée en charge suffisante, et si la couverture des journées avec feu est préservée. Sinon reporter ou redimensionner. Aucun gain SDIS démontré.
 
## Validation attendue
Maeva : sources et fourchettes ; Ludovic : cohérence KPI ; Chantal : calcul, attribution et garde-fou ; Stéphane : reproductibilité. Vérifier les coûts locaux avant décision. Le script compagnon reproduit les trois scénarios et les échéanciers, sans accès à BDIFF. Les références météo historiques 2024–2025 sont dans #59, 2026 dans #66 ; scénario économique indépendant des données réservées.

## Complément de consolidation du 9 décembre — plafond physique et attribution

Sur l'oracle météo #59, département 31, J+1, 2025, la référence ≥2 active 51 jours sur 119 ; ≥3 en active 10. L'écart de 41 jours est le plafond de différence entre ces deux règles sur cette cohorte, pas une prévision annuelle. La suppression de toute activation du scénario ≥2 ne pourrait dépasser 51 jours dans cette cohorte, mais ce scénario extrême n'est pas proposé. À 4 agents × 8 h par jour (hypothèses), 41 jours correspondent à 1 312 agent-heures théoriques. À 10 €/h et 100 % d'évitabilité (hypothèses), plafond conditionnel 13 120 €/saison, soit 30 176 € sur la montée en charge centrale de 2,3 saisons équivalentes. À 60 % : 18 105,60 € sur l'horizon. Ces plafonds sont estimations dérivées de l'oracle et d'hypothèses, non coûts réellement évitables. Référence 2024 : écart 15 jours ; 2026 : écart descriptif 64, à reproduire sur staging. Le script [reference_q3.py](calculs/reference_q3.py) calcule les écarts historiques ; [sources](sources_et_hypotheses.md) documente le statut de chaque paramètre.

La référence budgétaire est le planning normal et les dépenses qui auraient été engagées sans le projet. Selon le [plan d'attribution](03_attribution.md), préenregistrer les comparateurs, la période, la couverture et la marge Q2, puis mesurer l'écart attribuable d'heures supplémentaires effectivement payées et de dépenses marginales, net des transferts et des autres changements. À hypothèses de coût central constantes, il faudrait au minimum 16 000 € de dépenses réellement évitées cumulées sur trois saisons pour un ROI non négatif, soit 6 956,52 € par saison à maturité sous la montée en charge supposée. Confirmer seulement si l'incertitude sur le gain attribuable soutient ce minimum et si le garde-fou Q2 est satisfait. Sans couverture, comparateur valide ou précision suffisante : conclusion indéterminée ; ne pas déployer sur cette seule simulation. Distinguer KPI prospectif d'heures-agents et de coût marginal (à qualifier) de Q3. Le ROI réel non estimable de #66 est compatible avec le ROI hypothétique de ce document.
