# Qualification BDIFF — ticket #14

Qualification du 2 décembre 2026 sur la branche de la PR #31, synchronisée avec `main` à `325385da92b15e3db3c82c67c31b30c20052c2a7`. Archives d’origine et manifeste extraits du commit `479e5d91296a5994eaed304678504cdc05fb3a17` de la PR #3.

## Résultats

| Année | Événements | Doublons | Composantes supérieures au total | Catégories entièrement manquantes |
| --- | ---: | ---: | ---: | ---: |
| 2024 | 413 | 0 | 0 | 4 |
| 2025 | 472 | 0 | 0 | 4 |

Le contrôle sur les deux archives a renvoyé le code 0. Tous les événements ont un identifiant, une date et un code territorial au format attendu. Les surfaces totales sont renseignées, numériques, finies et non négatives. Elles sont exprimées en m² (1 ha = 10 000 m²). Pour chacune des quatre catégories entièrement manquantes, la preuve indique `somme: null` et `valides: 0`. Un zéro mesuré compte comme valeur valide. Une composante supérieure au total donne lieu à un avertissement. La définition des catégories disjointes et la validation collective des seuils restent ouvertes.

La suite complète sur Linux avec Python 3.12 a exécuté 20 tests. Elle couvre les manifestes invalides, les noms et millésimes répétés, les flux ZIP corrompus, les sorties JSON après erreur de calcul décimal et les codes CLI. Le code 0 indique la réussite des contrôles bloquants avec empreinte concordante. Le code 1 signale un échec. Le code 2 signale l’absence de manifeste quand les autres contrôles passent.

## Provenance et conformité

Les empreintes établissent l’intégrité des copies versionnées. La [revue de provenance](../sources/revue-provenance-bdiff.md) documente la collecte initiale avec vérification TLS désactivée et une tentative indépendante ayant renvoyé HTTP 503. La confirmation indépendante de la provenance reste ouverte (#5). La fiche catalogue indique Licence Ouverte 2.0. Son champ d’application et l’attribution des exports restent à confirmer avant redistribution.

La date d’alerte correspond à l’information parvenue au CODIS. Les surfaces sont mesurées ou estimées. Les catégories dépendent de la zone et de la campagne. L’exhaustivité du recensement reste à établir.

## Reproduction

```sh
git fetch origin refs/pull/3/head
mkdir -p /tmp/bdiff-source
git archive 479e5d91296a5994eaed304678504cdc05fb3a17 datasets/public/bdiff_officiel | tar -x -C /tmp/bdiff-source
python -m unittest discover -s tests -v
python scripts/controler_qualite_bdiff.py /tmp/bdiff-source/datasets/public/bdiff_officiel/bdiff_occitanie_2024.zip /tmp/bdiff-source/datasets/public/bdiff_officiel/bdiff_occitanie_2025.zip --manifest /tmp/bdiff-source/datasets/public/bdiff_officiel/manifest.json --commit-source 479e5d91296a5994eaed304678504cdc05fb3a17 > /tmp/preuve-controles-bdiff.json
```

Les deux exécutions du 2 décembre ont produit un JSON identique octet pour octet. Le script concorde avec l’empreinte embarquée. Chaque ZIP concorde avec le manifeste et la preuve. Les tailles, CRC et empreintes des annexes ont été vérifiés. Les empreintes des CSV internes correspondent à celles de la revue de provenance.

| Fichier | SHA-256 |
| --- | --- |
| `controler_qualite_bdiff.py` | `40bd838e290be627f03acb54f7f75212ace8d40d8ac52e2d10f481723ff534a8` |
| `test_controle_qualite_bdiff.py` | `e7e86796050771dbc3f9875a6d89bb5604ef192922b61578775c70dad89ced54` |
| `manifest.json` | `0a8f865d5d41cb1923de419371eb7976a214d76b49c0e93f79e311401581d679` |
| `bdiff_occitanie_2024.zip` | `a4b7bf48dc032788746247f6f4878740b80f43da4b2a3a28c86024bf9259d6a2` |
| `bdiff_occitanie_2025.zip` | `393f8bc15f9c4c803310eefd94c86cad9b81e8a5bd08440a3f5f1403b5e3f282` |
| [preuve-controles-bdiff.json](preuve-controles-bdiff.json) | `af5652c93c13d043fbdb4a58c9e6e2af533c06507570f269be7f8d13ea44fb89` |

Le JSON inclut la date UTC de l’exécution. Lors d’une reprise à une date différente, comparer les résultats et les empreintes des entrées en tenant compte de ce champ.

## Contrats à convenir avec Stéphane

REF-01 : COG du millésime retenu, codes texte, unicité, historique des communes, anti-jointures et taux de raccordement ; aucune correction silencieuse. JNT-01 : agrégation des événements au grain département × jour avant jointure, unicité météo par date valide et échéance, cardinalité et effectifs avant/après, anti-jointures, distinction hors saison/lacune. JNT-02 : zéro recensé seulement sur couverture établie, inconnu sinon. La validation des contrats par Stéphane, le rapprochement avec le COG (#8) et les contrôles de jointure restent en attente. Le ticket #14 reste ouvert.
