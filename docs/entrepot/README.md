# Entrepôt PostgreSQL local — ticket #39

## Pré-requis

- Docker Desktop ou Docker Engine avec Docker Compose v2.
- \`psql\` client PostgreSQL (16 recommandé) accessible dans le terminal.
- Bash (Git Bash sous Windows convient).

Aucun service cloud ni Airflow n'est nécessaire.

## Démarrage

Depuis la racine du dépôt :

\`\`\`bash
cp .env.example .env
# Modifier POSTGRES_PASSWORD et DATABASE_URL dans .env avec la même valeur.
docker compose up -d db
docker compose ps
\`\`\`

Le service est exposé uniquement sur \`127.0.0.1\`, port \`PGPORT\` (5432 par défaut).

## Initialisation et migrations

\`\`\`bash
bash scripts/db/migrate.sh
\`\`\`

Le lanceur :
- initialise \`infra.schema_migrations\` ;
- applique les fichiers \`database/migrations/*.sql\` par ordre lexical ;
- enregistre la version et le SHA-256 de chaque migration ;
- refuse de réappliquer une migration dont le contenu a changé.

Une migration déjà appliquée est ignorée si son empreinte est identique. Toute évolution du schéma doit créer un nouveau fichier numéroté ; ne pas modifier une migration déjà publiée après application.

## Tests d'intégration PostgreSQL

\`\`\`bash
bash scripts/db/test-integration.sh
\`\`\`

Le script démarre les migrations puis exécute \`tests/sql/test_warehouse.sql\`. Les fixtures sont créées dans une transaction et annulées par \`ROLLBACK\` : elles ne constituent jamais des données métier.

Les assertions couvrent :
- création de la dimension date ;
- bornes temporelles et non-chevauchement des versions de département ;
- refus d'une extraction partielle comme photographie de référence ;
- unicité événement × extraction ;
- intégrité référentielle ;
- sélection de la photographie complète et exclusion d'une version partielle ;
- agrégation de deux événements sur une seule journée ;
- cohorte commune J+1/J+2 et premières mesures Q2–Q3.

## Vérification manuelle

\`\`\`sql
SELECT * FROM infra.schema_migrations ORDER BY version;
SELECT * FROM mart.v_q2_q3_j1_j2 ORDER BY annee, territoire, horizon, seuil;
\`\`\`

Pour arrêter le service sans supprimer les données locales :

\`\`\`bash
docker compose down
\`\`\`

Pour réinitialiser complètement la base locale (destruction du volume) :

\`\`\`bash
docker compose down -v
\`\`\`

## Rapprochement des résultats historiques

Une fois les chargements réels et les extractions de référence sélectionnées, les contrôles doivent retrouver, sous les mêmes hypothèses et le même périmètre :

| Contrôle | 2024 | 2025 |
|---|---:|---:|
| Événements BDIFF type F | 413 | 472 |
| Jours départementaux avec feu | 289 | 340 |
| Jours avec feu ayant J+1 disponible | 160 | 208 |
| Jours avec feu ayant J+2 disponible | 159 | 210 |
| Intersection des jours avec feu J+1 ET J+2 | **159** | **208** |

La vue \`mart.v_q2_q3_j1_j2\` est calculée sur la cohorte météorologique commune (tous les jours départementaux pour lesquels J+1 et J+2 existent) ; pour comparer les intersections ci-dessus, compter dans cette cohorte les jours où \`jours_avec_feu_observe\` est positif, année par année. Ne pas confondre les 3 094 jours météo éligibles et les 367 jours départementaux avec feu des deux années.

**Statut au 02/12 :** ces rapprochements ne sont pas encore exécutés dans PostgreSQL. Le dépôt \`main\` actuel ne contient pas les ZIP BDIFF ni les archives météo du lot exploratoire ; leur disponibilité pour le pipeline et le premier chargement réel doit être coordonnée avec Stéphane.

## Contrat et responsabilités

Voir [contrat SQL de staging](contrat-staging.md) et [dictionnaire physique](dictionnaire-v0.md). Stéphane garde les chargeurs et l'ingestion ; Ludovic maintient le schéma DW, les contraintes et les règles analytiques.
