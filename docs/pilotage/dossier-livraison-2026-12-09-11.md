# Dossier de livraison — jalons des 9 et 11 décembre 2026

**Version candidate du 8 décembre — coordination Steve Landry NONO, rédaction assistée par ChatGPT.** Ce dossier est un guide de préparation, pas un procès-verbal de recette ni une preuve de remise. Projet pédagogique HETIC, cas SDIS 31, saison 2027 ; aucun mandat opérationnel.

## 1. Références et état de départ

Main : `828f68c7660e9f1799eb014f1f031ebf865c8ef6`. Les SHA suivants sont des points de contrôle, à actualiser avant gel.

| Lot | SHA | Preuve / réserve |
|---|---|---|
| #54 pilotage | df5da5b29e7c43583600699673bbc0611f195ca9 | [CI](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47706066843), avis favorable Chantal ; coordination avec Ludovic |
| #55 historique | c0532418549daadd012b683feb2eaf89ade8985f | [CI](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47706112914), avis favorable Chantal et approbation Maeva |
| #44 DW | a8ad241e2cdcf54463cd3780305ac11e375491fc | 001–018, recette indépendante #61 |
| #62 DW-ACCEL-02 | 5fe135e6e77460f7df02c80802a86b642b25abfe | migration 019 et oracle météo ; CI PostgreSQL sur SHA fonctionnel 8d6e4fd, recette indépendante 019 attendue |
| #50 ETL | 68afdd052d2e56a95f0dd063fce5088acd627adb | [CI PostgreSQL](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/48040462928) et [unitaires](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/48040462605) verts, recette indépendante #61 réussie avec 001–018 |
| #46 MDF | a762e0276ad8d88fdc0c63294f434957aa62be4e | avis Sources favorable sous conditions, libellé de statut à corriger |
| #59 Sources | 678cb97cb930a46623d5398fc394fc5dfd950b5d | oracle météo seul, 168 clés, avis qualité favorable ; intégration à arbitrer |
| #61 Qualité | c6513681eedeac2c0abf5629086445aa5c135be8 | recette indépendante 001–018, 292 tests, R-C07 ouvert |
| #56 IGN | 6442c4376f5d7d6de84a8ec40d321e5aac137b00 | candidat forestier |
| #58 Vigie Feux AI | 15d5b1d62001ed8111996dd0526f55803f93e18d | brouillon facultatif |

Le workflow #50 récupère les migrations #44 9fb44c8 et, en l'absence des archives dans la branche testée, les archives #46 **43ddf50**, pas le nouveau HEAD a762e027. Il exécute la suite Python/PostgreSQL sans tests ignorés puis le chargement complet et le rejeu sur une base dédiée. Les deux étapes sont vertes. Le commit rapporte 292 tests locaux et huit journaux réconciliés ; la coordination n'a pas réexécuté ces tests ni inspecté les logs détaillés. Vérifier les empreintes des archives et le candidat final. Ne pas confondre succès CI auteur et validation indépendante.

## Actualisation du 8 décembre — preuve indépendante et limites

La [recette #61](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/61) rapporte deux bases PostgreSQL 16.16 jetables, 292 tests réussis sans omission, cinq artefacts COG, deux attestations, huit journaux, 9 646 faits MDF, rejeu sans écriture, rollback et reprise. SHA testés : D=a8ad241, E=68afdd0, F=a762e02, M=828f68c, R=ff34e91. Les 168 clés Q3 concordent aussi avec le nouvel oracle météo seul #59 ; 84 clés 2026 sans oracle. Q2 réel reste bloqué et MDF-10 ouvert. Le test de la procédure initiale #60 a échoué faute de registre infra.schema_migrations ; Chantal a réussi la voie avec migrate.sh. La procédure ci-dessous corrige ce défaut mais sa nouvelle version reste à relire et répéter. La migration 019 #62 traite une anomalie de mutation des métadonnées découverte après la recette 018 ; ne pas reporter automatiquement le PASS sur 019. Pas de sécurité contre un superutilisateur ; démonstration isolée sans exposition réseau.

## Complément de recette du 8 décembre — candidat intégré #63

[Recette indépendante #63](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/63#issuecomment-7516656263), SHA `043a61cd3955f5bc93684b56ea640cc312411452` : chargement réel MDF/COG, 9 646 faits, rejeu aux 14 empreintes inchangées, Q3 météo 168 concordances et 84 clés 2026 sans oracle. La démonstration SQL sur une base préparée par migrate.sh a réussi, registre 19 migrations et empreintes conformes, contrôles avant/après identiques. Chantal confirme la levée du défaut initial de procédure #60 dans sa revue du SHA `dfb53b43`. La CI chargeurs du candidat échoue toutefois sur un test de concurrence ignoré ; la correction de configuration est validée localement par Chantal, pas encore publiée au relevé. [QUA-ACCEL-02 #61](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/61) au SHA `4a4e48a4ea47a1f481197dd17cc8fff568c66dec` rapporte en outre l'échec 019-05 : premier journal FAILED avec code vide accepté, second refusé. G3 FAIL sur ce candidat, G2 PASS et Q3 météo PASS sous MDF-10. Rôle runtime non-superutilisateur non qualifié ; démonstration isolée seulement. La répétition collective et la remise restent ouvertes. Les preuves 018 ci-dessus restent historiques ; les prochaines corrections exigent requalification sur leurs SHA exacts.

## 2. Jalon du 9 décembre — étoile historisée et testée

| Pièce | Référent | Preuve à joindre |
|---|---|---|
| Schéma conceptuel, étoile, grains et dictionnaire | Ludovic | #44 : docs/modelisation/schema-conceptuel-final.md, docs/entrepot/schema-etoile.md, dictionnaire-v0.md, schema-physique-final.md |
| Historisation SCD2 | Ludovic | migrations 011/018, exemple Conques, distinction observation et validité juridique |
| Pipeline Raw → staging → DW | Stéphane | #35/#43/#49/#50, contrat, manifestes, script recette |
| Sources et droits | Maeva | inventaire, #30/#52/#46, verdict MDF-10, BDIFF et oracle |
| Tests et intégrité | Chantal | #40, résultats réels, fixtures, rejeu, rollback, CI SHA exact |
| Coordination et traçabilité | Steve | #54/#55, preuves individuelles #11, version figée et accès |

Avant remise : confirmer la consigne exacte auprès des enseignants, les formats, le canal et l'heure ; conserver accusé de remise. Aucune heure officielle ni remise présumée.

## 3. Procédure de répétition technique

Sur un clone du candidat intégré validé (pas main tant que les lots ne sont pas intégrés), PostgreSQL 16 jetable, Python 3.12 et psycopg2-binary 2.9.11. Ne pas utiliser une base partagée, ni imprimer de secrets. Vérifier que les fichiers attendus sont présents avant exécution. Pour le candidat actuel, suivre le workflow #50 qui récupère les dépendances figées ; ne pas exécuter les commandes ci-dessous sur main seul.

1. Relever git rev-parse HEAD, SHA des dépendances, versions, manifestes et état git.
2. Réserver des bases jetables distinctes pour les tests SQL, upgrade et concurrence, conformément aux scripts du candidat DW. Définir FEUX_TEST_DATABASE_URL et FEUX_MIGRATIONS_DIR pour les tests du chargeur. L'application directe des fichiers avec psql utilisée par le workflow #50 est valable pour cette recette, mais ne crée pas le registre nécessaire à la démonstration. Ne pas utiliser cette voie pour préparer la base de démo.
3. Avant la découverte des tests, préparer une base de concurrence PostgreSQL 16 jetable **distincte de la base des chargeurs et de la base de démonstration**, et lui appliquer toutes les migrations du candidat avec arrêt sur erreur. Fournir son URL locale via `DATABASE_URL` pour le test multi-connexion ; conserver `FEUX_TEST_DATABASE_URL` pour les tests des chargeurs et `FEUX_MIGRATIONS_DIR` vers les migrations du candidat. Exécuter `python -m unittest discover -s tests -v` avec ces trois variables. Aucun test ignoré : sur #63 `043a61cd`, Chantal rapporte 295 tests réussis et un ignoré sans DATABASE_URL, puis 296/296 sans omission avec la base dédiée migrée. Recharger ensuite la configuration de la base de démonstration à l'étape 4. Ne jamais utiliser une base partagée.
4. Créer une **autre base PostgreSQL jetable vide dédiée à la démonstration**. Depuis la racine du clone du candidat intégré, copier `.env.example` vers `.env` uniquement si `.env` n'existe pas ; renseigner localement DATABASE_URL vers cette base (aucun secret dans Git). Vérifier que la destination est bien jetable. Exécuter `bash scripts/db/migrate.sh` : ce script lit `.env`, crée `infra.schema_migrations`, applique les migrations et enregistre leurs checksums. Charger cette même configuration dans le shell (`set -a; source ./.env; set +a`), puis vérifier `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -c 'SELECT version, checksum FROM infra.schema_migrations ORDER BY version;'`. Attendre 18 migrations pour le candidat historique #61 ou 19 pour le candidat #62 après qualification ; comparer les versions et empreintes aux fichiers du SHA testé. Lancer ensuite `python scripts/recette/chargement_complet.py --mdf datasets/public/meteo_des_forets --travail CHEMIN_VIDE` avec ce même DATABASE_URL (adapter dossier archives autorisé si externe).
5. Attendus si entrées identiques : 9646 faits MDF, 4453 communes 2024, 4446 communes 2025, 26 mouvements, 2 attestations, 1 lot APPLIED, 8 journaux RECONCILED (5 COG + 3 MDF), 3 références MDF, rejeu sans écriture. Vérifier également les effectifs source des attestations, les empreintes, les tests négatifs et le périmètre des scénarios.
6. Sur cette même base de démonstration préparée par migrate.sh, vérifier le registre et exécuter `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f scripts/db/demo-soutenance.sql` après contrôle de son caractère lecture seule sur le SHA final. Comparer les observations avant/après. Utiliser uniquement l'oracle météo autorisé #59 (CSV et manifeste), 168 clés historiques et 84 clés 2026 sans oracle. Q2 et ventilation feu NULL hors couverture. Le chemin avec registre a réussi dans #61 ; la répétition de cette procédure révisée reste à effectuer.
7. Le rapport indépendant #61 fournit R-C01–08 sur 001–018 ; R-C07 reste ouvert. Rejouer les contrôles affectés sur 001–019 et le candidat intégré final, ainsi que la procédure corrigée. Conserver SHA, commandes, attendu, observé, preuve, statut et impact.

Référence protocole : https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/40#issuecomment-7514015803.

## 4. Soutenance du 11 décembre — trame proposée, durée à confirmer

| Séquence | Intervenant proposé | Support / message |
|---|---|---|
| 1. Commande et décisions | Steve | SDIS 31, ressources et seuils météo, Q1–Q6 |
| 2. Sources | Maeva | provenance, millésimes, droits, couvertures |
| 3. Pipeline | Stéphane | Raw, staging, cinq artefacts, rejeu |
| 4. Entrepôt | Ludovic | étoile, grains, clés, SCD2, intégrité |
| 5. Qualité | Chantal | portes, tests réels et synthétiques, réserves |
| 6. Démonstration | Stéphane/Ludovic/Chantal | chargement, journaux, rejeu, lecture SQL |
| 7. Résultats | Ludovic/Maeva | Q3 météo, comparaisons conditionnelles |
| 8. Recommandations et limites | Steve/équipe | Q1/Q2/Q4 conditionnels, Q5/Q6 bloqués ; pas de doctrine SDIS inventée |
| 9. Vigie Feux AI (option) | Steve | seulement démonstrateur stable et données autorisées, sinon vision produit |
| 10. Conclusion | équipe | acquis, limites, prochaines étapes |

Plan A : démonstration intégrée sur candidat validé. Plan B : MDF seul sur base propre, SCD2 sur fixtures et preuves historiques explicitement datées, limites COG exposées. Si l'environnement tombe, présenter les captures/sorties de la dernière recette effectivement réalisée, sans les décrire comme exécution live. Pas de données fictives présentées comme réelles.

## 5. Registre de gel et remise — à compléter

- [ ] Main / commit de livraison et liste des PR intégrées vérifiés.
- [ ] SHA des sources, code, migrations et preuves cohérents.
- [ ] Droits et exclusions documentés ; aucune archive BDIFF réservée ni oracle non autorisé.
- [ ] CI finale et revue indépendante sur le SHA livré.
- [ ] Recette commune et démonstration répétée ; écarts et replis documentés.
- [ ] Documentation, liens, installation et script de démonstration relus.
- [ ] Contribution et prise de parole de chaque membre confirmées sous son identité.
- [ ] Support de soutenance finalisé et répétition collective.
- [ ] Modalités officielles de remise confirmées, preuve conservée.

Verdict au relevé : **GO pour la recette ciblée 019 et la préparation de l'intégration ; NO GO livraison complète et fusion technique automatique.** Ne pas fermer #16/#18/#40 avant preuve correspondante. Le présent document ne modifie aucun chargeur, migration, source ou branche d'un autre membre.
