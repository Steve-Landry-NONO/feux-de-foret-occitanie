"""Consolider les archives Météo des forêts en une table de prévisions (ticket #15).

Usage :
    python scripts/consolider_meteo.py FICHIER.csv.gz [...] [--sortie data/processed/meteo]

Entrée : archives brutes (couche brute, voir ingerer_brut.py). Sortie :
prevision_meteo.csv (une ligne par département, date de validité et échéance)
et prevision_meteo.manifest.json (empreintes des entrées et de la sortie).

La table n'est écrite que si les contrôles bloquants MDF réussissent ; sinon la
dernière version valide reste en place. Les mêmes entrées donnent les mêmes
octets : aucune date d'exécution n'est écrite. La colonne date des archives est
supposée être la date de référence Météo-France (MDF-10, non confirmé).

Codes de sortie : 0 écrit ou inchangé ; 1 refus ou échec.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import sys
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:  # permet « python scripts/consolider_meteo.py » depuis n'importe où
    sys.path.insert(0, str(RACINE))

from scripts.controler_qualite_mdf import controler, statut  # noqa: E402
from scripts.ingerer_brut import ecrire_atomique  # noqa: E402

SORTIE_PAR_DEFAUT = Path("data/processed/meteo")
COLONNES = ["departement", "date_reference", "horodatage_reference_utc", "echeance",
            "date_validite_calculee", "niveau", "fichier_source"]
HYPOTHESES = [
    "date_reference : date UTC de l'horodatage de la colonne date, supposée être la date de "
    "référence Météo-France (MDF-10 non confirmé)",
    "date_validite_calculee = date_reference + 1 jour pour J+1, + 2 jours pour J+2",
    "Départements hors Occitanie conservés au grain natif ; les contrôles MDF portent sur l'Occitanie",
]
ERREURS_LECTURE = (OSError, EOFError, ValueError, KeyError, zlib.error, csv.Error)
EMPREINTE = re.compile(r"[0-9a-f]{64}")
NIVEAUX = {"1", "2", "3", "4"}


def motifs_bloquants(r):
    """Règles MDF bloquantes en échec, d'après le rapport de controler_qualite_mdf."""
    regles = [
        (r["MDF-01_colonnes_manquantes"], "MDF-01 colonnes manquantes"),
        (r["lignes_occitanie"] == 0, "MDF-06 aucune ligne pour l'Occitanie"),
        (r["MDF-03_dates_invalides"], "MDF-03 dates invalides"),
        (r["MDF-04_doublons_dep_jour"], "MDF-04 doublons département × jour"),
        (r["MDF-05_niveau_j1_vides"] or r["MDF-05_niveau_j2_vides"], "MDF-05 niveau vide"),
        (r["MDF-05_niveau_j1_hors_domaine"] or r["MDF-05_niveau_j2_hors_domaine"],
         "MDF-05 niveau hors domaine 1 à 4"),
    ]
    return [texte for condition, texte in regles if condition]


def lire_archive(chemin):
    """(empreinte, lignes de prévision) d'une archive brute, ou ValueError."""
    contenu = Path(chemin).read_bytes()
    empreinte = hashlib.sha256(contenu).hexdigest()
    dossier = Path(chemin).parent.name
    if EMPREINTE.fullmatch(dossier) and dossier != empreinte:
        raise ValueError(f"empreinte du fichier différente de celle de son dossier brut ({Path(chemin).name})")
    texte = gzip.decompress(contenu).decode("utf-8-sig")
    entete = texte.splitlines()[0]
    sep = ";" if entete.count(";") > entete.count(",") else ","
    lignes = []
    for ligne in csv.DictReader(io.StringIO(texte), delimiter=sep):
        instant = datetime.fromisoformat(ligne["date"].strip().replace("Z", "+00:00"))
        instant = instant.astimezone(timezone.utc)
        departement = ligne["num_dep"].strip()
        departement = departement.zfill(2) if departement.isdigit() else departement.upper()
        for echeance in (1, 2):
            # Les contrôles MDF ne couvrent que l'Occitanie : le niveau est validé ici pour tous.
            if ligne[f"niveau_j{echeance}"].strip() not in NIVEAUX:
                raise ValueError(f"niveau hors domaine 1 à 4 : {ligne[f'niveau_j{echeance}']!r} "
                                 f"(département {departement})")
            lignes.append({
                "departement": departement,
                "date_reference": instant.date().isoformat(),
                "horodatage_reference_utc": instant.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "echeance": f"J+{echeance}",
                "date_validite_calculee": (instant.date() + timedelta(days=echeance)).isoformat(),
                "niveau": ligne[f"niveau_j{echeance}"].strip(),
                "fichier_source": Path(chemin).name,
            })
    return empreinte, lignes


def consolider(fichiers, sortie):
    """Consolide les archives ; renvoie {statut, motifs, lignes_sortie}."""
    sortie = Path(sortie)
    motifs, entrees, controles, toutes = [], [], [], []
    for chemin in fichiers:
        nom = Path(chemin).name
        try:
            rapport = controler(chemin, None)
            bloquants = motifs_bloquants(rapport)
            motifs += [f"{nom} : {m}" for m in bloquants]
            empreinte, lignes = lire_archive(chemin)
        except ERREURS_LECTURE as exc:
            motifs.append(f"{nom} : lecture impossible ({type(exc).__name__}: {exc})")
            continue
        controles.append({"fichier": nom, "statut": statut(rapport)})
        entrees.append({"fichier": nom, "sha256": empreinte, "lignes": len(lignes) // 2})
        toutes += lignes
    cles = [(x["departement"], x["date_validite_calculee"], x["echeance"]) for x in toutes]
    if len(cles) != len(set(cles)):
        motifs.append(f"doublon de clé (departement, date_validite_calculee, echeance) : "
                      f"{len(cles) - len(set(cles))}")
    if motifs:
        return {"statut": "ECHEC", "motifs": motifs, "lignes_sortie": None}

    toutes.sort(key=lambda x: (x["departement"], x["date_validite_calculee"], x["echeance"]))
    flux = io.StringIO(newline="")
    ecrivain = csv.DictWriter(flux, fieldnames=COLONNES, lineterminator="\n")
    ecrivain.writeheader()
    ecrivain.writerows(toutes)
    table = flux.getvalue().encode("utf-8")
    manifeste = json.dumps({
        "table": "prevision_meteo",
        "grain": "département × date de validité calculée × échéance",
        "cle": ["departement", "date_validite_calculee", "echeance"],
        "colonnes": COLONNES,
        "entrees": sorted(entrees, key=lambda e: (e["fichier"], e["sha256"])),
        "controles": sorted(controles, key=lambda c: c["fichier"]),
        "lignes_sortie": len(toutes),
        "sha256_sortie": hashlib.sha256(table).hexdigest(),
        "hypotheses": HYPOTHESES,
    }, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"

    ecrit = False
    for nom, contenu in (("prevision_meteo.csv", table), ("prevision_meteo.manifest.json", manifeste)):
        cible = sortie / nom
        if not cible.exists() or cible.read_bytes() != contenu:
            ecrire_atomique(cible, contenu)
            ecrit = True
    return {"statut": "ECRIT" if ecrit else "INCHANGE", "motifs": [], "lignes_sortie": len(toutes)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("fichiers", nargs="+", type=Path)
    p.add_argument("--sortie", type=Path, default=SORTIE_PAR_DEFAUT)
    a = p.parse_args(argv)
    try:
        resultat = consolider(a.fichiers, a.sortie)
    except OSError as exc:
        print(f"Consolidation interrompue : {type(exc).__name__} : {exc}", file=sys.stderr)
        return 1
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
    return 1 if resultat["statut"] == "ECHEC" else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
