# Dossier KPI — SDIS 31, saison 2027

**Édition de travail du 9 décembre 2026 — rendu pédagogique en cours de qualification.** HETIC MD5, enseignement Marine Prost. Échéance officielle : vendredi 11 décembre 2026, 23 h 59 (Paris). Le rendu intermédiaire demandé en classe n'est pas assimilé à une remise officielle confirmée.

## Parcours de lecture et conformité

| Bloc | Pièce de référence | État au relevé |
|---|---|---|
| A Diagnostic | [Diagnostic et objectifs](01_diagnostic_objectifs.md) | Candidat ; hypothèse métier non tranchée |
| B Objectifs | [Diagnostic et objectifs](01_diagnostic_objectifs.md) | Un objectif chiffré sur référence simulée ; O2 conditionnel, O3/O4 reportés ; exigence 3–5 SMART non satisfaite intégralement |
| C Fiches | [Fiches indicateurs](02_fiches_indicateurs.md) | Six fiches intégrées #67 ; trois blocs et journal de corrections ; RACER conditionnel |
| D Référence/bruit/alerte | [Fiches §10](02_fiches_indicateurs.md#10-journal-des-corrections-du-8-décembre) | Q3 historique réconcilié ; bruit non estimable ; calcul de référence versionné |
| E Attribution | [Protocole](03_attribution.md) | Intégré #66 ; comparateurs présélectionnés, pas de causalité établie |
| Qualification finale | [Matrice RACER et verdicts](qualification_racer.md) | 30 critères évalués ; §8 contrat descriptif Q3/Q4 et sensibilité ; Q3/Q4 conditionnels, Q1/Q2/Q5/Q6 hors restitution chiffrée ; aucun KPI opérationnel qualifié |
| Cadrage analytique / RACER | [Questions, sources et RACER](questions_analytiques_racer.md) | Intégré #77 ; avis coordination, KPI et Sources |
| F Classement | [Classement](04_classement.md) | O1 étude prioritaire ; reports explicites |
| G ROI | [ROI](05_roi.md) | Simulation, pas de coûts locaux validés ; plafond et règle de confirmation explicites |
| H Décisions et définitions | [Journal](journal_decisions.md) · [Glossaire](glossaire.md) | Candidats à revue |
| Sources | [Sources et hypothèses](sources_et_hypotheses.md) | Statuts et attribution ; données locales manquantes |

## Reproduction
Depuis la racine du dépôt : `python kpi/calculs/reference_q3.py` puis `python kpi/calculs/roi_scenarios.py` et `python kpi/calculs/controle_racer.py`. Le premier lit l'oracle nettoyé #59 et ne mesure pas une doctrine SDIS ; le second simule des hypothèses économiques. Maeva a reproduit la référence 2024–2025 sur #69. Ne pas considérer la CI générale comme une exécution de ces scripts. 2026 est le recalcul descriptif rapporté dans #66, pas un oracle indépendant. 

## Provenance et gouvernance
Les pièces sont réunies pour lecture et revue, pas pour déclarer les PR originales validées. #65 Maeva (sources), #66 Chantal (attribution), #67 Ludovic (fiches), #69 et #70 Steve (diagnostic/ROI), contributions assistées par IA déclarées dans les PR ; Stéphane responsable de la reproductibilité du pipeline. Les responsables doivent confirmer leurs pièces et leurs modifications avant promotion finale. Voir le [registre des décisions](journal_decisions.md). MDF publique : outil d'information et de prévention, non doctrine opérationnelle SDIS. Aucun changement de règle terrain recommandé tant que Q2, MDF-10 et le contexte métier ne sont pas qualifiés. BDIFF réservée ; aucun agrégat historique réservé repris intentionnellement. Aucun GO opérationnel.

## Registre d'assemblage — références exactes

| Pièce | PR / SHA source | Statut |
|---|---|---|
| Sources | #65 `e9660f7718b9b5f244b73a4a6ff28ef897e1917f` | Blob identique |
| Attribution | #66 `7b00403b25edac5daf6fca9914bad92e70832d7e` | Intégré #66 ; blob identique |
| Fiches | #67 `e7fed19b0621c740920f6ee09992426d6e339e26` | Intégré #67 ; blob identique ; §10 prévaut sur formulations antérieures contradictoires |
| Diagnostic et calcul référence | #69 `8af21e0cc5352e8a946c70ae9c180946023e5b41` | Blobs d'origine, mise à jour #69 en cours de revue |
| Classement, ROI et script | #70 `9bb6974162a09cdef372affe9eb6b3d434fe0677` | Classement/script identiques ; ROI complété par coordination le 9/12 (plafond et attribution) |

Le §10 des fiches de Ludovic constitue le dernier état des corrections, et non une deuxième fiche indépendante. La consolidation ne certifie pas l'accès de chaque auteur aux supports originaux. Les éléments redondants et le pré-mortem classé par probabilité/gravité doivent être revus par le responsable KPI. Les trois à cinq objectifs SMART entièrement testables ne sont pas atteints ; ne pas masquer l'écart par des objectifs techniques hors commande. Les responsables doivent approuver ce SHA, puis résoudre les PR originales sans double comptage.

Synchronisation du 9 décembre : main `b4974b265d72731935e4fdf89df539065a6434d8` inclut #56, #67, #66 et #77. Les deux fichiers #67/#66 ne figurent plus dans le diff de #76. La correction Sources #65 est reprise à l'identique ; la correction #69 en cours de revue doit être reprise avant la fusion de #76, sans écraser les contributions originales ni présumer les avis sur les SHA nouveaux.
