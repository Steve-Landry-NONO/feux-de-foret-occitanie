# KPI-RACER-02 — Qualification du portefeuille et décisions de maintien

9 décembre 2026 · Steve Landry NONO (coordination), avec assistance ChatGPT · candidat à revue de domaine. Périmètre : cas pédagogique SDIS 31, saison 2027. Base main b4974b265d72731935e4fdf89df539065a6434d8 ; dossier #76 au relevé 1275484f629e2071b73335760c608b55aed8252f.

## 1. Règle de qualification

Consigne Marine Prost, dossier KPI, bloc C : jugement par critère ; si l'indicateur n'est pas RACER, le corriger, le remplacer par un proxy déclaré ou le retirer. Cette pièce est un registre de décision et de preuves, non une nouvelle série de fiches. Les définitions et formules restent dans [les fiches de Ludovic](02_fiches_indicateurs.md), notamment §10 ; les questions et tests RACER dans [le cadrage de Chantal](questions_analytiques_racer.md) ; les références et le protocole dans [attribution](03_attribution.md). Les appréciations ci-dessous explicitent le verdict de portefeuille proposé sans écraser leurs contributions.

S = satisfait dans le périmètre pédagogique évalué ; P = partiel (preuve limitée ou condition non levée) ; N = non satisfait (preuve indispensable absente). Aucun score moyen compensatoire ; 5 S nécessaires à une qualification complète pour l'usage annoncé. Un accord de revue GitHub sur une fiche ne vaut pas accord du décideur SDIS. Les appréciations de pertinence portent sur le lien avec la décision, pas la faisabilité. Les critères Easy et Robust incluent la collecte et l'incertitude ; une formule simple ne suffit pas. Accepted partiel pour Q3/Q4 : accord du groupe sur le cadrage documentaire et calcul, pas acceptation de l'usage opérationnel. Aucun seuil terrain inventé.

## 2. Matrice 6 × 5

| Question / KPI candidat | Relevant | Accepted | Credible | Easy | Robust |
|---|---|---|---|---|---|
| Q1 — départs / 1 000 ha / an | S | N | N | P | P |
| Q2 — couverture des jours avec feu | S | N | N | P | P |
| Q3 — jours-département activés simulés | S | P | P | S | P |
| Q4 — écart interannuel des taux simulés | S | P | P | S | P |
| Q5 — médiane alerte–première arrivée | S | N | N | N | P |
| Q6 — déficit maximal simultané par catégorie | S | N | N | N | P |

Total : 8 S, 12 P, 10 N = 30 appréciations. Ce décompte ne mesure ni la performance SDIS ni la note du dossier.

## 3. Registre des preuves et des actions (30 critères)

Les identifiants P01–P07 renvoient à des pièces uniques ci-dessous. Une action est une condition de requalification, non un résultat déjà obtenu. Les responsables sont proposés selon les rôles existants ; les seuils de métier sont à faire approuver avant observation.

| ID | Verdict | Justification et preuve | Action / preuve de clôture attendue | Pilote proposé |
|---|---|---|---|---|
| Q1-R1 | S | P01 §10.2, P02 Q1a–c : une fréquence normalisée éclaire le classement pour prévention, sans mesurer seule le risque. | Maintenir cette portée ; si le taux double à couverture constante, demander une revue de priorité, pas une réallocation automatique. | Steve |
| Q1-A | N | P01 : forêt, échelle, période et comparabilité non acceptées par décideur. | Obtenir accord daté sur définition forêt, maille, période, règles de classement et propriétaire. | Steve / SDIS |
| Q1-C | N | P03 : BDIFF réservée, couverture non démontrée ; P04 : masque statique 2022/COG 2025, pilote seulement. | Obtenir extraction autorisée et couverture prouvée, dédupliquer événements, vérifier compatibilité géographique et temporelle ; preuve de provenance et jointure. | Maeva / Stéphane |
| Q1-E | P | P04 : dénominateur communal disponible, mais numérateur et raccord millésimé manquants (P01). | Reproduire calcul sur données autorisées, publier taux de lignes utilisables, rejets et coût/temps de mise à jour. | Stéphane / Ludovic |
| Q1-R2 | P | P01 §10.2 : faibles effectifs, exclusions, sous-déclaration et évolution du masque peuvent modifier le classement. P04 ne démontre pas une série annuelle. | Tester sensibilité aux mailles, périodes, petits effectifs et couverture ; geler critères de comparabilité ; suspendre classement si insuffisants. | Chantal |
| Q2-R1 | S | P01 §10.3, P02 : sécurité du compromis de seuil, complément indispensable à Q3. | Maintenir comme garde-fou de décision ; si couverture baisse, ne pas relever le seuil sur cette seule base. | Steve |
| Q2-A | N | P01/P06 : marge, règle, horizon et cohorte non approuvés par SDIS. | Accord daté sur définition jour avec feu, référence réelle, marge admissible et règle de sécurité. | Steve / SDIS |
| Q2-C | N | P03 : droits, provenance et couverture BDIFF non qualifiés ; MDF-10 ouvert ; P05 ne contient que météo. | Qualifier BDIFF et alias date/fuseau/horizons MDF ; réconcilier événements, jours et anti-jointures. Aucun zéro hors couverture. | Maeva / Stéphane |
| Q2-E | P | P01 §10.3 : C/F simple après qualification, mais cohorte feu/météo non disponible. | Produire procédure reproductible avec C, F, F−C, jours hors couverture et taux de lignes utilisables ; F=0 => taux indéfini. | Stéphane / Ludovic |
| Q2-R2 | P | P01/P06 : sous-déclaration et petits F, biais directionnel indéterminé ; seuil bas peut charger Q3. | Tester sensibilité à exclusions, horizons et couverture, fixer marge avant saison, publier incertitude et jours manqués ; aucune décision si couverture insuffisante. | Chantal / Ludovic |
| Q3-R1 | S | P01 §10.4, P02 Q3a–d : volume calendaire des activations éclaire une comparaison de règles, non une mesure de mobilisation réelle. | Maintenir la séparation avec heures réellement engagées ; si volume double, examiner capacité et planning plutôt que déclarer une dépense doublée. | Steve |
| Q3-A | P | P07 : revues de #67 favorables pour la fiche ; P06 exige acceptation de la règle et unité réelles. | Faire confirmer par Ludovic le périmètre simulé ; obtenir du SDIS accord sur produit professionnel, capacité, unité et dérogations avant usage terrain. | Ludovic / Steve |
| Q3-C | P | P05 : oracle météo 168 clés réconciliées ; MDF-10 ouvert (P03). 2026 descriptif sans oracle (P06). | Confirmer alias date et convention civile auprès du producteur ; reproduire sur couche effectivement lue par les KPI ; rattacher preuve 2026 distincte. | Maeva / Stéphane |
| Q3-E | S | P05 et contrôle §4 : comptage simple et reproductible sur oracle, dénominateurs disponibles ; P06 documente fenêtre. | Maintenir script, version et dénominateur ; Easy satisfait pour rejeu historique seulement, non pour collecte opérationnelle prospective. | Ludovic / Stéphane |
| Q3-R2 | P | P05 : bornes/monotonie correctes ; P06 : sensibilité horizon et calendrier, trois saisons insuffisantes pour bruit. | Figer cohorte avant calcul, afficher S/N et omissions, tester J+2 et fenêtre ; vérifier saison et version ; aucun seuil statistique sans historique suffisant. | Chantal |
| Q4-R1 | S | P01 §10.5, P02 : comparaison des scénarios entre saisons et territoires ; mesure descriptive, non preuve de stabilité causale. | Si écarts augmentent, revoir généralisabilité et comparabilité, sans extrapolation nationale. | Steve |
| Q4-A | P | P07 : cadrage analytique et fiches intégrés ; P06 : règle de comparabilité métier non approuvée. | Figer critères territoriaux, horizon, saisons et règle de lecture avec décideur ; distinguer comparaison descriptive et attribution. | Steve / Ludovic |
| Q4-C | P | P05/P06 : deux saisons réconciliées, troisième descriptive ; pas de série nationale harmonisée ni historique incendie autorisé. | Qualifier MDF-10 ; reproduire 2026 ; documenter séries supplémentaires et couverture nationale si obtenue. | Maeva / Stéphane |
| Q4-E | S | P05 et §4 : taux à dénominateurs identiques calculables, écart signé simple en points. | Maintenir contrôle des mailles et dénominateurs ; ne pas assimiler facilité du diagnostic à celle de la preuve causale. | Ludovic |
| Q4-R2 | P | P06 : dépendance temporelle, trois saisons insuffisantes, comparateurs météo non validés toutes dimensions. | Étendre historique homogène, tester ruptures et sensibilité J+2/territoires ; ne pas confondre écart et tendance ou alerte. | Chantal |
| Q5-R1 | S | P01 §10.6, P02 Q5a–c : délai éclaire prépositionnement, pas seul qualité de service. | Maintenir décision de revue des secteurs et catégories si délai augmente à population comparable. | Steve |
| Q5-A | N | P01 : point de départ, première arrivée et objectifs non validés par SDIS. | Accord sur événements d'horodatage, population, catégories, responsable et objectif de délai. | Steve / SDIS |
| Q5-C | N | P01/P02 : aucun journal opérationnel qualifié ; première alerte BDIFF ne renseigne pas l'arrivée. | Obtenir journaux autorisés, clés intervention et horodatages ; contrôler durées, complétude, doublons et exclusions. | Maeva / Stéphane |
| Q5-E | N | P01 : pas de flux réel appariable et disponible. | Construire procédure versionnée sur journaux autorisés ; démontrer fréquence, coût de collecte et taux de lignes utilisables. | Stéphane |
| Q5-R2 | P | P01 : médiane proposée avec P90 et effectifs ; exclusion des cas longs et changement de population peuvent biaiser. Aucun test terrain. | Tester censure, valeurs extrêmes, catégories et données manquantes ; publier P90, effectifs et couverture ; faire approuver garde-fou. | Chantal |
| Q6-R1 | S | P01 §10.7, P02 Q6a–c : déficit par catégorie éclaire les renforts simultanés. | Si déficit augmente, examiner l'affectation et les renforts par catégorie, pas sommer personnes et engins. | Steve |
| Q6-A | N | P01 : besoins, durées, compétences et affectations non validés. | Faire approuver catalogue de scénarios, catégories compatibles, disponibilité, règles exclusives et marge de déficit. | Steve / SDIS |
| Q6-C | N | P01/P02 : inventaires et engagements horodatés réels absents ; plusieurs feux le même jour ne prouvent pas simultanéité. | Obtenir besoins, engagements et disponibilités versionnés ; contrôler recouvrements et provenance. | Maeva / Stéphane |
| Q6-E | N | P01 : reconstruction d'intervalles et affectation de moyens mutualisés non réalisables sur données réelles disponibles. | Démontrer calcul sur plages, catégories et clés uniques ; tests de chevauchement et affectation exclusive ; mesurer coût et fréquence. | Stéphane / Ludovic |
| Q6-R2 | P | P01 §10.7 : garde-fou exclusivité et scénarios proposés, pas de test réel ni calibration des besoins. | Tester durées, pannes, polyvalence, mutualisation et scénarios extrêmes ; publier sensibilité ; ne pas interpréter stress test comme observation. | Chantal / Ludovic |

## 4. Preuves de calcul vérifiées pendant cette qualification

Contrôle direct en JavaScript sur le CSV versionné P05 (lecture GitHub au SHA de base du dossier, pas une réexécution PostgreSQL ni une nouvelle collecte) :
- 168 lignes et 168 clés distinctes (année, territoire, horizon, seuil) ;
- toutes les lignes respectent 0 ≤ jours_surveillance ≤ jours_eligibles ;
- comptages monotones entre seuils 2, 3 et 4 pour chaque groupe année/territoire/horizon ;
- les 12 lignes du 31 couvrent 119 jours éligibles chacune. Les compteurs J+1 ≥2/≥3 sont 16/1 (2024), 51/10 (2025) ; J+2 12/1 et 47/10. Voir P06 pour 2026, hors oracle.
- Q4 : à J+1 ≥3, 100 × (10−1)/119 = +7,56 points entre 2024 et 2025. Ce n'est pas une alerte calibrée.

Ces tests établissent cohérence interne du CSV et calculabilité historique, non validité de l'horodatage source, exhaustivité feu, coût réel ou qualité de l'entrepôt candidat. Pour rendre ce contrôle reproductible, le script associé vérifie le schéma, les clés attendues, les bornes, la monotonie et les compteurs régionaux, sans dépendance BDIFF. Les références IGN (P04) sont des preuves versionnées du pilote déjà intégré, pas une nouvelle extraction WFS.

## 5. Verdicts et composition du portefeuille

| Q | Verdict du KPI initial | Jeu pédagogique utilisable maintenant | Jeu opérationnel | Porte de réintégration |
|---|---|---|---|---|
| Q1 | Écarté du jeu calculable ; fiche conservée au backlog | Surface forestière IGN en contexte descriptif (pas proxy du risque ni du taux de feu) | Non retenu | Q1-A/C/E/R2 levés |
| Q2 | Écarté du jeu calculable ; garde-fou bloquant conservé | Définition du garde-fou, valeur NULL/non calculable ; aucune substitution météo | Non retenu ; interdit de conclure à la sécurité | Q2-A/C/E/R2 levés |
| Q3 | Conditionnel, retenu comme simulation pédagogique | Jours-département activés simulés, S/N secondaire ; proxy partiel de charge calendaire, non heures/économie | Non retenu comme mesure de mobilisation | Q3-A/C/R2 levés et journaux réels pour mesure opérationnelle ; garde-fou Q2 qualifié |
| Q4 | Conditionnel, retenu comme diagnostic descriptif | Écart signé des taux simulés, pas tendance ni preuve de stabilité | Non retenu comme preuve d'efficacité ou de généralisation | Q4-A/C/R2 levés |
| Q5 | Écarté du jeu calculable, reporté | Fiche de besoin et protocole, pas de valeur réelle ni proxy première alerte | Non retenu | Q5-A/C/E/R2 levés |
| Q6 | Écarté du jeu calculable, reporté | Scénarios fictifs éventuellement illustratifs, séparés, aucun résultat réel déclaré | Non retenu | Q6-A/C/E/R2 levés |

Bilan : deux mesures pédagogiques conditionnelles, quatre KPI écartés du jeu de résultats calculables, zéro KPI opérationnel qualifié et zéro indicateur entièrement RACER au sens des cinq critères sur le périmètre initial. Les six questions restent dans la commande ; écarter un KPI de la restitution chiffrée ne supprime pas le besoin. Q3 est déjà défini comme simulation dans les fiches ; aucun nouveau proxy n'est présenté comme équivalent à un résultat terrain. Q4 ne peut être extrapolé à la France. Q1 surface seule relève du contexte. Q2 reste garde-fou indispensable, même non calculable : ne pas relever un seuil réel sur la seule baisse Q3. Le jeu pédagogique descriptif est distinct du jeu final RACER : les deux mesures conditionnelles sont explicitement non finalisées, et l'écart pédagogique est déclaré. Pas de GO terrain.

## 6. Pré-mortem du jeu v0 et décisions de garde

Classement qualitatif proposé par coordination (pas probabilités mesurées) : probabilité décroissante selon les lacunes présentes, gravité indépendante ; P1 = forte, P2 = moyenne ; G1 = critique sécurité, G2 = majeure décision. Les rangs sont révisables par Chantal.

| Rang probabilité | Risque dans un an | Gravité | Garde-fou et risque résiduel |
|---|---|---|---|
| 1 (P1) | Sources feu/SDIS restent indisponibles ou couverture change, produisant un gain apparent | G1 | Publier couverture attendue, exclusions, valeurs NULL ; ne pas classer/relever seuil si couverture non démontrée. Résiduel : sous-déclaration non détectée. |
| 2 (P1) | Décideur interprète jours météo simulés comme économies ou sécurité réelles | G1 | Séparer charge simulée/heures payées, Q2 bloquant, validation métier et attribution avant recommandation. Résiduel : décision hors protocole. |
| 3 (P2) | Rupture de calendrier/modèle ou saison atypique fausse comparaison | G2 | Figer fenêtres et version, tester horizons, documenter ruptures ; bruit non estimable actuellement. Résiduel : dépendance temporelle et manque de recul. |

## 7. Preuves et gouvernance

- P01 : [fiches #67](02_fiches_indicateurs.md), blob f79b9ebe50830ed2bb830bb22e39675765acb304, §3 et §10 ; [PR originale](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/67).
- P02 : [cadrage #77](questions_analytiques_racer.md), blob 8d4672796cfed58f93a246a7bbeb31266aba4ab9, §2–4.
- P03 : [arbitrage Sources #59](../docs/sources/arbitrage-2026-12-08.md) : BDIFF, MDF-10, droits et conditions.
- P04 : [manifeste IGN #56](../datasets/public/exposition_forestiere_31/manifest.json) et [qualification source](../docs/sources/fiches/qualification-sources-finale.md) : IGN Masque Forêt V1 et ADMIN EXPRESS, Licence Ouverte 2.0, masque 2022 / COG 2025.
- P05 : [oracle MDF](../docs/sources/preuves/oracle-q3-meteo-2024-2025.csv), [manifeste](../docs/sources/preuves/manifest-q3-meteo-2024-2025.json), Météo-France Archives de la Météo des forêts, Licence Ouverte 2.0 ; SHA-256 a25727228b12532c2dbcf7b76b57ebbd8a148b6e94e205a477e2ecb2dfd2eed7.
- P06 : [attribution #66](03_attribution.md), blob 45264f85fc6a44942fd7cb43f4618c7186d456b9 ; fenêtre, bruit, limites et plan d'évaluation.
- P07 : [#67 fusionnée](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/67) et [#77 fusionnée](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/77) : avis du groupe sur les pièces, pas acceptation SDIS.

La coordination propose le portefeuille. Ludovic doit revoir verdicts/formules, Chantal qualité/pré-mortem, Maeva preuves et restrictions, Stéphane reproductibilité. Les approbations précédentes ne valident pas ce nouveau document. Toute levée de réserve exige preuve et entrée au journal ; voir [décisions](journal_decisions.md). 


## 8. KPI-RACER-03 — Requalification descriptive ciblée Q3/Q4

Le périmètre initial et ses 30 jugements restent inchangés. Pour la restitution pédagogique, la coordination propose un contrat plus étroit : oracle météo #59 figé, saisons 2024–2025, 13 départements et agrégat Occitanie, J+1/J+2, seuils 2/3/4, fenêtre commune selon convention MDF-10. Q3 compte les activations simulées dans ce jeu ; Q4 compare les taux de ce même jeu. Ni généralisation à 2027, ni validation des dates civiles par le producteur, ni mobilisation réelle, ni tendance statistique. 2026 demeure un complément descriptif distinct.

### Contrat de décision et test RACER du périmètre restreint

| Critère | Q3 | Q4 | Verdict proposé et preuve restante |
|---|---|---|---|
| Relevant | Choisir les scénarios à examiner, pas la doctrine terrain | Décider si les écarts imposent d'étudier la sensibilité avant généralisation | S : questions #77 et fiches #67 |
| Accepted | Coordination accepte cette définition et ses limites pour la restitution | Coordination accepte l'écart signé et la restriction à deux saisons | P : demander validation explicite du responsable KPI sur ce contrat, qualité et Sources sur leurs périmètres ; aucune acceptation SDIS |
| Credible | Comptage exact sur oracle figé sous convention documentée | Différence de taux calculée sur mêmes dénominateurs et seuils | P : preuve numérique disponible ; confirmer le périmètre Sources et reproduire le script ; MDF-10 reste ouvert pour interpréter les dates |
| Easy | Comptage et lecture de S/N avec script sans dépendance externe | Soustraction de taux et publication des deux valeurs de départ | S pour l'usage historique, pas pour un flux opérationnel |
| Robust | Sensibilité année/horizon/territoire, bornes et monotonie | Sensibilité horizon/seuil, comparabilité des dénominateurs, contrôle des sommes | P : tests ci-dessous réalisés directement sur CSV ; revue Chantal et exécution indépendante du script attendues ; aucune robustesse prospective ni statistique revendiquée |

### Résultats de sensibilité — calcul direct sur P05

| Territoire | Horizon | 2024 : réduction ≥2 vers ≥3 | 2025 : réduction ≥2 vers ≥3 |
|---|---|---:|---:|
| 31 | J+1 | 93,75 % | 80,39 % |
| 31 | J+2 | 91,67 % | 78,72 % |
| Occitanie | J+1 | 80,89 % | 72,81 % |
| Occitanie | J+2 | 89,32 % | 76,84 % |

Les huit réductions sont supérieures à 50 % (cible candidate rétrospective, non test prospectif). Les écarts Q4 2025−2024 au seuil 3 sont +7,56 points pour le 31 aux deux horizons ; +6,46 points pour Occitanie J+1 et +6,66 points à J+2. Au seuil 2 : +29,41 points pour le 31 et +16,03 pour Occitanie aux deux horizons. Au seuil 4 : zéro pour le 31, +0,39 et +0,45 point pour Occitanie. L'amplitude dépend du seuil : ne pas réduire Q4 à une valeur unique ni à une tendance. La région inclut le 31 et n'est pas un témoin indépendant. L'oracle agrégé ne permet pas de tester des sous-fenêtres journalières, les exclusions individuelles ou l'incertitude d'échantillonnage ; ne pas prétendre avoir effectué ces tests. Le garde-fou Q2 demeure bloquant pour tout changement opérationnel.

Le script associé imprime les huit comparaisons et douze écarts, avec contrôle de la cohorte et des dénominateurs. Ces résultats ont été recalculés en JavaScript sur le CSV versionné ; l'exécution Python indépendante reste à consigner. La coordination ne déclare pas les deux KPI entièrement RACER avant confirmation des preuves et des responsables. Pour le jeu descriptif, l'accord métier opérationnel n'est pas un prérequis à la seule restitution pédagogique, mais reste indispensable à toute promotion terrain.
