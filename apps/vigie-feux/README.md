# Vigie Feux AI — Geo Explorer v0.1
Ticket #57. Contribution de coordination assistée par ChatGPT ; revue humaine indépendante requise.
## Démarrage
Node 22, accès npm et fournisseurs HTTPS nécessaires.
```sh
cd apps/vigie-feux
npm install
npm run build
npm run dev
```
Ouvrir http://127.0.0.1:5173. Ne pas utiliser en intervention réelle.
Le statut « Non qualifié — aperçu » signifie uniquement que le moteur a signalé un événement de chargement, pas une preuve de rendu ou de disponibilité exhaustive. Les sources sont candidates ; usage ponctuel de test uniquement, aucune redistribution. Vérifier conditions OSM, IGN et API Géo avant diffusion.
## Recette 04/12/2026
| Contrôle | Statut | Preuve / limite |
|---|---|---|
| GEO-01 | BLOCKED | curl vers tile.openstreetmap.org : erreur 6 DNS |
| GEO-02 | BLOCKED | curl GetCapabilities data.geopf.fr : erreur 6 DNS |
| GEO-03 | NOT_RUN | Relief non implémenté dans cet incrément |
| GEO-04 | BLOCKED | curl API Géo : erreur 28 résolution après 5 s |
| GEO-05 | NOT_RUN | PR #56 candidate, aucune jointure effectuée |
| GEO-06 | BLOCKED | curl archive-api.open-meteo.com : erreur 28 résolution après 5 s |
| GEO-07 | NOT_RUN | Animation non implémentée |
| GEO-08 | NOT_RUN | Satellite non implémenté |
| GEO-09 | NOT_RUN | Liens et attributions provisoires, droits et millésimes non qualifiés |
| GEO-10 | BLOCKED | registre npm erreur 6 DNS ; compilation et navigateur non exécutés |
## Acceptation suivante
Installer les dépendances, générer et versionner le lockfile, compiler sans erreur, vérifier les deux fonds, erreurs réseau, sélection territoriale, activation/désactivation des communes et sélection d'un polygone. Mesurer temps de chargement, erreurs console, contrôler les attributions et les codes COG à date. Aucun KPI ni donnée BDIFF, aucun changement de l'entrepôt ou des chargeurs.
