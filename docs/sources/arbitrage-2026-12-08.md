# Arbitrage Sources du 8 décembre 2026 · point de midi

Maeva QUENUM, référente Sources, avec assistance de Codex. Avis d'intégration sur main 828f68c, à arbitrer par la coordination. Les statuts portent sur l'usage précisé.

## #5 · BDIFF — NON QUALIFIÉE pour la provenance et les droits des exports

Le [catalogue IGN](https://www.data.gouv.fr/datasets/base-de-donnees-sur-les-incendies-de-forets-en-france-bdiff) affiche la Licence Ouverte 2.0 et renvoie au portail. Les [mentions du ministère](https://bdiff.agriculture.gouv.fr/mentions-legales) et la notice 2025 §7 imposent des précautions de reproduction (intégrité, attribution, droits réservés, exclusion commerciale et publicitaire). La portée respective de ces textes pour les extractions filtrées Occitanie type F 2024–2025 reste à confirmer. Aucune réponse écrite du producteur versée aux preuves examinées.

- **Redistribution BLOQUÉE dans le livrable** pour les ZIP, les CSV extraits et les PDF Définitions et Mentions légales. La licence spécifique des annexes reste à établir. Pour les agrégats, décision conservatoire du projet en attente de clarification de leur réutilisation et diffusion. Cette décision ne préjuge pas du statut juridique de chaque chiffre.
- [Manifeste historique](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/blob/479e5d91296a5994eaed304678504cdc05fb3a17/datasets/public/bdiff_officiel/manifest.json) avec transfert TLS non vérifié. Les SHA locaux documentent l'intégrité des copies. Après les HTTP 503 des 2–3 décembre, une requête GET de disponibilité le 08/12 sur https://bdiff.agriculture.gouv.fr/incendies/zip avec vérification TLS active et délai maximal de 12 s a expiré (curl 28, aucune réponse HTTP, zéro octet). Test sans session filtrée, aucune conclusion sur la disponibilité générale. Arrêt des essais.
- Livrer les contrôleurs, données synthétiques, métadonnées et liens. Conserver les indicateurs dépendant d'une couverture incendie inconnue à NULL. Pour rouvrir, obtenir des conditions applicables aux trois catégories via le [contact producteur](https://bdiff.agriculture.gouv.fr/contact), puis une extraction filtrée HTTPS vérifiée et une preuve de couverture.

## #4 et #46 · Archives MDF — AUTORISÉE SOUS CONDITIONS

Attribution à joindre au README et à la fiche de #46 (43ddf50) avant diffusion. **Météo-France, [Archives de la Météo des forêts](https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets), [Licence Ouverte 2.0](https://www.etalab.gouv.fr/wp-content/uploads/2017/04/ETALAB-Licence-Ouverte-v2.0.pdf)**. Conserver producteur, dates de mise à jour et liens lors de toute réutilisation. Identifier les calculs du groupe. Collecte le 19/11/2026, concordance HTTPS documentée le 02/12, contrôle Git le 08/12.

| Archive | Mise à jour de la ressource | Lignes hors en-tête | SHA-256 du gzip |
|---|---|---:|---|
| [2024](https://www.data.gouv.fr/api/1/datasets/r/59f2c103-f8d5-4216-9e46-de2327f4dc5a) | 24/06/2026 | 11 520 | e3f87c1161d30491ec7ad1149e0f8b5b89f3974d34dd3200ecbdd1d41b55115f |
| [2025](https://www.data.gouv.fr/api/1/datasets/r/c1f8f7c8-e8cc-4d70-9372-43da3c878c81) | 25/06/2026 | 11 520 | dd0a095b1744ef7c64e44c3a4560bdbd75a1fcbd7292942ba539c85b79e9e3b0 |
| [2026](https://www.data.gouv.fr/api/1/datasets/r/14f5607c-68b1-4b91-be36-b1265f309c51) | 05/10/2026 | 12 576 | c02f4f539370a663e290c0dce57c2dc6857a47cfee60b052d4a77ea3cbabf33f |

Tailles et empreintes conformes au manifeste. Les dates de mise à jour proviennent des relevés du catalogue. Le manifeste historique donne la collecte. Conserver les quatre fichiers d'origine et pointer les liens de profilage historiques vers le commit 479e5d9.

### MDF-10 — NON QUALIFIÉE pour l'équivalence date = Reference_time

Le [descriptif Météo-France](https://confluence-meteofrance.atlassian.net/wiki/spaces/OpenDataMeteoFrance/pages/1492025345/) définit Reference_time comme instant de production et J+1/J+2 comme lendemain et surlendemain. Les trois en-têtes portent date, niveau_j1 et niveau_j2. Il manque la confirmation explicite de l'alias et de la convention de jour civil applicable aux horodatages. Conserver la valeur brute et les deux échéances. Simuler sous hypothèse explicite, sans validation opérationnelle ni Q2 définitif. La concordance numérique ci-dessous vérifie la reproduction de la convention historique.

## #44 · Oracle mixte — BLOQUÉE pour la diffusion de la version complète

Au commit 9fb44c8, blob 53b669018a5ee9c5737a3a53449c602982046b13, réserver les six champs jours_avec_feu_observe, jours_feu_couverts, jours_feu_non_couverts, jours_surveillance_sans_feu_observe, couverture_feu_pct et feux_observes_type_f. Écarter aussi mobilisation_pct et unite_cout du fichier minimal, inutiles au comparateur.

**Repli Q3 météo — AUTORISÉE SOUS CONDITIONS.** Régénérer depuis MDF les quatre clés annee, territoire, horizon, seuil et les deux compteurs jours_eligibles, jours_surveillance. Remplacer également le manifeste voisin qui expose des effectifs incendie et référence jours_feu_et_31.csv. Tracer les entrées MDF, la règle MDF-10, l'empreinte du nouveau CSV, l'attribution et un test de schéma strict. Vérifier également l'historique diffusé si des commits contenant le lot réservé seraient repris. Ludovic assure l'intégration sur #44.

Recalcul indépendant du chargeur le 08/12, 3 094 jours-départements communs et 168/168 clés uniques concordantes sur les deux compteurs. La comparaison SQL reste distincte. L'année 2026 ne possède pas de référence historique dans cet oracle.

**#55 — AUTORISÉE** pour la note seule. Au commit c053241 le diff ajoute uniquement la matrice. L'addendum identifie le bon blob et conditionne sa reprise. Appliquer également la réserve au manifeste. [CI #55](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47706112914).

## #13 et #56 · IGN — AUTORISÉE SOUS CONDITIONS

[Masque Forêt V1](https://www.data.gouv.fr/datasets/masque-foret) et [ADMIN EXPRESS COG](https://geoservices.ign.fr/adminexpress), IGN, Licence Ouverte 2.0. Pilote Haute-Garonne uniquement. Conserver attribution et millésimes. Raccorder par code INSEE texte et COG 2025, conserver le millésime orthophoto 2022 dans la clé de version. Référence secondaire, sans jointure au département seul. Toutes les entités Forêt sont retenues, y compris les usages agricole déclaré et urbain probable. Surfaces EPSG:2154 en m², arrondi de stockage au centième. 586 communes, somme CSV 1 504 795 828,24 m², environ 43 358 m² hors union exclus. SHA du CSV revérifié conforme au manifeste 6442c43. Les réponses WFS brutes ne sont pas versionnées et peuvent évoluer. Pas de nouvelle extraction le 08/12. Écarter toute lecture annuelle 2024–2025 et tout classement Q1 définitif. [CI #56](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/actions/runs/47335932923).

## Reproduction du contrôle hors chargeur

Depuis un clone disposant des commits de #46 et #44, exécuter avec Python 3.12. La première partie calcule exclusivement depuis MDF. La dernière compare en lecture seule les six champs utiles.

```python
import csv, gzip, hashlib, io, json, subprocess
from datetime import date, timedelta

def git(ref, path):
    return subprocess.check_output(["git", "show", ref + ":" + path])

mdf = "43ddf5062eae5e6ba1c6c344792dd75e6cf41ef6"
deps = "09 11 12 30 31 32 34 46 48 65 66 81 82".split()
levels = {1: {}, 2: {}}
for item in json.loads(git(mdf, "datasets/public/meteo_des_forets/manifest.json"))["extractions"]:
    data = git(mdf, item["fichier"])
    digest = hashlib.sha256(data).hexdigest()
    if digest != item["sha256"] or len(data) != item["taille_octets"]:
        raise ValueError(item["fichier"])
    rows = list(csv.DictReader(io.StringIO(gzip.decompress(data).decode("utf-8-sig")),
                               delimiter=item["separateur_csv"]))
    print(item["annee_archive"], len(rows), digest, list(rows[0]))
    if item["annee_archive"] == "2026":
        continue
    for row in rows:
        dep = row["num_dep"].strip().zfill(2)
        if dep not in deps:
            continue
        for h in levels:
            day = date.fromisoformat(row["date"][:10]) + timedelta(days=h)
            key = dep, day
            value = int(row[f"niveau_j{h}"])
            if key in levels[h] or value not in range(1, 5):
                raise ValueError(key)
            levels[h][key] = value

common = levels[1].keys() & levels[2].keys()
result = {}
for year in ("2024", "2025"):
    for area in ["Occitanie", *deps]:
        days = [k for k in common if str(k[1].year) == year and area in ("Occitanie", k[0])]
        for h in levels:
            for threshold in (2, 3, 4):
                result[year, area, f"J+{h}", str(threshold)] = (
                    len(days), sum(levels[h][k] >= threshold for k in days))
print(len(common), len(result))

raw = git("9fb44c80ca8005c9e478a88e428ed10980d101fa",
          "docs/resultats/references/kpi_scenarios_q2_q3_2024_2025.csv")
rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
ref = {tuple(row[k] for k in ("annee", "territoire", "horizon", "seuil")):
       (int(row["jours_eligibles"]), int(row["jours_surveillance"])) for row in rows}
if len(rows) != 168 or len(ref) != 168 or result != ref:
    raise ValueError("Écart de clés ou de compteurs Q3")
print("168/168")
```
