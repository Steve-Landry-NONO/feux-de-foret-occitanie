# Dossier de livraison — jalons des 9 et 11 décembre 2026

**Version candidate du 8 décembre — coordination Steve Landry NONO, rédaction assistée par ChatGPT.** Ce dossier est un guide de préparation, pas un procès-verbal de recette ni une preuve de remise. Projet pédagogique HETIC, cas SDIS 31, saison 2027 ; aucun mandat opérationnel.

## 1. Références et état de départ

Main : `828f68c7660e9f1799eb014f1f031ebf865c8ef6`. Les SHA suivants sont des points de contrôle, à actualiser avant gel.

| Lot | SHA | Preuve / réserve |
|---|---|---|
| #54 pilotage | df5da5b29e7c43583600699673bbc0611f195ca9 | [CI](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47706066843), nouvelle revue attendue |
| #55 historique | c0532418549daadd012b683feb2eaf89ade8985f | [CI](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47706112914), nouvelle revue attendue |
| #44 DW | 9fb44c80ca8005c9e478a88e428ed10980d101fa | CI 4/4 historique, oracle et documentation à réconcilier |
| #50 ETL | 68afdd052d2e56a95f0dd063fce5088acd627adb | [CI PostgreSQL](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/48040462928) et [unitaires](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/48040462605) verts, recette indépendante attendue |
| #46 MDF | a762e0276ad8d88fdc0c63294f434957aa62be4e | nouveau candidat, droits et revue à confirmer |
| #56 IGN | 6442c4376f5d7d6de84a8ec40d321e5aac137b00 | candidat forestier |
| #58 Vigie Feux AI | 15d5b1d62001ed8111996dd0526f55803f93e18d | brouillon facultatif |

Le workflow #50 récupère les migrations #44 9fb44c8 et, en l'absence des archives dans la branche testée, les archives #46 **43ddf50**, pas le nouveau HEAD a762e027. Il exécute la suite Python/PostgreSQL sans tests ignorés puis le chargement complet et le rejeu sur une base dédiée. Les deux étapes sont vertes. Le commit rapporte 292 tests locaux et huit journaux réconciliés ; la coordination n'a pas réexécuté ces tests ni inspecté les logs détaillés. Vérifier les empreintes des archives et le candidat final. Ne pas confondre succès CI auteur et validation indépendante.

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
2. Appliquer les migrations dans l'ordre avec psql -v ON_ERROR_STOP=1 sur une base dédiée vide. Exécuter les tests d'intégration et d'upgrade #44 sur les bases prévues par leurs scripts ; définir FEUX_TEST_DATABASE_URL et FEUX_MIGRATIONS_DIR pour les tests du chargeur.
3. Exécuter `python -m unittest discover -s tests -v` ; aucun test d'intégration ignoré pour une recette complète.
4. Sur une **autre base jetable vide déjà migrée**, définir DATABASE_URL local et lancer `python scripts/recette/chargement_complet.py --mdf datasets/public/meteo_des_forets --travail CHEMIN_VIDE` (adapter dossier archives si externe, contrôlé et autorisé).
5. Attendus si entrées identiques : 9646 faits MDF, 4453 communes 2024, 4446 communes 2025, 26 mouvements, 2 attestations, 1 lot APPLIED, 8 journaux RECONCILED (5 COG + 3 MDF), 3 références MDF, rejeu sans écriture. Vérifier également les effectifs source des attestations, les empreintes, les tests négatifs et le périmètre des scénarios.
6. Exécuter `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f scripts/db/demo-soutenance.sql` seulement après vérification de son caractère lecture seule sur le SHA final. Export Q3 autorisé et rapprochement 168 clés historiques météo ; 84 clés 2026 sans oracle. Q2 et ventilation feu NULL hors couverture.
7. Chantal publie le rapport indépendant R-C01–08 : SHA, commandes, attendu, observé, preuve, statut et impact. Le workflow auteur ne remplace pas cette étape.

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

Verdict au relevé : **GO pour la préparation et la recette indépendante du nouveau candidat #50 ; NO GO pour livraison complète et fusion automatique.** Ne pas fermer #16/#18/#40 avant preuve correspondante. Le présent document ne modifie aucun chargeur, migration, source ou branche d'un autre membre.
