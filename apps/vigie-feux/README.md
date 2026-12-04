# Vigie Feux AI — Geo Explorer
Ticket #57, PR #58 draft. Assistance ChatGPT; revue humaine indépendante requise. Démonstrateur pédagogique, pas de guidage opérationnel.

## Démarrage reproductible
Node 24 (Windows validé auparavant), package-lock versionné.
```powershell
npm.cmd ci
npm.cmd test
npm.cmd run build
npm.cmd run dev
```
Ouvrir http://127.0.0.1:5173. Ne pas réinstaller si les dépendances sont déjà disponibles et inchangées.
CI frontend dédiée : npm ci, tests, build; navigateur à qualifier séparément.

## Géomatique
Python 3.11, environnement isolé .venv-geo, dépendances figées dans geomatics/requirements.txt. Windows pip 24.0 : --use-feature=truststore si certificats Windows requis, sans désactivation TLS.
Acquérir le GeoJSON API Géo et le CSV forestier candidat #56 dans geomatics/work (non versionné). Vérifier statut HTTP, JSON, empreinte, date, droits et millésime.
```powershell
.\.venv-geo\Scripts\python.exe geomatics/qualify_geo.py geomatics/work/communes31.geojson geomatics/work/surfaces.csv --output geomatics/work/rapport.json
```
Le résultat PASS_STRUCTURE_ONLY ne prouve ni équivalence géométrique ni millésime compatible.

## Recette
V0.1.2 : fonds OSM et IGN visibles selon recette Windows antérieure; 586 entités reçues, rendu communal FAIL. V0.1.3 : diagnostic synthétique, recentrage, logs et contrôle cardinalité/unicité; build et navigateur à vérifier. Activer le mode synthétique puis le désactiver pour tester les données réelles. Un événement de chargement ne prouve pas le rendu. Voir docs/produit/RECETTE_GEOSPATIALE.md et PRODUCT_STATUS.md.
Environnement distant : API Géo DNS bloqué; Windows : pip truststore réussi, curl Schannel révocation bloquée, téléchargement navigateur à vérifier. Les sources restent candidates, droits et millésimes non qualifiés. Aucun KPI ni BDIFF ni modification entrepôt.
