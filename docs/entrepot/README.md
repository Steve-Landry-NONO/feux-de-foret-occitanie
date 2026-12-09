# Entrepôt PostgreSQL 16 — démarrage et recette

**Ticket :** #39 · **Dépendance :** #16 · **PR :** #44

## Pré-requis

- [Schéma physique final et relations](schema-physique-final.md)
- [Dictionnaire physique](dictionnaire-v0.md)
- [Contrat staging / DW](contrat-staging.md)


- Docker Engine/Desktop et Docker Compose v2.
- Client psql 16 (Bash ou Git Bash sous Windows).
- Aucun service cloud ni Airflow.

## Démarrage local

Depuis la racine du dépôt :

    cp .env.example .env
    # Remplacer le mot de passe de démonstration et mettre à jour DATABASE_URL.
    docker compose up -d db
    docker compose ps

Le service PostgreSQL est exposé uniquement sur 127.0.0.1. Le volume nommé conserve les données locales.

## Migrations

    bash scripts/db/migrate.sh

Le moteur crée infra.schema_migrations, applique database/migrations dans l'ordre lexical et enregistre le SHA-256 de chaque fichier. Une migration déjà appliquée avec un contenu différent est refusée. Une évolution publiée doit créer une nouvelle migration.

Migrations actuelles :
- 001 : schémas, dimensions source/extraction/date/département et référence d'extraction.
- 002 : contrats staging BDIFF/MDF et faits élémentaires.
- 003 : premières vues de référence et KPI.
- 004–007 : protection des références, intégrité temporelle et sélection par périmètre.
- 008 : journal de chargement, fonctions de réconciliation et couverture source.
- 009 : Q2/Q3 séparés, sans imputation hors couverture ni MAX(niveau_danger).
- 010 : idempotence et détection des conflits de contenu.
- 011 : snapshots communaux COG 2024/2025 et mouvements INSEE.
- 012 : horodatage UTC MDF obligatoire en staging et dans le fait.
- 013 : contrôle des cinq sorties COG et publication atomique des snapshots/mouvements.
- 014 : filtre strict des 13 départements Occitanie et preuve obligatoire de validité départementale.
- 015 : réconciliation sur cardinalités réelles, couverture immuable après promotion, protection des intervalles départementaux et correspondance stricte des cinq artefacts COG.
- 016 : scellement des contenus après RECONCILED, contrôle du SHA de chaque journal COG et protection des attestations après conformité.
- 017 : verrou transactionnel commun par source pour sérialiser les promotions et les écritures de couverture concurrentes.
- 018 : scellement des identités OLD et NEW lors d'un UPDATE ; exception SCD2 limitée à la fermeture de l'observation COG 2024 vers 2025.

## Tests PostgreSQL 16

    bash scripts/db/test-integration.sh
    bash scripts/db/test-upgrade-014-018.sh
    python -m pip install psycopg2-binary==2.9.11
    python -m unittest discover -s tests -p test_postgres_concurrency.py -v

Le script applique toutes les migrations puis exécute tests/sql/test_warehouse.sql et tests/sql/test_dw_final.sql. Les fixtures sont synthétiques, créées dans une transaction et annulées par ROLLBACK.

Les assertions couvrent :
- migration et dimension date ;
- référence refusée avant chargement/réconciliation ;
- refus d'une extraction partielle ;
- journal idempotent et conflit de SHA de sortie ;
- deux échéances provenant de la même ligne source ;
- rejeu identique et conflit de payload ;
- rollback d'une transaction en erreur ;
- scopes BDIFF chevauchants ;
- Q2 inconnu sans couverture BDIFF, Q3 calculable sur les prévisions ;
- lot COG refusé si une des cinq sorties du manifeste manque ou diffère ; snapshots et mouvements publiés atomiquement ;
- refus des lignes MDF/BDIFF hors des 13 départements ; refus d'un fait dont la validité départementale n'est pas prouvée ;
- absence de validité métier inventée pour les snapshots seuls.

## Preuve CI PostgreSQL 16

Sur le commit 76e9a039d49dde42d4b06ff52cd4db836c8559c7, les quatre contrôles ont réussi :

- [Tests unitaires Ubuntu + Windows](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/46958555857)
- [Migrations et invariants PostgreSQL 16 — pull request](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/46958555819)
- [Migrations et invariants PostgreSQL 16 — push](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/46958540113)

Les migrations 001 à 014 et les fixtures d'intégration ont été exécutées sur PostgreSQL 16.16. La preuve couvre le filtre des 13 départements, le refus d'une validité départementale non prouvée, le journal de lot COG, le refus d'un lot incomplet, les cinq sorties conformes, la publication atomique et le rollback après application du premier snapshot. Elle ne constitue pas un chargement des sources réelles MDF, BDIFF ou COG.

## Journal de chargement et promotion

Le chargeur doit appeler infra.begin_load avec extraction_sk, cible, output_sha256, parser_version et nombre de lignes attendu. Les insertions Staging/DW et infra.finish_load sont exécutées dans la transaction de chargement. En cas d'échec, la transaction est annulée, puis infra.record_load_failure est appelé hors transaction annulée.

La référence ne peut être sélectionnée que si l'extraction est complète, la cible attendue est RECONCILED et une couverture explicite existe. Les scopes sélectionnés qui se chevauchent sur un même département/période sont refusés.

## Mapping MDF à confirmer

Voir contrat-staging.md. Le CSV actuel contient fichier_source et sha256_source, mais source_year et source_row_number doivent être transmis explicitement par colonnes ou sidecar. Une même ligne source produit J+1 et J+2 ; la clé SQL staging inclut donc echeance. Le hash de sortie du CSV consolidé est distinct du SHA de chaque archive brute.

La colonne horodatage_reference_utc est conservée comme horodatage UTC d'archive, sans la qualifier d'heure de production confirmée. L'hypothèse MDF-10 sur date_reference reste à valider.

## COG communal

Les fichiers versionnés dans main décrivent les snapshots au 1er janvier 2024 et 2025 et les mouvements INSEE. dw.dim_commune conserve une version par code et millésime. observed_from/observed_to sont des intervalles d'observation du référentiel ; business_valid_from/business_valid_to restent NULL tant qu'une date d'effet métier ne peut pas être démontrée. Les mouvements restent dans dw.ref_commune_movement et ne sont pas joints directement aux faits.

## Réconciliation des résultats historiques

Après chargement réel autorisé, lancer :

    psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f "$REFERENCE_BDIFF_PRIVEE_SQL" -f scripts/db/reconcile-real-data.sql
# Contrôle Q3 technique, après chargement météo autorisé et promotion :
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f scripts/db/reconcile-q3.sql
# Intersection BDIFF × J+1/J+2, avec détail des jours hors cohorte :
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f scripts/db/reconcile-j1-j2.sql

La recette attend, sous les hypothèses et le périmètre documentés, les effectifs historiques BDIFF et les intersections de journées feu J+1/J+2 (valeurs non reproduites ici, diffusion réservée selon #59). Cette réconciliation n'est pas déclarée réussie tant que le chargement réel et le script n'ont pas été exécutés.

## Limites et responsabilités

- Stéphane pilote les fichiers, manifestes, chargeur Python et transactions.
- Ludovic pilote DDL, migrations, dimensions, faits, contraintes et vues.
- Chantal valide les portes de qualité et la recette.
- Les sources IGN et SDIS ne sont pas simulées.
- Les ZIP BDIFF ne sont pas copiés dans main ; provenance et autorisation d'usage restent à vérifier.
- Aucun chargement réel n'est réputé validé par les seules fixtures.


## Qualification finale DW-FINAL-01 — migration 015

La migration additive **015_qualification_finale_entrepot.sql** renforce le socle sans modifier 001–014 :

- `infra.finish_load` compare les cardinalités déclarées aux lignes réellement présentes en staging et dans la cible ;
- la couverture d'une extraction référencée ne peut plus être modifiée, y compris par ajout d'une nouvelle période ;
- les intervalles DIM_DEPARTEMENT ne peuvent plus être modifiés si cela exclut un fait existant ou retire sa preuve de validité ;
- les cinq artefacts du lot COG de production doivent être rattachés à l'extraction, à la cible prévue et à un journal RECONCILED ;
- départements et écarts disposent d'une cible d'attestation `infra.cog_artifact_validation` avec SHA, manifeste et effectif source.

Les migrations 015–016 exigent donc une adaptation du chargeur COG de la PR #50 : créer les deux extractions d'attestation (départements et écarts), persister une attestation par fichier et réconcilier chacune via `infra.cog_artifact_validation`. Tant que cette adaptation n'est pas faite, la publication COG réelle est volontairement refusée.

La recette complémentaire est dans `tests/sql/test_dw_final.sql`, exécutée par `scripts/db/test-integration.sh` après `test_warehouse.sql`. Les deux fichiers utilisent des fixtures synthétiques annulées par ROLLBACK.

### Commandes de migration et de recette

```bash
cp .env.example .env
# renseigner DATABASE_URL et le mot de passe local

docker compose up -d db
bash scripts/db/migrate.sh
bash scripts/db/test-integration.sh
```

Le script de migration applique toute migration non encore enregistrée, dans l'ordre lexical, puis vérifie son SHA-256. Ne pas exécuter manuellement une migration déjà enregistrée et ne jamais modifier un fichier 001–014 déjà appliqué. Après chargement réel autorisé seulement :

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f "$REFERENCE_BDIFF_PRIVEE_SQL" -f scripts/db/reconcile-real-data.sql
```

La réconciliation réelle des événements et des intersections historiques reste une recette à exécuter, pas un résultat déjà validé.

La migration 017 acquiert un verrou transactionnel par source avant de modifier une couverture ou de promouvoir/supprimer une référence. Les scopes concurrents d'un même producteur sont ainsi contrôlés après sérialisation ; les promotions atomiques restent dans une seule transaction.

Les scripts `scripts/db/reconcile-j1-j2.sql` et `scripts/db/reconcile-q3.sql` sont appelés par `tests/sql/test_warehouse.sql` dans la transaction de fixtures ; la CI vérifie leur exécution sur des données synthétiques, annulées par ROLLBACK. Cette preuve valide la mécanique SQL, pas les résultats réels. Après chargement autorisé, les mêmes scripts doivent être exécutés séparément sur la base partagée et leurs sorties archivées.


## DW-FINAL-02 — stabilisation et livrables pédagogiques

La migration additive **018_sceller_old_new_et_borner_scd2.sql** corrige deux anomalies confirmées en revue : le trigger de scellement vérifie maintenant l'identité OLD et l'identité NEW lors d'un UPDATE ; l'exception SCD2 n'autorise que le changement simultané de `observed_to` et `is_latest_observed`, pour fermer l'observation COG 2024 au 1er janvier 2025. Toute modification de payload, d'identité ou de validité métier reste interdite après RECONCILED.

Les recettes nouvelles sont :
- `tests/test_postgres_concurrency.py` : deux connexions réelles, attente du verrou advisory, rejet de la seconde promotion chevauchante ;
- le remplacement atomique de référence et son rollback sont exercés dans `tests/sql/test_warehouse.sql` ;
- `scripts/db/test-upgrade-014-018.sh` : crée une base isolée, applique 001–014, insère un fait MDF réconcilié et référencé, applique 015–018 puis vérifie la conservation du fait, du journal et de la référence.

La PR #44 est resynchronisée sur le main qui contient #42 et #52. Les résultats indépendants MDF indiquent 4 823 lignes source, 9 646 faits (2024–2026), et zéro insertion au rejeu. Ils ne constituent pas une recette COG complète : le mapping de cinq artefacts du chargeur #50 reste à corriger et rejouer avec le DW sur la même base.

### Livrables de soutenance

- Schéma conceptuel : `docs/modelisation/schema-conceptuel-final.md`.
- Schéma en étoile exportable : `docs/entrepot/schema-etoile.mmd` et `schema-etoile.md`.
- Exemple SCD2 : `docs/entrepot/exemple-scd2-conques.md`.
- Définition des KPI : `docs/kpi/definitions-q2-q3.md`.
- Qualification Q3 2024–2026 : `docs/resultats/qualification-q3-2024-2026.md`.

Le référentiel #52 prouve la composition des 13 départements d'Occitanie par le décret et les snapshots COG. Ses bornes `2024-01-01` à `2026-10-08` sont explicitement des fenêtres techniques réservées à MDF ; elles ne doivent pas être interprétées comme dates de création/suppression des départements ni comme validité juridique générale. Le raccord BDIFF et la validité juridique à date restent séparément qualifiés.


## Démonstration SQL pour la soutenance

Après migrations et chargement de données autorisées, exécuter la démonstration en lecture seule :

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f scripts/db/demo-soutenance.sql
```

Elle présente les migrations, les extractions de référence, les journaux et cardinalités, les doublons au grain météo, les sorties Q2/Q3, la couverture BDIFF et la distinction entre observations COG et validité métier. Elle n'insère ni ne modifie aucune donnée.

Recette BDIFF réelle : la référence privée doit créer et alimenter pg_temp.bdiff_expected dans la même session. Sans référence autorisée hors dépôt, le contrôle échoue. Q2 reste bloqué ; ne pas exécuter dans la démo météo.
