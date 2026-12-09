# Journal des décisions

## Synthèse des arbitrages à défendre en soutenance

Ce registre distingue les décisions de coordination, les conventions analytiques, les restrictions de diffusion et les propositions non encore retenues. Les alternatives explicitées sont des comparaisons méthodologiques, non des votes supposés. Les entrées historiques et les preuves restent ci-dessous.

| Enjeu métier | Choix du projet | Pourquoi | Preuve |
|---|---|---|---|
| Qu'est-ce qu'un feu dangereux ? | Distinguer danger anticipé, criticité, gravité et capacité de réponse | Une surface seule ne suffit pas à caractériser les menaces | DEC-013 ; [glossaire](../glossaire.md) |
| Quels territoires comparer ? | Fréquence rapportée aux hectares forestiers, pas à la surface administrative | Les dénominateurs mesurent des réalités différentes | DEC-002, DEC-011 ; [arbitrage Sources](../sources/arbitrage-2026-12-08.md) |
| Comment comparer les seuils ? | Même cohorte J+1/J+2, mêmes périodes | Éviter les biais de population | DEC-003 |
| Quel résultat présenter ? | Q3 météo seul, sous MDF-10 | Reproductible sans exposition de résultats BDIFF réservés | DEC-009, DEC-010 ; [oracle](../sources/preuves/oracle-q3-meteo-2024-2025.csv) |
| Quel seuil recommander ? | Aucun seuil opérationnel prescrit | Q2 non démontré et outil météo public distinct des outils professionnels | DEC-014, DEC-018 |
| Comment chiffrer le gain ? | Jours activés = proxy de charge ; ROI uniquement simulé | Pas de coûts marginaux locaux ni d'attribution causale | DEC-005, DEC-020, DEC-021 |
| Comment traiter l'absence ? | Inconnu distinct de zéro ; simultanéité = chevauchement | Ne pas transformer une lacune en observation | DEC-006, DEC-015 |
| Quand livrer ? | Revue de diffusion et recette indépendante du candidat exact | CI verte ne suffit pas à qualifier la diffusion | DEC-017, DEC-023 |


| Date | Objet | Décision | Justification | Statut |
|---|---|---|---|---|
| 2026-11-17 | Région et commanditaire | Occitanie, commande pédagogique SDIS 31 (Haute-Garonne) | Sujet attribué au groupe | **Validé** |
| 2026-11-17 | Répartition des responsabilités | Steve : coordination ; Maeva : sources ; Chantal : qualité et conformité ; Stéphane : pipelines ; Ludovic : modélisation | Répartition explicitement confirmée par le responsable de coordination | **Validé** |
| 2026-11-17 | Questions du cadrage | Q1 à Q6 retenues, incluant délais d'intervention, effectifs et moyens matériels | Couvrir les deux arbitrages de la commande et leur faisabilité opérationnelle | **Validé pour le cadrage** |
| 2026-11-17 | Revue de pertinence | Chaque question est reliée à une décision opérationnelle | Vérification méthodologique du caractère décisionnel | **Effectuée** |
| 2026-11-17 | Sources, définitions, indicateurs et coûts | Conserver le statut « à vérifier » tant qu'aucune donnée n'a été contrôlée | Éviter toute validation fictive | **En cours** |
| 2026-11-17 | Contributions personnelles | Chaque étudiant doit relire et commiter son analyse sous son compte | Exigence de l'exercice 1 ; fichiers initialement préparés par la coordination | **À réaliser / vérifier** |

**Portée :** la validation du cadrage et des rôles est consignée à la demande du responsable de coordination ; elle ne constitue ni une preuve de vote formel des cinq membres ni une validation de données non examinées.

## Contribution documentaire du 17 novembre 2026 — à relire

La contribution transmise par Chantal CAMARA et restructurée avec l'assistance de ChatGPT (Codex) ajoute la [spécification v1](../specification/specification-v1-2026-11-17.md), issue du document de rendu transmis. L'inventaire, la matrice Q1–Q6 et le README sont alignés sur cette proposition.

- **Constat documentaire :** les fiches BDIFF et archives météo ont été consultées ; les données brutes ne sont pas vérifiées.
- **Réserve :** le chevauchement temporel des sources reste à démontrer.
- **Propositions méthodologiques :** séparer les grains communal et départemental, documenter l'échéance météo, distinguer zéro et absence de données, distinguer multiplicité journalière et simultanéité.
- **Statut :** soumis à relecture via pull request ; aucune validation collective, personnelle des cinq analyses ou opérationnelle n'est ajoutée par cette contribution.

Les responsabilités existantes sont conservées. Les arbitrages sur les périodes, les ressources retenues et la faisabilité de Q5–Q6 restent à consigner après revue.

## Retour de revue du coordinateur — 17 novembre 2026

Revue transmise par Chantal : avis favorable sous réserve des corrections documentaires C1–C3 ; nouvelle revue du diff attendue avant fusion. Cet avis n'est pas enregistré comme une approbation GitHub ni comme une validation des données.

**Provenance et responsabilité :** Chantal CAMARA, référente qualité et conformité, a transmis le document de rendu et demandé son adaptation au dépôt. Le document transmis déclare une assistance de Claude à la rédaction ; la restructuration en spécification v1, la revue des pages publiques et les corrections documentaires ont été réalisées avec l'assistance de ChatGPT (Codex). Cette contribution est soumise à la relecture de Chantal et du groupe ; elle ne constitue ni une rédaction personnelle sans assistance ni une validation des données ou des analyses individuelles.

| Point | Modification documentaire | Statut |
|---|---|---|
| C1 | Provenance et nature de l'assistance explicitées dans la spécification et le journal | Correction proposée ; à relire |
| C2 | Répertoires specification et suivi ajoutés à l'arborescence du README | Correction proposée ; à relire |
| C3 | Licences affichées distinguées des licences des fichiers ; aucune donnée ou calcul déclaré validé | Revue documentaire effectuée ; vérifications métier à faire |
| A1–A4 | [Plan distinct de suivi](../suivi/actions-faisabilite.md), avec résultats attendus et rôles proposés | Planifiées dans le dépôt, non réalisées |

Les commits de correction décrivent l'assistance à la rédaction ; ils ne certifient pas l'appropriation personnelle du texte par un membre. La fusion et la revue finale restent distinctes de cette mise à jour.

## 19 novembre 2026 — Module MD5 KPI et atelier 1

- **Cours examiné :** Bilel Maïz, *Définition de KPIs : mesurer pour décider*, sections 1 à 9 ; atelier « De la décision au premier chiffre » du 19/11/2026, parties A à F.
- **Exigences :** question de décision complète, dix indicateurs candidats triés avec RACER, GQM et arbre à trois niveaux, trois fiches KPI, deux sources consolidées, cinq années de calcul réel, normalisation, sensibilité, effets pervers.
- **Proposition à valider collectivement :** arbitrer le seuil d'activation de surveillance renforcée en Haute-Garonne pour 2027 en comparant couverture des jours avec feu et charge d'activation. La question n'est **pas encore figée** ; elle servira aussi à l'oral de décembre.
- **Document créé :** [atelier 1 — dossier de travail](../kpi/atelier-01-2026-11-19.md).
- **Non réalisé / non prouvé :** aucun export BDIFF ou météo inspecté ni jointure exécutée dans cette contribution ; aucun résultat chiffré ou test de sensibilité validé ; aucun envoi au professeur effectué.
- **Échéance :** envoi le 19/11, même inachevé ; noms demandés `Atelier1_KPI_Equipe_Michel_Marine.pdf` et `Atelier1_calcul_Equipe_Michel_Marine.ipynb` ou .xlsx (adapter le numéro de groupe par les noms des cinq membres).
- **Répartition proposée :** Steve (coordination), Maeva (sources), Chantal (qualité), Stéphane (calcul), Ludovic (arbre et modèle) ; relecture collective.

## 19 novembre 2026 — Mise en œuvre et blocage du calcul réel

**Responsable de la tenue du journal : Steve Landry NONO (coordination).** Cette entrée décrit les actions documentées ; elle ne constitue pas une validation collective.

| Élément | Observation vérifiable | Décision / suite | Responsable proposé | Statut |
|---|---|---|---|---|
| Drive de l'atelier | Quatre fichiers déposés : polycopié, énoncé, PDF de travail et notebook ; [dossier](https://drive.google.com/drive/folders/1iMk2890zeldg9ekIcnssBmdgeEZ9YF-J) | Conserver les versions, ne pas confondre brouillon et remise | Steve | Fait |
| Traçabilité | [Document d'analyse A–F](../kpi/atelier-01-2026-11-19.md), [README](../../README.md) et carte [PIL-08](https://trello.com/c/feST7dYr/) reliés | Relecture par chaque référent | Tous | Fait pour les liens, revue à faire |
| Données incendies | La BDIFF diffuse les incendies à partir de 2006 ; export CSV/ZIP disponible via filtres de localisation et dates, mais **aucun export Haute-Garonne inspecté dans le projet** | Télécharger le CSV filtré sur département 31 et cinq années complètes ; relever schéma, doublons et exhaustivité | Maeva + Stéphane | Bloqué par l'export |
| Dénominateur | Jeu de données public « Surface », diffuseur Ecolab, attribution INSEE/IGN, ressource CSV « Surface - commune » (28/01/2026) ; **CSV non téléchargé ni vérifié** | Inspecter code commune, unité, millésime et correspondances ; superficie du territoire ≠ surface forestière | Maeva + Stéphane | À faire |
| Cinq ans / météo | L'option de comparaison BDIFF + météo n'a pas cinq années communes prouvées | Calcul territorial BDIFF + superficie proposé comme solution de repli pour la partie E ; ne pas le présenter comme preuve du seuil météo | Ludovic + Chantal | Arbitrage collectif requis |
| Livrables | PDF et notebook de **travail** présents sur Drive ; chiffres réels, contrôle des jointures et exécution non produits | Compléter avec résultats réels ou déclarer explicitement les limites dans la remise du jour | Stéphane + Steve | Incomplet |
| Envoi professeur | Aucune preuve d'envoi | Confirmer destinataire, numéro du groupe et heure limite ; envoyer même incomplet selon l'énoncé | Steve | Non confirmé |

**Méthode pour les entrées futures :** consigner date, auteur, fait ou preuve, décision, responsable, échéance, statut et lien vers livrable. Ne jamais inscrire « terminé » pour une tâche dont la preuve manque. Les propositions de la coordination restent « à valider » jusqu'à confirmation de l'équipe.

**Références vérifiées :** [aide à l'export BDIFF](https://bdiff.agriculture.gouv.fr/aide/recherche) ; [BDIFF, précautions sur l'exhaustivité](https://bdiff.agriculture.gouv.fr/aide/generalites) ; [jeu « Surface »](https://www.data.gouv.fr/datasets/surface).


## 8 décembre 2026 — Consolidation rétrospective des arbitrages métier et sources

Entrées ajoutées le 08/12/2026 par la coordination avec assistance de ChatGPT. Les dates indiquent la première preuve retenue ici, pas nécessairement la date effective du choix ; année 2026. Les alternatives sont reconstruites pour expliciter le raisonnement, **pas** des options dont un débat ou vote est attesté. Le journal historique ci-dessus est conservé. Les identifiants ci-dessous indexent les choix et limites ; les statuts d'origine priment. Aucun vote collectif ni avis SDIS n'est inventé.

| ID | Date de preuve | Origine / responsable | Choix ou réserve | Alternative analytique | Justification / conséquence | Statut | Preuve |
|---|---|---|---|---|---|---|---|
| DEC-001 | 17/11 | Coordination | Occitanie, SDIS 31, Q1–Q6 et rôles | Limiter à une étude nationale ou aux seuls calculs techniques | Commande pédagogique et arbitrages opérationnels | Cadrage validé ; pas mandat SDIS | [cadrage](../collectif/questions-retenues-proposition.md) |
| DEC-002 | 19/11 | Coordination / atelier | Ratio administratif comme repli pédagogique distinct de Q1 | Le présenter comme exposition forestière | Dénominateurs différents ; ne pas substituer silencieusement | Repli documenté, pas validation Q1 | [atelier](../../modules/definition-de-kpi/atelier-01/rapport_validation_atelier1.md) |
| DEC-003 | 02/12 (état documenté) | Chantal / équipe (à confirmer) | Comparer seuils 2/3/4 sur jours communs J+1/J+2 | Comparer des cohortes différentes | Éviter biais de couverture ; date de référence non confirmée | Convention exploratoire documentée | [faisabilité](../pedagogie/faisabilite-q1-q6-occitanie.md) |
| DEC-004 | 02/12 | Chantal / équipe (à confirmer) | Jour avec feu = département × jour civil, première alerte, type F | Compter chaque événement comme une journée | Éviter double comptage ; fuseau et couverture ouverts | Convention conditionnelle | [faisabilité](../pedagogie/faisabilite-q1-q6-occitanie.md) |
| DEC-005 | 02/12 | Chantal / équipe (à confirmer) | Q3 : jours activés comme proxy de charge | Chiffrer un budget sans données de coûts | Pas de coûts ni moyens locaux observés | Repli proposé ; pas coût réel | [faisabilité](../pedagogie/faisabilite-q1-q6-occitanie.md) |
| DEC-006 | 02/12 | Chantal / équipe (à confirmer) | Q5/Q6 : délais, simultanéité, capacités non calculables sans données SDIS | Déduire arrivée de première alerte ou simultanéité du même jour | Les horodatages et intervalles utiles manquent | Limite documentée | [faisabilité](../pedagogie/faisabilite-q1-q6-occitanie.md) |
| DEC-007 | 04/12 | Coordination ; contributions Chantal | Séparer contrôleurs/tests et preuves BDIFF réservées | Intégrer rapports et exports ensemble | Droits de diffusion et provenance non qualifiés | Périmètre proposé dans la note ; fusion à vérifier séparément | [qualification](../pilotage/qualification-pr31-pr47-2026-12-04.md) |
| DEC-008 | 08/12 | Maeva / coordination à arbitrer | BDIFF : bloquer redistribution des exports et annexes ; réserver agrégats | Diffuser sur seule foi de la licence catalogue | Conditions d'usage et TLS non résolus ; couverture inconnue | Avis Sources conservatoire ; ne pas lever sans preuve | [arbitrage](../sources/arbitrage-2026-12-08.md) |
| DEC-009 | 08/12 | Maeva | MDF : réutilisation sous conditions d'attribution ; alias date/Reference_time non qualifié | Présenter la convention de date comme certitude | Archive et documentation distinctes | Avis Sources ; simulation conditionnelle | [arbitrage](../sources/arbitrage-2026-12-08.md) |
| DEC-010 | 08/12 | Maeva / Ludovic (intégration) | Q3 : oracle météo minimal sans champs BDIFF | Diffuser oracle mixte et manifeste historique | Repli reproductible sans données incendies ; vérifier historique | Avis Sources ; intégration non attestée ici | [arbitrage](../sources/arbitrage-2026-12-08.md) |
| DEC-011 | 08/12 | Maeva | IGN : pilote Haute-Garonne, COG 2025 et orthophoto 2022 | Extrapoler un classement Q1 définitif ou une évolution annuelle | Surface de référence millésimée et périmètre limité | Autorisation sous conditions selon avis Sources | [arbitrage](../sources/arbitrage-2026-12-08.md) |
| DEC-012 | 08/12 | Steve / retour enseignant rapporté | Prioriser compréhension métier, glossaire et justification | Concentrer la clôture sur le code | Attente pédagogique exprimée ; échéance 11/12 | Orientation confirmée par coordination dans l'échange ; revue groupe à faire | [fiche métier](../pedagogie/comprehension-metier-sdis.md) |
| DEC-013 | 08/12 | Coordination assistée | Séparer danger anticipé, criticité, gravité et capacité de réponse | Seuil de surface arbitraire pour feu dangereux | Pas de score SDIS ni données d'enjeux et moyens qualifiées | Proposition à valider métier | [glossaire](../glossaire.md) |
| DEC-014 | 08/12 | Coordination assistée | MDF publique uniquement proxy pédagogique | Présenter un seuil 2/3/4 comme consigne SDIS | Météo-France distingue information publique et appui professionnel | Limite producteur documentée ; règle locale à valider | [Météo-France](https://meteofrance.com/actualites/la-meteo-des-forets-sinformer-sur-le-danger-de-feux) |
| DEC-015 | 08/12 | Coordination assistée | Distinguer zéro observé et inconnu ; préférer activé sans feu recensé à faux déclenchement | Imputer absence ou déclarer mobilisation inutile | Exhaustivité et efficacité de prévention non démontrées | Principe documenté ; application à vérifier | [complément qualité](../pedagogie/glossaire-qualite-territoire.md) |

### Revue à clôturer avant le 11 décembre

- Chantal et Maeva : contrôler les définitions et références, marquer documenté / convention / à confirmer ; vérifier le lexique local.
- Ludovic et Stéphane : contrôler la correspondance avec les mesures existantes, unités, grains, limites et données manquantes ; aucun chiffre nouveau sans preuve.
- Steve : réconcilier les PR et tickets restants, confirmer les dates/attributions et obtenir une relecture collective. Tenir à jour les statuts après preuve ; la présence d'une entrée n'équivaut pas à son approbation.
- Questions à un professionnel SDIS : critères de criticité, seuils et données réellement utilisés, définition des délais, disponibilité et dimensionnement des moyens, modalités de renfort et de surveillance.


## 8 décembre — rapprochement des travaux KPI et du candidat d'intégration

Revue documentaire de coordination assistée par ChatGPT ; les alternatives sont analytiques, non des votes attestés. Les PR ouvertes ne sont pas intégrées. 

| ID | Choix / réserve | Justification et alternative écartée | Statut | Preuve |
|---|---|---|---|---|
| DEC-016 | Q3 météo seul : périmètre démontrable sur candidats 001–018 | Recette indépendante 292 tests, rejeu/rollback ; ne pas extrapoler à Q2 ni à migration 020. | Rapport intégré, validation bornée | [#61](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/61) |
| DEC-017 | Candidat 020 nettoyé, sans reprendre ascendance #63 | Éviter diffusion des objets réservés ; recette/diffusion encore requis. | Candidat ouvert, aucun GO | [#68](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/68) |
| DEC-018 | O1 charge théorique, O2 garde-fou sécurité ; O3/O4 reportés | Ne pas confondre réduction des jours et économie réelle ; 50 % cible proposée, marge zéro point proposée. | Proposition non approuvée | [#69](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/69) |
| DEC-019 | Un KPI principal par Q, secondaires et garde-fous distincts | Éviter redondance ; Q6 déficit de ressources plutôt que seul pic de feux. | Candidat à revue | [#67](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/67) |
| DEC-020 | Attribution prospective : heures effectives, comparateur, cohorte commune | Rejeu météo ne prouve pas causalité ; bruit non estimable de façon robuste. | Protocole candidat | [#66](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/66) |
| DEC-021 | ROI à trois scénarios et coûts hypothétiques | Aucune économie SDIS démontrée ; garde-fou O2 bloque tout pilote réel. | Simulation pédagogique candidate | [#70](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/70), [#65](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/65) |
| DEC-022 | Rechercher SDACR/RO applicables en 2027 et conventions BDIFF par zone/période | Page publique ne prouve pas moyens disponibles ; rupture BDIFF 2023. | Revue documentaire ; validation locale ouverte | [SDACR](https://www.sdis31.fr/le-sdis-31/nos-documents-de-reference/le-schema-departemental-danalyse-et-de-couverture-des-risques-sdacr/), [BDIFF](https://bdiff.agriculture.gouv.fr/aide/definitions) |

### Réconciliation avec #54

Les sections historiques du journal candidat #54 (SHA 7a842b9) sont reprises ci-dessous sans changer leur statut daté, pour préserver les décisions antérieures. Les anciennes affirmations sont des instantanés ; les preuves ultérieures priment. #54 modifie aussi README, état, risques et roadmap : sa fusion devra préserver les ajouts métier de #71, sans écrasement du journal. Coordination requise ; pas de fermeture automatique.

## 27 novembre–4 décembre 2026 — consolidation des arbitrages de coordination

Responsable : Steve Landry NONO ; rédaction assistée par ChatGPT. Les entrées ci-dessous distinguent décisions de coordination, preuves Git et propositions ; elles ne certifient pas un vote collectif.

| Date | Objet | Décision et preuve | Statut / suite |
|---|---|---|---|
| 27/11 | Gouvernance IA | #26 fusionnée ; contexte partagé, branches par tâche, revue indépendante et contributions authentiques | En vigueur ; onboarding individuel à vérifier |
| 28/11 | Atelier KPI | #29 fusionnée vers branche historique ; #33 vers main, pièces atelier disponibles ; deux années sur cinq | Remise enseignant non confirmée ; #32 à réconcilier |
| 02/12 | Découpage #3 | #34 audit, #36 CI, #30 COG et #35 couche brute intégrées ; préserver #3 et exclure les collecteurs risqués | #37 ouvert ; lots atomiques |
| 02/12 | Convergence SQL | [Contrat #39](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/39#issuecomment-7356211417) : Stéphane chargeurs, Ludovic DDL, Chantal recette indépendante ; PostgreSQL 16 local ; identité extraction, couverture, transaction et réconciliation | Contrat de travail ; recette commune non clôturée |
| 02–04/12 | Sources BDIFF | ZIP hors main ; droits de redistribution et provenance TLS à confirmer ; pas de zéro hors couverture | #5 bloqué ; aucune promotion BDIFF |
| 03/12 | Consolidation pédagogique | #48 fusionnée ; matrice Q1–Q6 et limites | Référence documentaire, pas validation métier |
| 04/12 | Portes qualité | #41 fusionnée (1c59025) | Critères de recette intégrés |
| 04/12 | Référentiel départemental | #52 fusionnée (19dc982) après revue et preuve indépendante sur base neuve | Extension base existante non testée ; MDF-10 ouvert |
| 04/12 | Recette indépendante | #42 fusionnée (3bf1a7e) ; 9 646 faits MDF et 168 compteurs concordants rapportés ; COG échoue sur candidat | PASS partiel uniquement ; #40 ouvert |
| 04/12 | Séparation contrôles/preuves | #53 créée : sept blobs de Chantal identiques, sans rapports dérivés ni ZIP BDIFF ; revues #31/#47 publiées | CI 2/2 verte, revue indépendante attendue ; #31/#47 ouvertes |
| 04/12 | Lots L1/L5a | [Arbitrage #37](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/37#issuecomment-7405337749) : accord de principe #46 archives MDF sous attribution ; #51 V1 conceptuelle originale non approuvée | Brouillons, sortie et revue finale attendues |
| 04/12 | Dernier candidat DW | #44 d38dede : migration 018 et tests étendus, deux contrôles PostgreSQL en échec au relevé | NO GO sur ce SHA ; ne pas extrapoler les preuves 001–017 |
| 04/12 | Périmètre final | Priorité MDF/COG, Q3 conditionnel, Q1 pilote IGN, Q2/Q5/Q6 bloqués si prérequis absents | Proposition de pilotage ; aucune donnée fictive |

Le statut de cette consolidation reste soumis à revue indépendante. Les échéances internes sont des objectifs, pas des engagements de résultat. Aucun ticket métier n'est clôturé par ce document.

## 6 décembre 2026 — PIL-REV-02 / sprint final

| Objet | Constat et décision de coordination |
|---|---|
| Main | `828f68c7660e9f1799eb014f1f031ebf865c8ef6` : #53 intégré, sept blobs conservés, revues Maeva et Chantal favorables ; CI verte. |
| DW | Échec `d38dede` conservé comme historique ; #44 `9fb44c80ca8005c9e478a88e428ed10980d101fa` CI 4/4 verte, upgrade/concurrence sur fixtures et base dédiée ; recette réelle #50 non qualifiée. |
| MDF #52 | Revue Chantal #54 : rattrapage sur base jetable préchargée 2025–2026 ; pas de preuve sur base partagée. |
| Historique | #32 fermée sans fusion, trois blobs via #33 ; #55 réserve oracle #44 dérivé BDIFF, droits ou projection météo à qualifier. #3 reste ouverte. |
| Produit | #58 `15d5b1d` CI verte, recette V0.1.5 et contrat B1 réel non démontrés ; #56 candidate. GO développement isolé, NO GO fusion et KPI incendie. Extensions non bloquantes. |
| Sprint | Priorité pédagogique 9/11 décembre ; responsabilités individuelles conservées, renfort séparé si nécessaire, revue indépendante. Planning interne proposé, pas de validation collective présumée. |

Rédaction assistée par ChatGPT ; aucune clôture métier ni GO de livraison.

## 8 décembre 2026 — PIL-INTEG-02

| Objet | Décision et preuve |
|---|---|
| Historique #55 | Fusion `d374c8435cebf300798ced82046dcd64f874036b`, approbation Maeva et avis favorable Chantal, CI verte. Matrice seule, #3 ouverte. |
| Sources #59 | Fusion `a384f678f38d1487f19fa9b10ce5e8ceca82865b`, revue coordination et avis qualité #61 ; oracle météo seul 168 clés, attribution, manifeste et MDF-10. BDIFF et agrégats réservés. |
| Recette #61 | PASS G2/G3 sur 001–018 aux SHA figés ; preuves 292 tests, cinq artefacts, 9 646 faits, rejeu et rollback. Réserve de diffusion ciblée publiée avant fusion. |
| DW-ACCEL-02 | #62 additive 019 : intégrité des métadonnées, tests et remplacement oracle mixte ; requalification indépendante. Démonstration isolée, compte superutilisateur non sécurisé pour exposition. |
| Intégration DW | Ne pas rendre les anciens blobs réservés atteignables depuis main ; arbre final nettoyé avec parent main seul, contrôle du diff et des objets ; préserver attribution des auteurs et historique sur branches d'origine. |
| Livraison #60 | Procédure corrigée par Steve après revue Chantal : registre via migrate.sh sur base de démo, nouvelle répétition attendue. |

Rédaction assistée par ChatGPT ; aucun GO final. L'avis Chantal #53 était un commentaire favorable, non une approbation GitHub.


## 8 décembre 2026 — arbitrages de clôture et vitrine

| ID | Décision / limite | Alternative écartée | Justification | État et preuve |
|---|---|---|---|---|
| DEC-023 | Ouvrir PIL-INTEG-06 pour limiter les sorties BDIFF et contrôler l'export | Fusionner #68 sur seule CI verte | Réserves de diffusion et de sécurité SQL | Correctif candidat [#73](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/73), ticket [#72](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/72) ; aucune diffusion autorisée |
| DEC-024 | Refaire la vitrine, créditer les quatre enseignants retrouvés et privilégier le métier | Conserver le README de novembre et ses badges | Compréhension et traçabilité avant volume de code | Orientation de coordination ; [#75](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/75), revue en cours |
| DEC-025 | Qualifier chaque notion séparément de la disponibilité des données | Tout marquer à vérifier ou tout présenter comme approuvé | Les définitions sourcées et conventions explicites sont utiles même lorsque les mesures manquent | Référentiel enrichi par coordination dans #71 ; revue humaine attendue |
| DEC-026 | Distinguer activation météo, couverture des jours avec feu, surveillance sans feu et économie réelle | Assimiler une activation sans feu à une dépense inutile | Préserver le sens opérationnel, ne pas inventer d'efficacité ni de coûts | Convention pédagogique documentée ; Q2 bloqué, Q3 météo démontrable sous MDF-10 |

Origine : demandes de coordination du 8 décembre et revues des PR associées ; rédaction assistée par ChatGPT. Aucune approbation SDIS ou collective ajoutée. Les décisions DEC-024/025 concernent la présentation et la méthode documentaire.


## 9 décembre 2026 — PIL-ATTRIB-01 et consolidation KPI

- #67 fusion classique `8109d339` : cinq commits originaux de Ludovic conservés, approbations qualité et coordination.
- #66 fusion classique `692ab298` : plan d'attribution Chantal, approbations KPI et coordination.
- #56 fusion classique `c46b348` : pilote IGN Maeva, 586 communes, masque 2022/COG 2025, aucune validation Q1 incendie.
- #77 fusion classique `b4974b26` : questions et RACER dans kpi/, avis coordination, KPI et Sources.
- #76 synchronisée avec main ; #69 approfondie avec critères R1/R2 non assimilés à des objectifs métier indépendants ; aucune validation opérationnelle.
- #71 et #75 : réconciliation proposée des documents et de la vitrine, sans perte de journal historique. Les revues doivent porter sur les nouveaux SHA.

Coordination Steve, assistance ChatGPT. Aucun GO diffusion du candidat technique.
