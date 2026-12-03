# Qualification indépendante du COG Occitanie 2024–2025

Le lot intégré par la [PR #30](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/30) a été contrôlé en lecture seule sur le commit `6e27aaa40c733636815b8f900591e5cf99edc571`. Le collecteur de Maeva reste la référence pour préparer les fichiers. Le nouveau contrôleur valide les fichiers produits et rapproche les événements par instantané annuel.

## Effectifs recalculés

| Département | 2024 | 2025 | Écart |
| --- | ---: | ---: | ---: |
| 09 | 326 | 325 | -1 |
| 11 | 433 | 433 | +0 |
| 12 | 285 | 285 | +0 |
| 30 | 351 | 350 | -1 |
| 31 | 586 | 586 | +0 |
| 32 | 461 | 458 | -3 |
| 34 | 342 | 341 | -1 |
| 46 | 313 | 312 | -1 |
| 48 | 152 | 152 | +0 |
| 65 | 469 | 469 | +0 |
| 66 | 226 | 226 | +0 |
| 81 | 314 | 314 | +0 |
| 82 | 195 | 195 | +0 |
| **Total** | **4453** | **4446** | **−7** |

Treize départements, `REG=76`, uniquement des communes de type `COM`. Les schémas, clés texte, zéros initiaux, attributs obligatoires, unicité et concordance commune–département passent. La comparaison retrouve 4 445 codes communs, huit disparus, un apparu, six changements de libellé et aucun changement de département pour les codes communs. Les écarts recalculés correspondent au CSV et au manifeste.

## Mouvements et risque de jointure

Les 26 relations datées se répartissent en 14 `COM → COM` et 12 `COM → COMD`. Deux relations sont un-à-un dans le graphe typé regroupé par date et nature du mouvement. Douze origines typées ont deux cibles et cinq cibles ont plusieurs origines. Une jointure sur la date, la nature et le code d’origine, sans type ni sélection de cible, donnerait 12 lignes supplémentaires pour un fait par clé et jusqu’à deux lignes par fait. Les 14 relations strictement `COM → COM` n’ont pas d’origine qui pointe vers plusieurs cibles COM dans ce lot. Ce constat concerne les relations examinées.

| Cas | Observation |
| --- | --- |
| Caychax et Senconac | Le code 09088 est conservé pour la commune nouvelle et peut aussi désigner Caychax en type COMD. Senconac 09287 sort du périmètre COM. |
| Thoiras-Corbès | 30094 sort des COM. La cible COM 30329 conserve le code de Thoiras avec un nouveau périmètre. |
| Cap d’Astarac | Quatre origines COM convergent vers 32365. Les anciennes entités sont aussi représentées en COMD. |
| Lunas-les-Châteaux | 34093 sort des COM et converge vers 34144. Le code cible est conservé avec un nouveau périmètre. |
| Pern-Lhospitalet | 46217 sort des COM et converge vers 46172, conservé par la commune nouvelle. |
| Le Vigan-en-Quercy | Le code 46334 est conservé. Le mouvement de nature 10 et les instantanés attestent le changement de nom. |
| Conques-en-Rouergue | Le mouvement COM → COM de nature 50 porte le code 12076 vers 12218 le 4 mars 2024, avec libellé conservé. |

Les 15 écarts d’instantané ont une relation COM → COM compatible. Un code stable peut désigner un périmètre modifié. Une commune déléguée ne doit pas servir de cible COM implicite. La résolution des rattachements successifs et de la validité juridique à date exige une couverture historique vérifiée.

## Raccord BDIFF aux instantanés

| Événements → COG | Avant | Après jointure externe | Correspondances | Absences | Ambiguïtés | Conflits de département |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024 → 2024 | 413 | 413 | 413 | 0 | 0 | 0 |
| 2025 → 2025 | 472 | 472 | 472 | 0 | 0 | 0 |
| 2024 → 2025 | 413 | 413 | 410 | 3 | 0 | 0 |

Les trois absences concernent 09287 (une fois) et 34093 (deux fois). Le diagnostic conserve les codes de la source. Il ne leur applique aucune conversion. Le raccord de millésime et les cas SCD2 ne prouvent pas la validité de chaque code à la date d’alerte. Les deux ZIP utilisés sont les originaux versionnés au commit `479e5d91296a5994eaed304678504cdc05fb3a17`. Taille et SHA-256 ont été confrontés à leur manifeste pour autoriser cette jointure. La provenance TLS initiale et la portée de la licence BDIFF restent ouvertes. Les contrôles BDIFF de la [PR #31](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/31) demeurent la référence.

## Reproduction et intégrité

Python 3.12. Exécuter depuis la racine du dépôt.

```bash
git fetch origin refs/pull/3/head
racine_bdiff=$(mktemp -d)
git archive 479e5d91296a5994eaed304678504cdc05fb3a17 datasets/public/bdiff_officiel | tar -x -C "$racine_bdiff"
python scripts/qualifier_cog_occitanie.py datasets/public/insee_cog_2025 \
  --bdiff "$racine_bdiff/datasets/public/bdiff_officiel" > /tmp/qualification-cog.json
python -m unittest discover -s tests -p 'test_qualif*.py' -v
python -m unittest discover -s tests -v
```

Le code CLI vaut 0 si tous les contrôles d’entrée demandés sont disponibles et conformes, 1 si un contrôle échoue, 2 si une source originale ou le raccord BDIFF reste non vérifié sans échec structurel. Le code observé est 2. Les téléchargements du CSV 2024 et du ZIP 2025 via les URL INSEE du manifeste ont été refusés par le proxy (CONNECT 403). Aucun original local n’a été retrouvé. Le rapport distingue leur SHA-256 déclaré du SHA-256 calculé. Pour reprendre la vérification, remettre les deux originaux obtenus via HTTPS dans un dossier et le passer à `--originaux`. Le contrôleur vérifie leurs tailles, leurs empreintes et les trois membres concernés du ZIP 2025. Les métadonnées de provenance et de licence sont celles du manifeste de Maeva.

La preuve a été produite deux fois et les octets sont identiques. 23 tests ciblés et 104 tests de la suite complète ont réussi localement sous Linux.

| Fichier | SHA-256 recalculé |
| --- | --- |
| `scripts/qualifier_cog_occitanie.py` | `effa7600e918d9617e39bcf39ed7ac298d62039c2a535c6326315eec0f616314` |
| `manifest.json (COG)` | `f6b5c2a6b5469ebf78deb36bb180c2ae08598f1c60443dbb19295746df1e088d` |
| `ecarts_communes_2024_2025.csv` | `6474bdee490923c89cde704a3b61b7f16ee994aecadfce4e5b365ef8c49489ff` |
| `mouvements_communes_2024_2025.csv` | `ec43a909aa3a61bdf4405f1fe2595390b89e9a53ce6d655ea3a38b7760aa51f3` |
| `occitanie_communes_2024.csv` | `ffb503b7c783f4268ba46fe0e064493490986d6edb1407cec02030ce24bbe6e3` |
| `occitanie_communes_2025.csv` | `65b1e52415d250cb5e5ffbe33edbf63b88173d2bd2b6af1e654021718105c06d` |
| `occitanie_departements_2025.csv` | `51a99b758b11e06aad4c5ae4772d157aafb12d7f267558d7ff62892a4289a3e2` |
| `bdiff_occitanie_2024.zip` | `a4b7bf48dc032788746247f6f4878740b80f43da4b2a3a28c86024bf9259d6a2` |
| `bdiff_occitanie_2025.zip` | `393f8bc15f9c4c803310eefd94c86cad9b81e8a5bd08440a3f5f1403b5e3f282` |
| `preuve-qualification-cog-occitanie.json` | `d3f7d8d75eb820c1c0a888297bacc23800764a4c2a344aba6260935bb647a26f` |

Voir la [preuve JSON](preuve-qualification-cog-occitanie.json) et les [critères SCD2](criteres-scd2-territoire.md).

### Reprise de revue du 3 décembre

Une absence sur 2024 → 2024 ou 2025 → 2025 renvoie désormais le code 1. La contre-épreuve 2024 → 2025 conserve ses trois absences à titre de diagnostic. Le lecteur de jointure s’appuie sur la qualification #31 pour les filtres déclarés Occitanie et type F. Il vérifie l’identité binaire contre le manifeste BDIFF mais ne requalifie ni ces filtres ni l’exhaustivité. Le test négatif couvre les deux millésimes.
