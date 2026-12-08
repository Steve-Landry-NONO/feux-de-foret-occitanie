# Schéma conceptuel final — Feux de forêt Occitanie / SDIS 31

**Périmètre :** Occitanie, 13 départements, millésimes MDF 2024–2026 et COG 2024–2025.  
**Statut :** modèle décisionnel documenté ; les données BDIFF et la validité juridique à date restent des dépendances de recette.

## Finalité

Séparer les observations météorologiques, les événements feu recensés et les référentiels territoriaux. L'entrepôt conserve la provenance des extractions, les grains élémentaires, les couvertures et les versions historiques. Les KPI ne sont calculés qu'à partir des références explicitement promues.

## Schéma conceptuel

```mermaid
flowchart LR
  subgraph SOURCES["Sources et preuves"]
    MDF["Météo des forêts<br/>J+1 / J+2"]
    BDIFF["BDIFF<br/>événements type F"]
    COG["COG INSEE<br/>snapshots + mouvements"]
    REG["Référentiel départemental<br/>preuve région 76"]
  end

  subgraph CONTROLE["Contrôle des lots"]
    EXT["Extraction<br/>source × année × scope × SHA"]
    JOURNAL["Journal<br/>cible × SHA × cardinalités"]
    COVER["Couverture<br/>source × département × période"]
    REF["Référence sélectionnée"]
  end

  subgraph MODELE["Modèle décisionnel"]
    DATE["DIM_DATE"]
    DEP["DIM_DEPARTEMENT<br/>validité métier prouvée"]
    COMM["DIM_COMMUNE<br/>observations COG SCD2"]
    MOV["MOUVEMENTS COMMUNAUX<br/>DATE_EFF / avant-après"]
    FMDF["FAIT_PRÉVISION_DANGER<br/>extraction × département × date valide × échéance"]
    FBDIFF["FAIT_ÉVÉNEMENT_BDIFF<br/>événement × extraction"]
  end

  subgraph KPI["Restitution"]
    PAIR["Cohorte météo commune<br/>J+1 ∩ J+2"]
    Q3["Q3 — surveillance météo"]
    Q2["Q2 — croisement feu / danger<br/>si couverture BDIFF complète"]
  end

  MDF --> EXT
  BDIFF --> EXT
  COG --> EXT
  REG --> DEP
  EXT --> JOURNAL
  EXT --> COVER
  JOURNAL --> REF
  COVER --> REF
  REF --> FMDF
  REF --> FBDIFF
  COG --> COMM
  COG --> MOV
  DATE --> FMDF
  DATE --> FBDIFF
  DEP --> FMDF
  DEP --> FBDIFF
  FMDF --> PAIR
  PAIR --> Q3
  PAIR --> Q2
  FBDIFF --> Q2
  COVER --> Q2
```

La dimension communale et ses mouvements sont conservés comme référentiel historisé. Ils ne sont pas raccordés automatiquement aux faits BDIFF : le raccord à date doit prouver une correspondance unique et une validité métier adaptée.

## Grains de référence

| Objet conceptuel | Grain |
|---|---|
| Prévision météo | Extraction × département × date de validité × échéance |
| Ligne source météo | Extraction × numéro de ligne source × échéance |
| Événement BDIFF | Événement source × extraction |
| Jour feu agrégé | Département × date d'alerte |
| Couverture source | Extraction × département × période |
| Département | Code département × intervalle de validité métier prouvé |
| Observation communale | Code INSEE × millésime COG |
| Mouvement communal | Extraction × ligne de mouvement, avec DATE_EFF et relation avant/après |
| Journal de chargement | Extraction × table cible |

## Règles conceptuelles

1. **Une ligne source MDF peut produire deux faits** : J+1 et J+2, sans confondre numéro de ligne et échéance.
2. **La cohorte Q3 est l'intersection météo** : une journée départementale n'entre dans la comparaison que si les deux horizons existent pour la même extraction, le même département et la même date valide.
3. **Q3 ne dépend pas de BDIFF** : les jours de surveillance météo restent calculables lorsque les prévisions sont disponibles.
4. **Q2 dépend de BDIFF** : sans couverture complète, numérateur et dénominateur Q2 sont NULL. Une absence de données n'est jamais transformée en zéro.
5. **Un zéro feu suppose une couverture** : un zéro recensé n'est interprétable que sur une période et un département explicitement couverts.
6. **Observation et validité juridique sont distinctes** : les snapshots COG indiquent ce qui a été observé à un millésime ; un mouvement daté ou une preuve officielle distincte est nécessaire pour dater une validité métier.
7. **Les références sont des photographies** : une extraction complète, chargée, réconciliée et couverte est promue atomiquement ; les versions précédentes restent historisées.

## Limites de décision

- MDF-10 (interprétation de `date` versus `Reference_time`) reste une hypothèse métier.
- Les comparaisons Q3 2024–2025 ont une preuve indépendante de concordance ; les 84 clés 2026 sont présentes en SQL mais n'ont pas de CSV historique 2026 de comparaison.
- La couverture BDIFF réelle et les droits de publication restent à confirmer.
- Les indicateurs de surveillance sont des proxys de journées météo, pas des coûts financiers ni des engagements opérationnels SDIS.
- Les données IGN/SDIS non disponibles ne sont pas simulées.
