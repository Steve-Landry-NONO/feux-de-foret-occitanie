# Contrat de chargement Staging → PostgreSQL (proposition)

**Tickets :** #38 (Staging), #39 (socle PostgreSQL), #16 · **Date :** 02/12/2026 · **Auteur :** Stéphane DOMI, référent pipeline · **À valider avec :** Ludovic (DDL, dimensions, faits, vues) · **Statut :** proposition à relire, aucune validation collective.

**Assistance :** rédigé avec Claude Code (Anthropic) à la demande du référent, qui doit relire et s'approprier le contenu.

## 1. Partage des rôles

| Sujet | Responsable | Ce document |
|---|---|---|
| DDL, dimensions, faits, vues, contraintes PK/FK/unique | Ludovic | Ne définit **aucun** DDL ni second modèle physique |
| Fichiers Staging, leurs colonnes, clés, rejets, empreintes | Stéphane | Fixe ce que Staging garantit |
| Chargeur Python, transactions, idempotence | Stéphane | Fixe le comportement attendu |
| Noms et types physiques des colonnes cibles | Ludovic | Les types ci-dessous sont **logiques** |

Les noms de tables cibles reprennent ceux de `docs/modelisation/modele-decisionnel-v1-ludovic.md` (branche `docs/ludovic-modele-kpi`, PR #29) : `DIM_SOURCE`, `DIM_EXTRACTION`, `DIM_DATE`, `DIM_DEPARTEMENT`, `DIM_ECHEANCE`, `F_PREVISION_DANGER`, `F_BDIFF_EVENT_VERSION`. Si le DDL réel diffère, c'est lui qui prime et ce contrat est corrigé.

## 2. Ce que Staging garantit au chargeur

1. Toute entrée est promue depuis la couche brute avec une intégrité `CONFORME` (`controler_promotion`) ; aucune entrée `NON_CONTROLEE` n'atteint Staging.
2. Les fichiers Staging d'un lot sont complets ou absents : un lot refusé ne remplace pas le dernier lot valide et ne laisse que `_rejets/dernier_rejet.json`.
3. Les codes (département, INSEE) sont du texte. Une valeur absente est vide ou `null`, **jamais zéro**. Les dates d'origine sont conservées à côté des dates calculées.
4. Chaque ligne porte l'empreinte de son extraction (`sha256_source`) et le nom du fichier d'origine.
5. Les sorties sont déterministes : mêmes entrées, mêmes octets ; le manifeste donne `sha256_sortie`.
6. Le chargeur ne lit un fichier Staging que si son SHA-256 est celui du manifeste.

## 3. Staging météo → `F_PREVISION_DANGER` (implémenté côté Staging)

Fichier : `data/processed/meteo/prevision_meteo.csv` (UTF-8, LF, en-tête, séparateur `,`), manifeste `prevision_meteo.manifest.json`.

| Colonne Staging | Type logique | Nul | Cible proposée |
|---|---|---|---|
| `departement` | texte (2 car.) | non | `DIM_DEPARTEMENT` (code) |
| `date_source` | texte | non | non chargée (traçabilité ; reste dans Staging) |
| `date_reference` | date | non | `DIM_DATE` rôle « référence » |
| `horodatage_reference_utc` | horodatage UTC | non | attribut de la prévision (heure de production) |
| `echeance` | `J+1` ou `J+2` | non | `DIM_ECHEANCE` |
| `date_validite_calculee` | date | non | `DIM_DATE` rôle « validité » |
| `niveau` | entier 1 à 4 | non | mesure « niveau de danger » |
| `fichier_source` | texte | non | `DIM_EXTRACTION` |
| `sha256_source` | texte (64 hex) | non | `DIM_EXTRACTION.sha256` |

**Clé Staging :** (`departement`, `date_validite_calculee`, `echeance`), unique dans un lot.

**Écart à discuter avec Ludovic.** Le grain de `F_PREVISION_DANGER` est département × date de validité × échéance × date de référence / extraction : plusieurs prévisions successives pour un même jour de validité sont permises. Staging est plus strict : il refuse deux lignes de même clé dans un lot. Aujourd'hui, c'est sans effet sur les archives MDF 2024 à 2026 (clés uniques, vérifié). Si une livraison future contient une révision d'un jour déjà chargé, la clé cible devra inclure `extraction_key`, et la règle de Staging devra être assouplie pour cette seule situation. Décision à prendre ensemble, pas avant d'avoir un cas réel.

**Hypothèse non confirmée :** `date_reference` est la date UTC de la colonne `date` des archives, supposée être la date de référence Météo-France (MDF-10).

## 4. Staging BDIFF et COG (à venir)

| Staging | Cible | Dépend de | État |
|---|---|---|---|
| `evenement_feu` (année × numéro BDIFF, codes en texte) | `F_BDIFF_EVENT_VERSION` | PR #31 (contrôles BDIFF) | non commencé |
| `commune` (millésime × code INSEE) | `DIM_COMMUNE` (SCD2) | PR #30, ticket #8 | non commencé |

Le contrat sera complété quand ces deux Staging existeront : colonnes, clés, et `event_payload_sha256` (représentation canonique) à définir avec Ludovic.

**Exigences déjà retenues** (revue qualité de la PR #35 et propositions de la PR #41, à confirmer) :
- **COG : promotion du lot complet.** Tous les fichiers listés dans `sorties_sha256` doivent être présents et `CONFORME` avant toute publication ; un CSV isolé ne suffit pas. Publication groupée atomique, ou restauration du lot précédent.
- **COG : code historique conservé**, jamais écrasé ; raccord annuel (exploratoire) distinct du raccord à date (mouvements et intervalles de validité).
- **BDIFF : jointures.** Agréger au département × jour avant de joindre une échéance MDF à la fois ; contrôler l'unicité et les effectifs ; publier les non-raccordés. Zéro événement seulement sous couverture démontrée, sinon `null` avec motif.
- **Audit de lot** (PR #41) : la proposition demande une « date d'extraction UTC » dans l'audit. Les sorties Staging étant déterministes (aucune date d'exécution dans les données), cette date doit vivre dans le **journal de chargement** et non dans les fichiers Staging. À confirmer avec Chantal.
- **Sérialisation :** verrou local sur la publication de chaque Staging (en place pour MDF) ; côté PostgreSQL, transaction avec sérialisation des publications (à fixer avec Ludovic).

## 5. Ordre de chargement

Chargement **séquentiel**, une seule exécution à la fois (même verrou que la couche brute).

1. `DIM_SOURCE`, `DIM_EXTRACTION` (une ligne par `sha256_source` ; append-only).
2. `DIM_DATE`, `DIM_DEPARTEMENT`, `DIM_ECHEANCE` (valeurs référencées par le lot ; création manquante signalée, pas silencieuse).
3. `DIM_COMMUNE` (après le Staging COG).
4. Faits : `F_PREVISION_DANGER`, `F_BDIFF_EVENT_VERSION`.
5. Réconciliation (comptes Staging = comptes chargés) et rapport.

## 6. Transactions et idempotence

- **Une transaction par fichier Staging** (dimensions référencées + faits). Échec : annulation complète de cette transaction, code de sortie non nul, rien de partiel.
- **Idempotence par empreinte.** Le chargeur écrit dans une table de journal de chargement (nom et DDL à fixer par Ludovic) : `sha256_sortie`, table cible, nombre de lignes, statut. Même `sha256_sortie` déjà chargé avec succès : statut `DEJA_CHARGE`, aucune écriture de fait.
- **Insertion, pas écrasement :** `INSERT … ON CONFLICT DO NOTHING` sur la clé d'unicité cible, jamais `UPDATE` d'un fait. Un contenu différent pour une même clé est un **conflit signalé** (rejet), pas une mise à jour.
- **Aucune suppression** de fait ou d'extraction par le chargeur. Un lot erroné se corrige par un nouveau lot, pas par effacement.
- **Réconciliation obligatoire** : lignes Staging = lignes insérées + lignes déjà présentes identiques ; sinon échec.
- **Zéro et absence** : le chargeur n'impute jamais. Un `null` Staging reste `NULL` en base.

## 7. Rejets et rapports

| Rapport | Contenu | Produit par |
|---|---|---|
| `_rejets/dernier_rejet.json` | Lignes refusées par Staging : fichier, empreinte, ligne, champ, valeur, motif | Staging |
| Rapport de chargement | Pour chaque table : lignes lues, insérées, déjà présentes, en conflit ; empreintes d'entrée | Chargeur (à écrire) |

Les deux sont déterministes (aucune date d'exécution dans les données) et ne contiennent aucun chemin local.

## 8. Ce que le chargeur n'a pas le droit de faire

- Créer ou modifier une structure : seules les migrations SQL versionnées de Ludovic le font.
- Embarquer des identifiants : connexion par variables d'environnement, fichier d'exemple sans secret, jamais commités.
- Charger des fixtures hors tests ; aucune donnée fictive en production.

## 9. Questions ouvertes pour Ludovic

1. Nom et DDL de la table de journal de chargement, ou fait-on porter l'idempotence par `DIM_EXTRACTION` seule ?
2. Clé d'unicité cible de `F_PREVISION_DANGER` : avec ou sans `extraction_key` (voir § 3) ?
3. `DIM_DATE` : bornes du calendrier, et qui crée une date manquante ?
4. Représentation canonique de `event_payload_sha256` pour BDIFF.
5. Mode de test : base PostgreSQL 16 éphémère par Docker Compose pour les tests SQL réels (ticket #39) ; les tests unitaires du chargeur restent sans base.

## 10. Limites

Proposition non validée. Aucun chargeur PostgreSQL n'existe encore ; seule la partie Staging météo est implémentée et testée. Aucun test contre une vraie base n'a été exécuté.
