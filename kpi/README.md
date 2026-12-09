# Dossier KPI — SDIS 31, saison 2027

**Édition de travail du 9 décembre 2026 — rendu pédagogique en cours de qualification.** HETIC MD5, enseignement Marine Prost. Échéance officielle : vendredi 11 décembre 2026, 23 h 59 (Paris). Le rendu intermédiaire demandé en classe n'est pas assimilé à une remise officielle confirmée.

## Parcours de lecture et conformité

| Bloc | Pièce de référence | État au relevé |
|---|---|---|
| A Diagnostic | [Diagnostic et objectifs](01_diagnostic_objectifs.md) | Candidat ; hypothèse métier non tranchée |
| B Objectifs | [Diagnostic et objectifs](01_diagnostic_objectifs.md) | Un objectif chiffré sur référence simulée ; O2 conditionnel, O3/O4 reportés ; exigence 3–5 SMART non satisfaite intégralement |
| C Fiches | [Fiches indicateurs](02_fiches_indicateurs.md) | Six fiches, trois blocs et journal de corrections ; RACER conditionnel ; revue finale du responsable |
| D Référence/bruit/alerte | [Fiches §10](02_fiches_indicateurs.md#10-journal-des-corrections-du-8-décembre) | Q3 historique réconcilié ; bruit non estimable ; calcul de référence versionné |
| E Attribution | [Protocole](03_attribution.md) | Comparateurs présélectionnés, pas de causalité établie |
| F Classement | [Classement](04_classement.md) | O1 étude prioritaire ; reports explicites |
| G ROI | [ROI](05_roi.md) | Simulation, pas de coûts locaux validés ; plafond et règle de confirmation explicites |
| H Décisions et définitions | [Journal](journal_decisions.md) · [Glossaire](glossaire.md) | Candidats à revue |
| Sources | [Sources et hypothèses](sources_et_hypotheses.md) | Statuts et attribution ; données locales manquantes |

## Reproduction
Depuis la racine du dépôt : `python kpi/calculs/reference_q3.py` puis `python kpi/calculs/roi_scenarios.py`. Le premier lit l'oracle nettoyé #59 et ne mesure pas une doctrine SDIS ; le second simule des hypothèses économiques. Maeva a reproduit la référence 2024–2025 sur #69. Ne pas considérer la CI générale comme une exécution de ces scripts. 2026 est le recalcul descriptif rapporté dans #66, pas un oracle indépendant. 

## Provenance et gouvernance
Les pièces sont réunies pour lecture et revue, pas pour déclarer les PR originales validées. #65 Maeva (sources), #66 Chantal (attribution), #67 Ludovic (fiches), #69 et #70 Steve (diagnostic/ROI), contributions assistées par IA déclarées dans les PR ; Stéphane responsable de la reproductibilité du pipeline. Les responsables doivent confirmer leurs pièces et leurs modifications avant promotion finale. Voir le [registre des décisions](journal_decisions.md). MDF publique : outil d'information et de prévention, non doctrine opérationnelle SDIS. Aucun changement de règle terrain recommandé tant que Q2, MDF-10 et le contexte métier ne sont pas qualifiés. BDIFF réservée ; aucun agrégat historique réservé repris intentionnellement. Aucun GO opérationnel.
