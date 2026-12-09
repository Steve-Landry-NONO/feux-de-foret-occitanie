# PIL-CONTRIB-01 — Registre des contributions individuelles

Relevé GitHub du 8 décembre 2026, avant publication de ce registre. Coordination Steve Landry NONO, rédaction assistée par ChatGPT. Main observé : `a384f678f38d1487f19fa9b10ce5e8ceca82865b`. [Ticket #11](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/11).

## Méthode et limites

Inventaire des 36 PR renvoyées par GitHub (ouvertes et fermées), attribution de l'ouverture par compte, destination et HEAD exact. Les listes de commits des PR ont été consultées sur leur première page (100 maximum) : #3 et #44 atteignent cette limite ; aucun total exhaustif de commits distincts n'est établi. Les branches empilées #43/#49/#50 et #44/#62 ne doivent pas être additionnées. Un auteur Git, un compte de publication, un auteur métier et une validation humaine ne sont pas équivalents. Les bots et assistants ne sont pas des membres de l'équipe. Aucune note individuelle déduite des volumes. Le ticket #11 exige appropriation personnelle, commit authentique et revue ; ce dossier ne prouve pas à lui seul ces critères et ne clôt aucun ticket.

## Synthèse calculée

| Membre | Compte | PR | Fusionnées | Ouvertes | Fermées sans fusion |
|---|---|---:|---:|---:|---:|
| Steve Landry NONO | Steve-Landry-NONO | 11 | 5 | 5 | 1 |
| Stéphane DOMI | Killroy27 | 9 | 3 | 6 | 0 |
| Chantal CAMARA | chantalnabiah-lang | 8 | 5 | 3 | 0 |
| Maeva QUENUM | Maeva70 | 5 | 4 | 1 | 0 |
| Ludovic TUEKAM | ludovictuekam9-hue | 3 | 1 | 2 | 0 |
| Total | | 36 | 18 | 17 | 1 |

#29 fusionnée vers branche historique, pas main. #32 fermée sans fusion ; trois pièces reprises via #33.

## Contributions et preuves

| Membre | Contribution originale / métier | Reprises / limites | Preuves de revue ou vérification |
|---|---|---|---|
| Steve | Cadrage #1, gouvernance #26, publication KPI #33, coordination #54/#55/#60, assemblage #63, GEO #58 | #1 contient des analyses attribuées aux membres, non assimilées à la création personnelle de Steve. #53 reprend sept blobs qualité de Chantal ; #63 reprend DW/ETL, registre par chemin. #3 historique collectif et bot ; #32 identité Git non reliée à confirmer. | #55 approuvée Maeva, commentaire favorable Chantal ; #59 revue coordination ; #60 corrections après revue Chantal ; #63 registre contrôlé indépendamment. |
| Maeva | #27 qualification MDF/provenance BDIFF, #30 COG, #52 référentiel MDF, #56 IGN, #59 oracle météo et arbitrage | Oracle #59 calcul météo autonome, conditions de réutilisation et MDF-10 ; pas de Q2 réel. | #55 approbation ; #46 revue source sur a762e027 ; #59 contrôle indépendant Chantal et revue coordination. |
| Chantal | #2 spécification, #28 qualité MDF, #31/#47 contrôleurs, #41 contrats, #42 recette, #48 faisabilité, #61 preuves indépendantes | #53 intégration par Steve des sept blobs originaux ; #61 reste candidate, FAIL 019-05 et réserve diffusion documentaire. | Revues #54/#55/#60 ; recette #63 et anomalie #62 ; [preuve #63](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/63#issuecomment-7516656263). |
| Stéphane | #34 audit, #35 ingestion brute, #36 CI, #43 MDF, #49 staging COG, #50 chargeur COG, #45 inventaire | #46 archives historiques et attribution ; #51 reprise modèle V1 Ludovic ; PR empilées, pas de double comptage. | #50 revue technique Ludovic et recettes Chantal ; #46 revue Maeva ; CI commune à corriger. |
| Ludovic | #29 modèle/KPI, #44 étoile et migrations 001–018, #62 intégrité 019 et adaptation oracle | #29 vers historique, résultats bot distincts ; oracle météo source Maeva ; #62 FAIL indépendant 019-05, aucune fusion historique réservée. | #50 revue contrat SQL ; #54 demandes de correction ; CI SQL et recette Chantal sur SHA figés. |

## Registre exhaustif des PR au relevé

| PR | Compte auteur | État | Destination | HEAD exact | Objet |
|---|---|---|---|---|---|
| [#1](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/1) | Steve-Landry-NONO | Fusionnée | main | `999066f914078f99e4c6c92928860e8bd9d2c016` | docs : cadrage pédagogique et propositions pour l'exercice 1 |
| [#2](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/2) | chantalnabiah-lang | Fusionnée | main | `c7f66b9ca01d07045403316e6f60cb05da7a3f84` | docs : ajouter la spécification v1 du rendu du 17 novembre |
| [#3](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/3) | Steve-Landry-NONO | Ouverte | main | `51804267f2e44257da5da9050672d56b84b86705` | data & KPI : archives BDIFF/Météo-France, scénarios Q2–Q3 et dashboard SDIS 31 |
| [#26](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/26) | Steve-Landry-NONO | Fusionnée | main | `cf904849f3cf655fa1c350642351539cfd2db7b4` | [#25] Gouvernance : contexte IA partagé et démarrage de l’équipe |
| [#27](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/27) | Maeva70 | Fusionnée | main | `8e25a488318bcc50b6b4b71622327331c62f8343` | Documenter les contrôles des archives météo en Haute-Garonne |
| [#28](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/28) | chantalnabiah-lang | Fusionnée | main | `c046c91f42d1401082efe3f460436ecd2a6caf53` | Registre qualité v0 et contrôles automatisés des archives Météo des forêts |
| [#29](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/29) | ludovictuekam9-hue | Fusionnée | docs/notebooks-exploration-v0-2026-11-19 | `4eb95bf470031aabfdac76cf389acdc771e0878d` | docs(modele/kpi) : finaliser le modèle et justifier les cohortes |
| [#30](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/30) | Maeva70 | Fusionnée | main | `d7d734fc27b84db52a7d6369b0c0327940933aa5` | Qualifier le COG INSEE 2024–2025 pour l’Occitanie (#8) |
| [#31](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/31) | chantalnabiah-lang | Ouverte | main | `d08cff6f54308e2862a04b4591b2b6f6c7b3998a` | Qualité BDIFF : contrôles des archives 2024–2025 et préparation des jointures |
| [#32](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/32) | Steve-Landry-NONO | Fermée sans fusion | docs/notebooks-exploration-v0-2026-11-19 | `4f3a7c0a0b810cf4d6c6cacfd9b331b26e635c55` | Atelier KPI 1 · calcul reproductible et livrables HETIC (#9) |
| [#33](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/33) | Steve-Landry-NONO | Fusionnée | main | `f735a6952b06e010cc0cba60b7171fea1c0556da` | docs(UE KPI) : publier l’espace de lecture et les livrables Atelier 1 |
| [#34](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/34) | Killroy27 | Fusionnée | main | `05e801bc31fffa14ee0ecbbf3ece2d59b0a8ff2d` | docs(pipeline): auditer les scripts et workflows de la PR #3 (#12) |
| [#35](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/35) | Killroy27 | Fusionnée | main | `aedc478dfe8a1561333b88ceb64b262378f1bef5` | feat(pipeline): couche brute, journal de chargement et architecture d'ingestion (#15) |
| [#36](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/36) | Killroy27 | Fusionnée | main | `be31ab09065e084c0b03a4c1ec5c42a021031541` | ci(tests): fins de ligne stables et tests automatiques à chaque PR (#15) |
| [#41](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/41) | chantalnabiah-lang | Fusionnée | main | `c0b7c45ef76c60647c641d785a8e51c34e1e4c74` | docs(qualité): définir les portes de promotion et les contrats de jointure (#38) |
| [#42](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/42) | chantalnabiah-lang | Fusionnée | main | `863b4e8171dd2ec68fd16632c100e494e5f6b672` | docs(recette): préparer la matrice de qualification de bout en bout (#40) |
| [#43](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/43) | Killroy27 | Brouillon | main | `fa230c71dbcd56310ff7d5c478d9c73474d5274a` | feat(staging): normaliser les archives MDF et proposer le contrat de chargement PostgreSQL (#38) |
| [#44](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/44) | ludovictuekam9-hue | Brouillon | main | `a8ad241e2cdcf54463cd3780305ac11e375491fc` | db(entrepot) : socle PostgreSQL 16 et premiers faits physiques (#39) |
| [#45](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/45) | Killroy27 | Ouverte | main | `0470c21b213012a678b0de37f0361f3dab582f3d` | docs(pipeline): inventorier et classer les 71 fichiers de la PR #3 par lot (#37) |
| [#46](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/46) | Killroy27 | Brouillon | main | `14b8bab54f2cd0d47006bd917a525ecd1a4451c8` | data(mdf): reprendre les archives Météo des forêts 2024-2026 de la PR #3 (lot L1, #37) |
| [#47](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/47) | chantalnabiah-lang | Ouverte | main | `0e198e662ac62a98c4d241de057ab3359a74c9da` | Qualifier indépendamment le COG Occitanie et préparer la recette SCD2 (#8) |
| [#48](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/48) | chantalnabiah-lang | Fusionnée | main | `2edf830a436b3b17cbb88b85d2696ea937547c2f` | Consolider les livrables pédagogiques et la faisabilité Q1–Q6 (#13) |
| [#49](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/49) | Killroy27 | Brouillon | main | `b8b119cb75641e2d4b289ab28c3926acf050de0e` | feat(staging): normaliser le lot COG INSEE complet (#38) |
| [#50](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/50) | Killroy27 | Brouillon | main | `68afdd052d2e56a95f0dd063fce5088acd627adb` | feat(chargeur): charger le lot COG complet dans PostgreSQL (#38, #39) |
| [#51](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/51) | Killroy27 | Brouillon | main | `39d5ddc90a467db3013b5e5425022b842272816c` | docs(modelisation): reprendre le modèle décisionnel V1 de Ludovic (lot L5a, #37) |
| [#52](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/52) | Maeva70 | Fusionnée | main | `ff34e9176e005d51363b5a2ee5b9fb5207e0a266` | Fournir la preuve de validité des départements MDF 2024–2026 (#4) |
| [#53](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/53) | Steve-Landry-NONO | Fusionnée | main | `00ad60862a703a9180feae16d8f4bb45f2d1984d` | PIL-FINAL-01 — intégrer les contrôles qualité indépendamment des preuves BDIFF |
| [#54](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/54) | Steve-Landry-NONO | Ouverte | main | `7a842b9ad8cce5ebfd297ee286d765f0181dc6b7` | PIL-FINAL-01 — consolider le pilotage et les décisions du 4 décembre |
| [#55](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/55) | Steve-Landry-NONO | Fusionnée | main | `c0532418549daadd012b683feb2eaf89ade8985f` | PIL-FINAL-01 — réconcilier les PR historiques #3 et #32 |
| [#56](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/56) | Maeva70 | Ouverte | main | `6442c4376f5d7d6de84a8ec40d321e5aac137b00` | Qualifier l’exposition forestière IGN en Haute-Garonne et consolider les sources (#13) |
| [#58](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/58) | Steve-Landry-NONO | Brouillon | main | `15d5b1d62001ed8111996dd0526f55803f93e18d` | feat(geo): premier Geo Explorer Vigie Feux AI v0.1 (#57) |
| [#59](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/59) | Maeva70 | Fusionnée | main | `678cb97cb930a46623d5398fc394fc5dfd950b5d` | SRC-URGENT-01 · Arbitrage des sources et repli météo vérifié (#5) |
| [#60](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/60) | Steve-Landry-NONO | Brouillon | main | `4543d479a77ebdc79c03764b2e183d67ae291db3` | PIL-CLOSURE-03 — Dossier de livraison et démonstration (9–11 décembre) |
| [#61](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/61) | chantalnabiah-lang | Ouverte | main | `4a4e48a4ea47a1f481197dd17cc8fff568c66dec` | Documenter la recette indépendante MDF/COG QUA-ACCEL-01 (#40) |
| [#62](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/62) | ludovictuekam9-hue | Ouverte | feat/39-entrepot-postgresql | `5fe135e6e77460f7df02c80802a86b642b25abfe` | DW-ACCEL-02 — oracle Q3 MDF seul et protection des métadonnées PostgreSQL |
| [#63](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/63) | Steve-Landry-NONO | Brouillon | main | `8336021448b3664b6e23e3eaaa39597ff2bae04a` | PIL-INTEG-03 — Candidat technique nettoyé MDF/COG 001–019 |

## Appropriation personnelle — à confirmer par chaque membre

Chaque membre doit relire sa ligne, indiquer les travaux réellement réalisés ou vérifiés, expliquer un choix technique et une limite, référencer son commit et sa revue sous son propre compte, déclarer l'assistance IA et distinguer tests exécutés et preuves rapportées. Ne pas écrire ou committer une attestation à sa place. Steve consolide les retours sans réécrire les analyses historiques. Vérifier également les fiches individuelles du cadrage et les éventuels travaux Drive non représentés dans GitHub. Les identités Git non associées au compte (notamment #32) doivent être confirmées par le membre concerné.

| Membre | Appropriation à démontrer | Validation personnelle |
|---|---|---|
| Steve | Justifier le parentage propre, la sélection des blobs, les portes de livraison et les exclusions. | À confirmer |
| Maeva | Expliquer la provenance, l'attribution, le repli Q3 et MDF-10. | À confirmer |
| Chantal | Expliquer un test indépendant, le rollback, 019-05 et la portée des PASS. | À confirmer |
| Stéphane | Expliquer l'atomicité cinq artefacts, les attestations, le rejeu et les bases CI. | À confirmer |
| Ludovic | Expliquer les grains, SCD2 observation/validité, migrations et contraintes. | À confirmer |

Aucun GO de livraison, aucune validation personnelle présumée. Revue collective et mise à jour finale au gel requises.
