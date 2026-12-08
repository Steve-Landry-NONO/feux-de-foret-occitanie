# Prévenir et détecter les feux de forêt en Occitanie
### Aide à la décision pour le SDIS 31 — saison 2027

**État au 8 décembre 2026 : recette commune 001–018 réussie sur candidats ; qualification 019 et intégration restantes — livraison finale non qualifiée.**

> **Projet pédagogique HETIC — Mastère Data & IA, projet transversal à plusieurs modules (2026–2027).** Les références pédagogiques propres à chaque module sont conservées ; la liste des enseignants sera établie ultérieurement. Le commanditaire est celui du cas pédagogique, la **direction du SDIS 31 (Haute-Garonne)** ; il ne s'agit pas d'une mission opérationnelle mandatée par le SDIS.

## Espaces de travail et suivi

| Espace | Accès | Utilisation |
|---|---|---|
| **GitHub** | [Dépôt du projet](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie) · [Issues](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues) · [Pull requests](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pulls) | Code, documentation versionnée, tickets, revues et preuves de contribution |
| **Trello** | [Tableau de suivi HETIC UE01](https://trello.com/b/TqnYAupj/hetic-ue01-feux-de-for%C3%AAt-pilotage-%C3%A9quipe) | Répartition des tâches, jalons, blocages et avancement |
| **Google Drive du groupe** | [Dossier collaboratif MD5](https://drive.google.com/drive/folders/1SLx__GbAFq-2ZqFKY0MmccqqbGxK6tnG?usp=sharing) | Documents partagés, supports et éventuels fichiers de travail |

**Convention :** chaque carte technique Trello référence son Issue GitHub ; chaque PR référence l'Issue correspondante. Le dépôt reste la source de vérité pour le code et les livrables versionnés. Ne pas confondre le Drive pédagogique et le Drive collectif.

## Démarrage avec un assistant IA

Lire [AGENTS.md](AGENTS.md), le [guide de contribution](CONTRIBUTING.md), le [contexte projet](docs/pilotage/CONTEXTE.md), l’[état daté](docs/pilotage/PROJECT_STATUS.md), la [roadmap](docs/pilotage/ROADMAP.md) et les [prompts de démarrage](docs/accompagnement/README.md). Les tickets et PR en direct priment sur les instantanés. Onboarding : #19–#24.

## État et accès rapides — 8 décembre 2026

Le [statut daté](docs/pilotage/PROJECT_STATUS.md) distingue main, les branches candidates et les preuves. Consulter la [roadmap](docs/pilotage/ROADMAP.md), le [journal des décisions](docs/decisions/journal.md) et les [risques](docs/pilotage/RISQUES.md). Les PR et CI en direct priment sur cet instantané.

| Domaine | Disponible / limite |
|---|---|
| COG INSEE | [Lot 2024–2025](datasets/public/insee_cog_2025/manifest.json) intégré (#30) ; 4 453 / 4 446 communes, 26 relations. Observation annuelle ≠ validité juridique à date. |
| MDF | [Référentiel départemental](datasets/public/validite_departements_mdf/preuves.json) intégré (#52) ; archives brutes encore candidates (#46). [Catalogue Météo-France](https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets), Licence Ouverte 2.0 au catalogue, attribution documentée dans #46, libellé et intégration à finaliser. [Arbitrage Sources #59](docs/sources/arbitrage-2026-12-08.md). MDF-10 (date / Reference_time) non confirmé. |
| BDIFF | [Revue de provenance](docs/sources/revue-provenance-bdiff.md) ; archives historiques hors main, redistribution et agrégats réservés selon #59, TLS initial et droits exacts non résolus (#5). Aucun zéro imputé sans couverture. |
| IGN / SDIS | Pilote forestier #56 candidat (586 communes) ; données opérationnelles non qualifiées ; voir [faisabilité Q1–Q6](docs/pedagogie/faisabilite-q1-q6-occitanie.md). |
| Pipeline | [Couche brute](docs/pipeline/architecture-ingestion.md) intégrée (#35), staging et chargeurs candidats #43/#49/#50. |
| Entrepôt | PostgreSQL 16 candidat #44 ; CI 4/4 verte sur `9fb44c8` (001–018, upgrade et concurrence) ; recette commune 001–018 réussie sur les candidats #44/#50/#46 selon #61 ; #62 propose 019 pour l’intégrité des métadonnées, recette ciblée en cours. Pas encore intégré à main. |
| Recette | [Matrice indépendante](docs/qualite/matrice-recette-qua-final-01.md), [reprise MDF](docs/qualite/recette-mdf-referentiel-52.md) intégrées (#42). |

La recette indépendante documentée sur base neuve jetable rapporte 9 646 faits MDF, zéro insertion au rejeu, 168 compteurs historiques Q3 concordants et 252 combinaisons sans couverture BDIFF (indicateurs liés aux feux NULL). Cette preuve isolée est désormais complétée par la [recette commune indépendante #61](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/61) sur #44 `a8ad241`, #50 `68afdd0`, #46 `a762e02` : 292 tests, cinq artefacts COG, deux attestations, huit journaux, 9 646 faits, rejeu et rollback. Le rapport est candidat, une réserve de diffusion documentaire reste à lever. Les migrations 019 et le candidat intégré ne sont pas encore qualifiés. [Oracle météo #59](docs/sources/preuves/oracle-q3-meteo-2024-2025.csv) : 168 clés historiques, MDF-10 ouvert ; Q2 réel reste bloqué. [Réconciliation #55](docs/pilotage/reconciliation-pr3-pr32-2026-12-04.md) intégrée ; #3 reste ouverte. [Dossier de livraison #60](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/60) corrigé, répétition à confirmer.

## Exécuter ce qui est disponible

Depuis un clone du dépôt, à la racine :

```bash
python -m unittest discover -s tests -v
python scripts/ingerer_brut.py --help
python scripts/controler_qualite_mdf.py --help
```

Le contrôle unitaire est exécuté par la CI Ubuntu/Windows. Les scripts de lecture SQL de recette dans `scripts/recette/` nécessitent une base déjà migrée et alimentée selon les contrats candidats ; ils ne constituent pas une installation autonome de l'entrepôt depuis main. Ne pas importer les archives BDIFF non autorisées ni réactiver les anciens collecteurs. Voir les [contrats qualité](docs/qualite/contrats-pipeline-complement-recette.md).

## Livrables par unité d'enseignement

- **[Définition de KPI — espace enseignant](modules/definition-de-kpi/README.md)** : [Atelier 1 — dossier et pièces](modules/definition-de-kpi/atelier-01/README.md), PDF, notebook exécuté et rapport de validation. Deux années 2024–2025 exploitables sur cinq demandées ; envoi au professeur non confirmé.
- **Historique du 19 novembre :** [dossier de travail A–F](docs/kpi/atelier-01-2026-11-19.md) · [supports et versions initiales sur Drive](https://drive.google.com/drive/folders/1iMk2890zeldg9ekIcnssBmdgeEZ9YF-J). Le document historique ne remplace pas le rendu calculé.
- **Dépendances techniques :** [PR n° 32](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/32) (fermée sans fusion ; trois blobs intégrés via #33) et [PR n° 3](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/3) (sources et pipeline, non fusionnée). Le notebook présent dans l'espace enseignant n'est pas reproductible de bout en bout sur main seul ; les dépendances historiques et les droits des données restent à réconcilier.

## Entrepôt décisionnel — convergence PostgreSQL / Staging

La [PR #44](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/44) porte le socle PostgreSQL 16 et son alignement avec les chargeurs MDF/COG. Elle reste **ouverte et en brouillon** jusqu'à la qualification de la correction 019 (#62) et l'intégration nettoyée ; aucun KPI Q2 définitif ni aucune fusion prématurée. Les liens techniques ci-dessous conservent le socle historique 018 de Ludovic.

Livrables candidats #44 (liens figés, non intégrés à main) :
- [Guide PostgreSQL, migrations, tests et démonstration](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/9fb44c80ca8005c9e478a88e428ed10980d101fa/docs/entrepot/README.md)
- [Schéma physique final](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/9fb44c80ca8005c9e478a88e428ed10980d101fa/docs/entrepot/schema-physique-final.md)
- [Schéma en étoile exportable (Mermaid)](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/9fb44c80ca8005c9e478a88e428ed10980d101fa/docs/entrepot/schema-etoile.md)
- [Dictionnaire physique et grains](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/9fb44c80ca8005c9e478a88e428ed10980d101fa/docs/entrepot/dictionnaire-v0.md)
- [Contrat SQL commun Staging / DW](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/9fb44c80ca8005c9e478a88e428ed10980d101fa/docs/entrepot/contrat-staging.md)
- [Schéma conceptuel final](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/9fb44c80ca8005c9e478a88e428ed10980d101fa/docs/modelisation/schema-conceptuel-final.md)
- [Illustration SCD2 — Conques-en-Rouergue](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/9fb44c80ca8005c9e478a88e428ed10980d101fa/docs/entrepot/exemple-scd2-conques.md)
- [Définitions et dénominateurs Q2/Q3](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/9fb44c80ca8005c9e478a88e428ed10980d101fa/docs/kpi/definitions-q2-q3.md)
- [Qualification Q3 2024–2026](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/9fb44c80ca8005c9e478a88e428ed10980d101fa/docs/resultats/qualification-q3-2024-2026.md)

**Responsabilités :** Stéphane conserve les chargeurs Python et les manifestes ; Ludovic conserve les migrations, contraintes, dimensions, faits et vues. Le mapping MDF transporte désormais `source_year` et `source_row_number` dans le contrat de la PR #43 ; le test conjoint sur la même base que COG a réussi sur les SHA de #61 (001–018) ; requalification 019 nécessaire.

**Réserve territoriale :** #52 confirme les 13 codes REG=76. Ses bornes JSON sont des fenêtres techniques MDF et ne doivent pas être interprétées comme dates de création/suppression ou validité juridique générale. Les dates d'effet communales sont renseignées seulement si les mouvements INSEE et les preuves les justifient.

**Qualification DW-FINAL-02 :** la migration 018 scelle les identités OLD/NEW lors d'un UPDATE et restreint l'exception SCD2 ; des tests à deux connexions et d'upgrade 014→018 sont intégrés à la CI. Le chargeur COG #50 a qualifié les cinq artefacts et le chemin `DEJA_APPLIQUE` sur 001–018 selon #61. La migration 019 de #62 vise le scellement des métadonnées ; vérifier les transitions légitimes et le rejeu avant intégration. Q3 météo dispose de 168 clés historiques concordantes (2024–2025) et 84 clés 2026 présentes ; Q2 reste NULL sans couverture BDIFF complète.

## Vigie Feux AI — démonstrateur candidat

[PR #58](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/58), brouillon `15d5b1d`, socle Geo Explorer V0.1.5 : CI frontend et historique verte, recette navigateur restante. Forest Intelligence : adaptateur local B1 publié, exécution réelle et interface à qualifier ; source IGN candidate #56 `6442c43` (masque 2022, COG 2025). Aucun KPI incendie, aucune assimilation exposition/risque. Extensions relief, vent, satellite, Decision Center, Scenario Lab et AI Copilot non bloquantes pour les jalons pédagogiques. Aucun changement DW/chargeurs ; intégration ultérieure en lecture seule sur vues qualifiées. Voir [vision produit candidate](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/15d5b1d62001ed8111996dd0526f55803f93e18d/docs/produit/VISION_PRODUIT.md).

## Notre mission

La Haute-Garonne prépare la saison des feux de forêt 2027 avec un risque d'activité comparable ou supérieur à 2026. Le SDIS ne peut pas renforcer toutes les patrouilles partout, tout l'été. Il doit répondre à deux décisions :

1. **Où concentrer les moyens humains et financiers** pour prévenir et détecter les départs de feu ?
2. **À quel niveau de la Météo des forêts** déclencher une surveillance renforcée, compte tenu des journées avec et sans départ de feu ?

Notre approche complète ce cadrage par la **capacité réelle de réponse** : délais d'intervention, composition et disponibilité des équipes, engins, équipements et scénarios de départs simultanés. Les résultats devront être confrontés aux autres départements d'Occitanie et aux données nationales, lorsque les sources le permettent.

**Objectif :** transformer une commande opérationnelle en questions mesurables, données traçables, indicateurs explicables et recommandations argumentées. **Nous ne prétendons pas prédire individuellement chaque incendie.**

## Équipe et responsabilités — VALIDÉES

| Membre | Rôle confirmé | Responsabilités principales |
|---|---|---|
| **Steve Landry NONO** | Coordination / chef de projet | Planning, GitHub, tickets, points d'avancement, journal des décisions, cohérence des livrables |
| **Maeva QUENUM** | Référente sources | Recherche des producteurs, fiches d'identité, inventaire et matrice questions × sources |
| **Chantal CAMARA** | Référente qualité et conformité | Glossaire, définitions, contrôles qualité, licences, données personnelles et traçabilité |
| **Stéphane DOMI** | Référent pipelines | Collecte, ingestion, transformations, reproductibilité, tests et historisation |
| **Ludovic TUEKAM** | Référent modèle décisionnel | Modélisation, indicateurs, scénarios de seuil et restitution analytique |

**Règle d'équipe :** les rôles structurent la responsabilité, mais **les analyses, les revues et la qualité finale sont collectives**. Chaque étudiant contribue sous son propre compte GitHub.

## Questions décisionnelles — VALIDÉES POUR LE CADRAGE

| ID | Question | Décision visée |
|---|---|---|
| **Q1** | Quels secteurs présentent la plus forte fréquence de départs de feu, rapportée à l'exposition forestière ? | Prioriser les territoires |
| **Q2** | Quelle part des journées avec départ de feu serait couverte par chaque seuil de la Météo des forêts ? | Choisir le seuil d'activation |
| **Q3** | Combien de journées de surveillance renforcée chaque seuil imposerait-il ? | Arbitrer la mobilisation et le budget |
| **Q4** | Les résultats sont-ils stables dans le temps et comparables à ceux d'Occitanie et de France ? | Adapter ou généraliser la règle |
| **Q5** | Où les délais et capacités de première intervention sont-ils insuffisants ? | Prépositionner et renforcer les équipes |
| **Q6** | Quels effectifs, compétences et engins faut-il pour couvrir plusieurs départs simultanés ? | Dimensionner les renforts et le matériel |

Les questions sont **validées comme périmètre analytique**. Leur faisabilité, les seuils chiffrés et les recommandations dépendront des données réellement accessibles. Voir [l'argumentaire collectif](docs/collectif/questions-retenues-proposition.md).

## Méthode

```text
Commande du SDIS 31
       ↓
Décisions à éclairer (territoires, seuil, moyens)
       ↓
Questions analytiques Q1 à Q6
       ↓
Définitions et données idéales (grain, période, fraîcheur, géographie)
       ↓
Inventaire et fiches des sources réellement examinées
       ↓
Contrôles qualité, rapprochements et historisation
       ↓
Modèle décisionnel, indicateurs et scénarios
       ↓
Recommandations argumentées et limites
```

### Principes de rigueur
- **Danger météorologique ≠ départ de feu observé** : l'indice ne garantit ni l'occurrence ni l'absence d'un incendie.
- **Surveillance sans feu ≠ dépense inutile** : elle peut répondre à un risque réel.
- **Intervention ≠ événement incendie** : vérifier les identifiants, doublons et définitions.
- **Disponibilité supposée ≠ disponibilité prouvée** : les données opérationnelles SDIS peuvent être internes.
- **Comparaison territoriale** : vérifier les périodes, les grains, les référentiels et les dénominateurs (notamment la surface forestière).
- **Coût estimé ≠ coût constaté** : documenter les hypothèses de simulation.

## Structure du dépôt

- `docs/` : cadrage, sources, qualité, pipeline, pédagogie, décisions et pilotage.
- `datasets/public/insee_cog_2025/` et `datasets/public/validite_departements_mdf/` : référentiels intégrés et manifestes.
- `scripts/`, `tests/` : couche brute, contrôles et outils de recette.
- `modules/definition-de-kpi/` : pièces de l'atelier KPI.
- `.github/` : CI et modèles de contribution.

Les analyses initiales, la [spécification V1](docs/specification/specification-v1-2026-11-17.md), le [glossaire](docs/glossaire.md) et l'[inventaire](docs/sources/inventaire.md) restent des documents de cadrage historiques ; leur actualisation détaillée est distincte de cette consolidation. Les cinq membres ont des contributions GitHub identifiées ; cela ne prouve pas l'appropriation personnelle de chaque analyse initiale ni la remise effective aux enseignants (#11).

## Jalons pédagogiques

| Date | Attendu |
|---|---|
| **16/11/2026** | Analyses individuelles, fiches et inventaire des sources, glossaire initial (8 termes minimum), matrice initiale |
| **17/11/2026** | Spécification v1 en FOAD |
| **18/11/2026** | Remise de la spécification |
| **09/12/2026** | Entrepôt en étoile historisé et testé |
| **11/12/2026** | Entrepôt final et soutenance |

Ces dates sont les **échéances pédagogiques**, et non des preuves que chaque livrable est terminé.

## Contribuer

1. Accepter l'invitation GitHub et cloner le dépôt : `git clone https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie.git`.
2. Créer une branche par tâche : `git checkout -b docs/analyse-prenom`.
3. Modifier ses fichiers, citer ses sources et signaler ce qui reste à vérifier.
4. Commiter **depuis son propre compte**, avec un message explicite **en français** (ex. `docs(analyse): compléter mon analyse et justifier les données`).
5. Ouvrir une pull request, faire relire, puis fusionner après vérification.

**Convention de validation :** *validé pour le cadrage* signifie que le groupe a retenu un rôle, une question ou une structure de travail ; cela **ne signifie pas** que les données, les chiffres, les sources ou les contributions personnelles sont vérifiés. Les changements importants sont consignés dans le [journal des décisions](docs/decisions/journal.md).

## Références pédagogiques

- Marine PROST, **Exercice 1 — De la commande aux données — Occitanie**.
- **Template analyse de la commande**.
- **Exercice 2 — Fiche d'identité des sources**.
- **Le glossaire du projet**.
- Support de cours **UE01.A — C1 : Du besoin décisionnel à la cartographie des sources**.

---

*Projet étudiant — résultats techniques partiels documentés, intégration et validation finale en cours.*

## Entrepôt décisionnel — convergence DW-ACCEL-02 (08/12/2026)

Candidats figés de la recette indépendante QUA-ACCEL-01 (#61) : #44 `a8ad241`, #50 `68afdd0`, archives #46 `a762e027`. Chantal rapporte 292 tests réussis sur deux bases PostgreSQL 16.16 jetables, cinq artefacts COG réconciliés, 9 646 faits MDF, rejeu sans écriture et rollback/reprise sans publication partielle. Cette preuve qualifie ces SHA, pas les commits additionnels de DW-ACCEL-02.

- [Modèle physique PostgreSQL](docs/entrepot/schema-physique-final.md) · [Dictionnaire](docs/entrepot/dictionnaire-v0.md) · [Contrat staging](docs/entrepot/contrat-staging.md) · [Schéma en étoile](docs/entrepot/schema-etoile.md) · [Définitions Q2/Q3](docs/kpi/definitions-q2-q3.md) · [Démo SQL](scripts/db/demo-soutenance.sql).
- Le nouvel oracle Q3 est strictement météo MDF : 168 clés 2024–2025, six colonnes, aucune colonne ni agrégation BDIFF. Les 84 clés 2026 restent une extension sans oracle historique. Q2 et les ventilations feu restent NULL hors couverture BDIFF qualifiée.
- La migration additive 019 protège les transitions de journaux/lots et rend les métadonnées d'extraction immuables. **Limite de sécurité :** le compte `feux_app` de l'exemple Docker est le compte d'initialisation PostgreSQL (superutilisateur) ; une frontière de permissions avec rôle runtime non-superutilisateur distinct reste à configurer avant toute exposition. Les triggers ne constituent pas une barrière contre le propriétaire/superutilisateur.
- La branche historique #44 contient dans son ascendance l'ancien blob oracle mixte réservé. Pour ne pas le rendre atteignable depuis `main`, toute intégration finale devra être préparée par un commit de squash à partir de l'arbre final nettoyé, après contrôle du diff et des objets ; aucun merge commit de l'ancienne branche n'est autorisé.

**Statut :** candidat DW-ACCEL-02 au SHA `8d6e4fd1e0a0dc61c7ef85837a33258fb8e1763d` : CI unitaires Ubuntu/Windows et PostgreSQL 16 vertes (runs `48049376519` et `48049376572`). Revue ciblée Chantal encore attendue ; aucune fusion, aucun GO de livraison.


### Checkpoint de convergence du candidat #63 — 8 décembre

Le candidat `043a61cd3955f5bc93684b56ea640cc312411452` a passé les tests unitaires et SQL PostgreSQL ; CI Chargeurs en échec sur un test de concurrence ignoré faute de DATABASE_URL. Chantal rapporte 296 tests sans omission avec base de concurrence dédiée migrée, chargement réel MDF/COG, rejeu aux 14 empreintes stables, 168 concordances Q3 et démonstration via migrate.sh. G3 reste FAIL (019-05 : premier FAILED avec code vide accepté). [Recette indépendante](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/63#issuecomment-7516656263). #61 `4a4e48a` contient QUA-ACCEL-02, réserve documentaire de diffusion encore ouverte ; #46 `14b8bab5` corrige le libellé, archives et manifeste inchangés. #60 `4543d479` précise les trois bases. Les correctifs SQL/CI des auteurs sont attendus. Aucun GO final ni exposition de base privilégiée.


## Checkpoint PIL-INTEG-05 — 8 décembre

#61 intégrée par squash dans main `9ecdc1496ca4f8c5cf6f2ad10d9b8529e2eb07ca` ; correction 020 #62 `f1d8d1d54ff4d585162e2d4395fabee4efa855b8` et CI concurrence #50 `0910a84c2a1b2e5556c424cf6a03ac7f52a6f83f` reprises. Ancien #63 non promouvable : référence BDIFF codée en dur signalée par Maeva. Nouveau parent unique main, recette BDIFF privée obligatoire (non exécutée), Q2 bloqué. Les preuves 019 restent historiques ; recette indépendante 020, CI commune, revue diffusion et rôle runtime restent ouverts. KPI #65–67 en parallèle, hors ce candidat.
