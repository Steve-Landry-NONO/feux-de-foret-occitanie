# Roadmap — actualisation du 08/12/2026

## Plan de convergence courant — objectifs internes

| Étape | Sortie attendue | Responsables |
|---|---|---|
| 08/12 | #55/#59 intégrées ; #61 réserve documentaire à lever ; #54 actualisée ; #60 corrigée | Steve, Maeva, Chantal |
| 08/12 | Recette 019 et compatibilité chargeurs, oracle météo, attribution #46 | Ludovic, Stéphane, Chantal, Maeva |
| 08–09/12 | Candidat nettoyé à parent main, réconciliation des trois documents communs, contrôle des blobs et recette finale | Tous |
| 09/12 | Étoile historisée et testée — jalon officiel | Tous |
| 10/12 | Gel, répétition, support et contrôle des preuves | Tous |
| 11/12 | Entrepôt final et soutenance — jalon officiel | Tous |

Recette indépendante 001–018 réussie selon #61 ; requalification 019 nécessaire. #59 oracle météo intégré ; Q2 réel et BDIFF réservés, MDF-10 ouvert. #58 facultative. Pas de date/heure de remise inventée ; confirmer modalités enseignants. Les échéances internes sont des objectifs.

## Relevé historique du 06/12/2026

## Sprint final proposé (à confirmer collectivement)

| Date | Sortie attendue | Responsables |
|---|---|---|
| 07/12 | #54/#55 révisées ; correction #50 et convergence #44 ; arbitrages sources | Steve, Stéphane, Ludovic, Maeva |
| 08/12 | Recette commune MDF/COG 001–018, cinq journaux, rejeu et rollback ; revue indépendante | Chantal + équipe |
| 09/12 | Étoile historisée et testée — jalon officiel | Tous |
| 10/12 | Gel, démonstration reproductible, dossier et répétition | Tous |
| 11/12 | Entrepôt final et soutenance — jalon officiel | Tous |

#44 CI 018 verte sur `9fb44c8` ; #53 intégré. La recette commune reste bloquée par #50. MDF 9 646 est une preuve isolée sur base neuve, non une preuve conjointe. BDIFF/MDF-10 conditionnent Q2 ; ne pas inventer de résultats. Coordination : renfort sur branche séparée si nécessaire, sans écraser les branches des responsables.

## Trajectoire produit parallèle — Vigie Feux AI

#58 reste brouillon : stabilisation V0.1.5 et recette locale, GEO-V02 B1 contrat forestier puis B2 choroplèthe/B3 fiche territoriale ; GEO-V03 relief après stabilisation ; vent/satellite, Decision Center, Scenario Lab et AI Copilot ultérieurs. Source #56 candidate. Aucun impact sur DW ou chargeurs. Extensions facultatives, gel avant soutenance ; aucun GO produit sur seule CI.

## Relevé historique du 04/12/2026

Les dates du 9 et du 11 décembre sont les échéances pédagogiques ; les autres sont des objectifs internes proposés par la coordination, à ajuster aux preuves. Voir [état](PROJECT_STATUS.md) et [risques](RISQUES.md).

| Date | Sortie attendue | Responsables | Porte de sortie |
|---|---|---|---|
| 04/12 | Attribution MDF, adaptation COG, correction CI 018, consolidation pilotage | Stéphane, Ludovic, Steve | #46 prêt ; #44/#50 compatibles et SHA figés |
| 05/12 | Recette commune sur base neuve et montée de version | Stéphane + Ludovic, Chantal | MDF 9 646 ; COG 4 453/4 446/26 ; cinq journaux ; rollback et rejeu |
| 06/12 | Revues et intégrations atomiques | Steve + relecteurs | CI verte sur SHA exact, preuves et réserves publiées |
| 07/12 | KPI SQL et restitution, relecture des sources | Ludovic, Chantal, Maeva | Q3 rapproché ; Q2 bloqué si BDIFF non qualifié ; dashboard testé |
| 08/12 | Gel fonctionnel et dossier de recette | Tous | Manifestes, modèle, commandes, preuves et limites, aucun défaut bloquant non déclaré |
| **09/12** | **Étoile historisée et testée — jalon officiel** | Tous | Modèle et recette reproductible ; écarts explicités |
| 10/12 | Répétition et dossier de soutenance | Tous | Démo reproductible, rôles, plan de secours |
| **11/12** | **Entrepôt final et soutenance — jalon officiel** | Tous | Livraison selon consignes ; preuve de remise à conserver |

Chemin critique : #44 CI 018 + #50 cinq artefacts → recette #40 → fusion → KPI/dashboard → soutenance. #46 attribution et #51 reprise documentaire peuvent avancer en parallèle. #53 attend revue indépendante ; #31/#47 preuves BDIFF restent réservées. Ne pas rendre le projet dépendant d'un accès BDIFF/IGN/SDIS non garanti. Le pilote IGN 31 reste secondaire ; aucune extension nationale/ML prioritaire.

### Portes GO / NO GO
- G1 : sources autorisées, empreintes, grain et couverture explicites.
- G2 : staging atomique, cinq artefacts COG, réconciliation et rejeu.
- G3 : PostgreSQL neuf et upgrade, contraintes temporelles, concurrence, rollback ; CI du SHA exact.
- G4 : rapprochement KPI et absence de faux zéros ; distinguer historique, fixtures et réel.
- G5 : documentation, contributions, démo et remise. Un échec bloquant non levé interdit le GO final ; déclarer le périmètre démontrable.

## Historique du planning
<details>
<summary>Proposition du 26 novembre 2026</summary>

# Roadmap — proposition du 26/11/2026
Dates internes proposées, à confirmer avec l'équipe.
| Date | Sortie attendue | Tickets |
|---|---|---|
| 27–28/11 | Onboarding, gouvernance, audit conflits | #19–#25, #7, #11, #12 |
| 30/11–01/12 | Sources, référentiel, replis | #4, #5, #7, #8, #13 |
| 02/12 | Qualité et conformité | #14 |
| 04/12 | Pipeline reproductible et modèle | #15, #6 |
| 07/12 | KPI qualifiés et comparaisons | #9, #17 |
| 09/12 | Étoile historisée et testée (jalon officiel), recette dashboard | #16, #10 |
| 10/12 | Recette intégrée et répétition | #18 |
| 11/12 | Entrepôt et soutenance (jalon officiel) | #18 |
Chemin critique : sources → qualité → pipeline → étoile → KPI → recette. Prioriser les livrables pédagogiques avant les extensions. Checkpoint quotidien : faits, preuves, blocages, responsables, échéances et prochaine action. Aucun statut validé sans preuve.

</details>
