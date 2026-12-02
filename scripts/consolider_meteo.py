"""Normaliser les archives Météo des forêts en table Staging de prévisions (tickets #38, #15).

Usage :
    python scripts/consolider_meteo.py FICHIER.csv.gz [...] [--zone-brute data/raw]
                                       [--sortie data/processed/meteo]

Entrée : copies de la couche brute (voir ingerer_brut.py). Chacune doit être
promouvable : dans <zone-brute>/<source>/<sha256>/, d'empreinte conforme à son
dossier, et chargée avec une intégrité CONFORME. Une entrée NON_CONTROLEE est refusée.

Sortie (grain natif : département × date de validité calculée × échéance) :
    prevision_meteo.csv            table normalisée, date d'origine et extraction conservées
    prevision_meteo.manifest.json  lignage (empreintes) et métriques du lot
    _rejets/dernier_rejet.json     rejets du dernier lot refusé (supprimé après un lot valide)

La table n'est écrite que si toutes les portes réussissent : promotion, contrôles
bloquants MDF, validité de chaque ligne, unicité de la clé. Sinon la dernière
version valide reste en place et seul le rapport de rejets est écrit. Une valeur
absente n'est jamais convertie en zéro : elle est rejetée. Les mêmes entrées donnent
les mêmes octets ; aucune date d'exécution n'est écrite. La colonne date des archives
est supposée être la date de référence Météo-France (MDF-10, non confirmé).

Codes de sortie : 0 écrit ou inchangé ; 1 refus ou échec.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import sys
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:  # permet « python scripts/consolider_meteo.py » depuis n'importe où
    sys.path.insert(0, str(RACINE))

from scripts.controler_qualite_mdf import controler, statut  # noqa: E402
from scripts.ingerer_brut import (ZONE_PAR_DEFAUT, VerrouPris, controler_promotion,  # noqa: E402
                                  decrire_erreur, ecrire_atomique, verrou_dossier)

SORTIE_PAR_DEFAUT = Path("data/processed/meteo")
RAPPORT_REJETS = Path("_rejets") / "dernier_rejet.json"
COLONNES = ["departement", "date_source", "date_reference", "horodatage_reference_utc",
            "echeance", "date_validite_calculee", "niveau", "fichier_source", "sha256_source"]
HYPOTHESES = [
    "date_source : valeur d'origine de la colonne date, conservée telle quelle",
    "date_reference : date UTC de l'horodatage de la colonne date, supposée être la date de "
    "référence Météo-France (MDF-10 non confirmé)",
    "date_validite_calculee = date_reference + 1 jour pour J+1, + 2 jours pour J+2",
    "Départements hors Occitanie conservés au grain natif ; les contrôles MDF portent sur l'Occitanie",
    "Un niveau absent ou hors domaine 1 à 4 est rejeté, jamais converti en zéro",
]
ERREURS_LECTURE = (OSError, EOFError, ValueError, KeyError, zlib.error, csv.Error)
NIVEAUX = ("1", "2", "3", "4")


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
    """(empreinte, lignes de prévision, rejets, lignes source) d'une archive brute.

    Chaque ligne source invalide est listée dans les rejets, sans arrêter la lecture,
    pour que le rapport soit complet. Une erreur de structure lève une exception.
    """
    contenu = Path(chemin).read_bytes()
    empreinte = hashlib.sha256(contenu).hexdigest()
    nom = Path(chemin).name
    texte = gzip.decompress(contenu).decode("utf-8-sig")
    entete = texte.splitlines()[0]
    sep = ";" if entete.count(";") > entete.count(",") else ","
    lecteur = csv.DictReader(io.StringIO(texte), delimiter=sep)
    lignes, rejets, nb_source = [], [], 0
    for ligne in lecteur:
        nb_source += 1
        departement = ligne["num_dep"].strip()
        departement = departement.zfill(2) if departement.isdigit() else departement.upper()
        brut = ligne["date"]

        def rejeter(champ, valeur, motif):
            rejets.append({"fichier": nom, "sha256": empreinte, "ligne": lecteur.line_num,
                           "departement": departement, "champ": champ, "valeur": valeur,
                           "motif": motif})
        try:
            instant = datetime.fromisoformat(brut.strip().replace("Z", "+00:00"))
            if instant.tzinfo is None:
                raise ValueError("fuseau absent")
            instant = instant.astimezone(timezone.utc)
        except (ValueError, AttributeError):
            rejeter("date", brut, "date absente, illisible ou sans fuseau")
            instant = None
        niveaux = {}
        for echeance in (1, 2):
            champ = f"niveau_j{echeance}"
            valeur = (ligne[champ] or "").strip()
            if valeur == "":
                rejeter(champ, "", "niveau absent : jamais converti en zéro")
            elif valeur not in NIVEAUX:
                rejeter(champ, valeur, "niveau hors domaine 1 à 4")
            niveaux[echeance] = valeur
        if instant is None or any(v not in NIVEAUX for v in niveaux.values()):
            continue
        for echeance in (1, 2):
            lignes.append({
                "departement": departement,
                "date_source": brut,
                "date_reference": instant.date().isoformat(),
                "horodatage_reference_utc": instant.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "echeance": f"J+{echeance}",
                "date_validite_calculee": (instant.date() + timedelta(days=echeance)).isoformat(),
                "niveau": niveaux[echeance],
                "fichier_source": nom,
                "sha256_source": empreinte,
            })
    return empreinte, lignes, rejets, nb_source


def metriques(lignes, lignes_source):
    dates = sorted({x["date_reference"] for x in lignes})
    return {
        "lignes_source": lignes_source,
        "lignes_sortie": len(lignes),
        "departements": len({x["departement"] for x in lignes}),
        "date_reference_min": dates[0] if dates else None,
        "date_reference_max": dates[-1] if dates else None,
        "niveaux": {e: {n: sum(1 for x in lignes if x["echeance"] == e and x["niveau"] == n)
                        for n in NIVEAUX} for e in ("J+1", "J+2")},
    }


def ecrire_si_different(cible, contenu):
    if cible.exists() and cible.read_bytes() == contenu:
        return False
    ecrire_atomique(cible, contenu)
    return True


def json_stable(objet):
    return json.dumps(objet, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"


def consolider(fichiers, sortie, zone_brute=ZONE_PAR_DEFAUT):
    """Normalise les archives ; renvoie {statut, motifs, rejets, lignes_sortie}.

    Le verrou <sortie>/.verrou est tenu de la lecture à la publication complète
    (table, manifeste, rapport de rejets) : deux exécutions ne se mélangent pas.
    Verrou déjà pris : VerrouPris, rien n'est écrit.
    """
    with verrou_dossier(sortie):
        return _consolider(fichiers, Path(sortie), zone_brute)


def _consolider(fichiers, sortie, zone_brute):
    motifs, entrees, controles, toutes, rejets, lignes_source = [], [], [], [], [], 0
    for chemin in fichiers:
        nom = Path(chemin).name
        try:
            controler_promotion(chemin, zone_brute)
            rapport = controler(chemin, None)
            motifs += [f"{nom} : {m}" for m in motifs_bloquants(rapport)]
            empreinte, lignes, rejets_fichier, nb_source = lire_archive(chemin)
        except ERREURS_LECTURE as exc:
            motifs.append(f"{nom} : refus ou lecture impossible ({decrire_erreur(exc)})")
            continue
        rejets += rejets_fichier
        lignes_source += nb_source
        controles.append({"fichier": nom, "statut": statut(rapport)})
        entrees.append({"fichier": nom, "sha256": empreinte, "lignes": nb_source})
        toutes += lignes
    if rejets:
        motifs.append(f"{len(rejets)} ligne(s) source rejetée(s), voir {RAPPORT_REJETS.as_posix()}")
    cles = [(x["departement"], x["date_validite_calculee"], x["echeance"]) for x in toutes]
    if len(cles) != len(set(cles)):
        motifs.append(f"doublon de clé (departement, date_validite_calculee, echeance) : "
                      f"{len(cles) - len(set(cles))}")
    rapport_rejets = sortie / RAPPORT_REJETS
    if motifs:
        # Seul le rapport de rejets est écrit : la dernière version valide n'est pas touchée.
        ecrire_si_different(rapport_rejets, json_stable({
            "statut": "ECHEC",
            "motifs": sorted(motifs),
            "entrees": sorted(entrees, key=lambda e: (e["fichier"], e["sha256"])),
            "rejets": sorted(rejets, key=lambda r: (r["fichier"], r["ligne"], r["champ"])),
        }))
        return {"statut": "ECHEC", "motifs": motifs, "rejets": len(rejets), "lignes_sortie": None}

    toutes.sort(key=lambda x: (x["departement"], x["date_validite_calculee"], x["echeance"]))
    flux = io.StringIO(newline="")
    ecrivain = csv.DictWriter(flux, fieldnames=COLONNES, lineterminator="\n")
    ecrivain.writeheader()
    ecrivain.writerows(toutes)
    table = flux.getvalue().encode("utf-8")
    manifeste = json_stable({
        "table": "prevision_meteo",
        "grain": "département × date de validité calculée × échéance",
        "cle": ["departement", "date_validite_calculee", "echeance"],
        "colonnes": COLONNES,
        "entrees": sorted(entrees, key=lambda e: (e["fichier"], e["sha256"])),
        "controles": sorted(controles, key=lambda c: c["fichier"]),
        "lignes_sortie": len(toutes),
        "sha256_sortie": hashlib.sha256(table).hexdigest(),
        "metriques": metriques(toutes, lignes_source),
        "hypotheses": HYPOTHESES,
    })
    ecrit = False
    for nom, contenu in (("prevision_meteo.csv", table), ("prevision_meteo.manifest.json", manifeste)):
        ecrit = ecrire_si_different(sortie / nom, contenu) or ecrit
    rapport_rejets.unlink(missing_ok=True)
    return {"statut": "ECRIT" if ecrit else "INCHANGE", "motifs": [], "rejets": 0,
            "lignes_sortie": len(toutes)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("fichiers", nargs="+", type=Path)
    p.add_argument("--zone-brute", type=Path, default=ZONE_PAR_DEFAUT,
                   help="couche brute dont les entrées doivent être promouvables")
    p.add_argument("--sortie", type=Path, default=SORTIE_PAR_DEFAUT)
    a = p.parse_args(argv)
    try:
        resultat = consolider(a.fichiers, a.sortie, a.zone_brute)
    except (OSError, VerrouPris) as exc:
        print(f"Consolidation interrompue : {decrire_erreur(exc)}", file=sys.stderr)
        return 1
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
    return 1 if resultat["statut"] == "ECHEC" else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
