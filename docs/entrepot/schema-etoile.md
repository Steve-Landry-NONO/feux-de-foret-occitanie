# Schéma en étoile — lecture et export

Le diagramme source est dans [schema-etoile.mmd](schema-etoile.mmd). Il sépare les deux tables de faits élémentaires (prévisions météo et événements BDIFF) des dimensions partagées (date, département, source, extraction). La couverture est un fait de contrôle de disponibilité, pas un événement feu.

La branche communale est présentée séparément : `dw.dim_commune` et `dw.ref_commune_movement` conservent les observations et les mouvements, mais ne sont pas reliées directement au fait BDIFF tant que le raccord historique à date n'est pas prouvé.

## Export SVG / PNG / PDF

Depuis la racine du dépôt, avec Node.js et Mermaid CLI installés :

```bash
npx --yes @mermaid-js/mermaid-cli -i docs/entrepot/schema-etoile.mmd -o docs/entrepot/schema-etoile.svg
npx --yes @mermaid-js/mermaid-cli -i docs/entrepot/schema-etoile.mmd -o docs/entrepot/schema-etoile.png
npx --yes @mermaid-js/mermaid-cli -i docs/entrepot/schema-etoile.mmd -o docs/entrepot/schema-etoile.pdf
```

Le fichier Mermaid reste la source modifiable et versionnée ; les exports sont des rendus reproductibles, pas des sources de vérité.
