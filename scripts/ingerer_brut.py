"""Charger des fichiers dans la couche brute, avec journal et idempotence (ticket #15).

Usage :
    python scripts/ingerer_brut.py FICHIER [...] --source NOM [--manifeste manifest.json]

Le script ne télécharge rien et ne modifie pas les fichiers d'entrée. Il copie
chaque fichier à l'identique dans <zone>/<source>/<sha256>/ et ajoute une ligne
à <zone>/_journal/chargements.jsonl. Il ne contrôle pas le contenu métier.

Manifestes acceptés (un seul format par fichier, sinon refus) :
    - {"extractions": [{"fichier": ..., "sha256": ...}]}  (MDF, BDIFF)
    - {"sorties_sha256": {"nom.csv": "<sha256>"}}         (COG INSEE, adaptateur)

Garde-fous : le journal est validé ligne par ligne (schéma, pas seulement JSON) ;
un verrou <zone>/_journal/.verrou sérialise les chargements ; seule une entrée au
statut CONFORME peut être promue vers la couche suivante (controler_promotion).

Codes de sortie : 0 conforme ; 1 rejet, échec, verrou pris ou entrée invalide ;
2 chargé sans contrôle d'intégrité (aucun manifeste) : non promouvable.
"""
import argparse
import contextlib
import hashlib
import json
import os
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

ZONE_PAR_DEFAUT = Path("data/raw")
NOM_SOURCE = re.compile(r"[a-z0-9][a-z0-9_-]*")
EMPREINTE = re.compile(r"[0-9a-f]{64}")
IDENTIFIANT = re.compile(r"[0-9a-f]{32}")
CHAMPS = ("id_chargement", "horodatage_utc", "source", "fichier", "sha256", "octets",
          "statut", "integrite", "motif", "chemin_brut")
STATUTS = {"CHARGE", "DEJA_PRESENT", "REJETE", "ECHEC"}
INTEGRITES = {"CONFORME", "ECHEC", "NON_CONTROLEE"}


class VerrouPris(RuntimeError):
    """Un autre chargement est en cours, ou un verrou orphelin est présent."""


def decrire_erreur(exc):
    """Texte d'erreur sans chemin local : seul le nom du fichier concerné est conservé."""
    if isinstance(exc, OSError):
        nom = Path(str(exc.filename)).name if exc.filename else None
        texte = f"{type(exc).__name__} : {exc.strerror or exc}"
        return f"{texte} ({nom})" if nom else texte
    return f"{type(exc).__name__} : {exc}"


def chemin_journal(zone):
    return Path(zone) / "_journal" / "chargements.jsonl"


def _objet_sans_cle_repetee(paires):
    cles = [cle for cle, _ in paires]
    repetees = sorted({cle for cle in cles if cles.count(cle) > 1})
    if repetees:
        raise ValueError("clé répétée : " + ", ".join(repr(cle) for cle in repetees))
    return dict(paires)


def lire_json(texte):
    """json.loads qui refuse une clé répétée dans n'importe quel objet (sinon la dernière gagne)."""
    return json.loads(texte, object_pairs_hook=_objet_sans_cle_repetee)


def valider_ligne(ligne, numero):
    """Refuse toute ligne de journal qui n'a pas le schéma attendu (ValueError)."""
    def refus(raison):
        raise ValueError(f"journal ligne {numero} : {raison}")

    if not isinstance(ligne, dict) or set(ligne) != set(CHAMPS):
        refus("champs différents de ceux attendus")
    if not isinstance(ligne["id_chargement"], str) or not IDENTIFIANT.fullmatch(ligne["id_chargement"]):
        refus("id_chargement invalide")
    try:
        if datetime.fromisoformat(ligne["horodatage_utc"]).tzinfo is None:
            refus("horodatage_utc sans fuseau")
    except (TypeError, ValueError):
        refus("horodatage_utc invalide")
    if not isinstance(ligne["source"], str) or not NOM_SOURCE.fullmatch(ligne["source"]):
        refus("source invalide")
    nom = ligne["fichier"]
    if not isinstance(nom, str) or not nom or nom in (".", "..") or "/" in nom or "\\" in nom:
        refus("fichier doit être un nom sans chemin")
    sha = ligne["sha256"]
    if sha is not None and not (isinstance(sha, str) and EMPREINTE.fullmatch(sha)):
        refus("sha256 invalide")
    octets = ligne["octets"]
    if octets is not None and (isinstance(octets, bool) or not isinstance(octets, int) or octets < 0):
        refus("octets invalide")
    # isinstance d'abord : « liste in ensemble » lèverait TypeError (non hachable), pas un refus.
    if not isinstance(ligne["statut"], str) or ligne["statut"] not in STATUTS:
        refus("statut inconnu")
    if not isinstance(ligne["integrite"], str) or ligne["integrite"] not in INTEGRITES:
        refus("integrite inconnue")
    if ligne["motif"] is not None and not isinstance(ligne["motif"], str):
        refus("motif invalide")
    chemin = ligne["chemin_brut"]
    if chemin is not None:
        if sha is None or chemin != f"{ligne['source']}/{sha}/{nom}":
            refus("chemin_brut différent de <source>/<sha256>/<fichier>")
    if ligne["statut"] in ("CHARGE", "DEJA_PRESENT"):
        if sha is None or octets is None or chemin is None or ligne["integrite"] == "ECHEC":
            refus("un chargement réussi exige empreinte, taille, chemin et intégrité non en échec")
    elif not ligne["motif"]:
        refus("un rejet ou un échec exige un motif")
    return ligne


def lire_journal(zone):
    """Lignes validées du journal. Une ligne illisible ou invalide lève ValueError.

    Une dernière ligne sans fin de ligne et non lisible est une écriture interrompue :
    elle n'est pas un enregistrement et est ignorée (ingerer l'isole avant d'écrire).
    """
    chemin = chemin_journal(zone)
    if not chemin.exists():
        return []
    # Découpage sur les octets : une écriture coupée au milieu d'un caractère UTF-8 ne doit
    # pas empêcher de lire les lignes valides qui précèdent.
    morceaux = chemin.read_bytes().split(b"\n")
    queue = morceaux.pop()  # b"" si le fichier se termine par une fin de ligne
    if queue:
        try:
            json.loads(queue.decode("utf-8"))
            morceaux.append(queue)
        except ValueError:  # JSON tronqué ou UnicodeDecodeError : écriture interrompue
            pass
    lignes = []
    for numero, brut in enumerate(morceaux, 1):
        try:
            texte = brut.decode("utf-8")
        except UnicodeDecodeError:
            raise ValueError(f"journal ligne {numero} : octets non UTF-8") from None
        try:
            ligne = lire_json(texte)
        except json.JSONDecodeError:
            raise ValueError(f"journal ligne {numero} : JSON illisible") from None
        except ValueError as exc:
            raise ValueError(f"journal ligne {numero} : {exc}") from None
        lignes.append(valider_ligne(ligne, numero))
    return lignes


def reparer_fin_de_journal(zone):
    """Isole une dernière ligne tronquée (coupure pendant l'écriture) avant tout ajout."""
    chemin = chemin_journal(zone)
    if not chemin.exists():
        return
    brut = chemin.read_bytes()
    if not brut or brut.endswith(b"\n"):
        return
    debut = brut.rfind(b"\n") + 1
    fin = brut[debut:]
    try:
        json.loads(fin.decode("utf-8"))
        with chemin.open("ab") as f:  # ligne complète à qui il manque seulement la fin de ligne
            f.write(b"\n")
        return
    except ValueError:
        pass
    with (chemin.parent / "fragments_interrompus.txt").open("ab") as f:
        f.write(fin + b"\n")
    with chemin.open("r+b") as f:
        f.truncate(debut)


def verrou(zone):
    """Un seul chargement à la fois dans cette zone (verrou <zone>/_journal/.verrou)."""
    return verrou_dossier(chemin_journal(zone).parent)


@contextlib.contextmanager
def verrou_dossier(dossier):
    """Verrou exclusif <dossier>/.verrou. Un verrou existant n'est jamais supprimé automatiquement.

    Réutilisable par toute étape qui publie dans un dossier (Staging) : tenu pendant
    toute la publication, libéré en cas de succès comme d'erreur.
    """
    chemin = Path(dossier) / ".verrou"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    try:
        descripteur = os.open(chemin, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except (FileExistsError, PermissionError) as exc:
        if isinstance(exc, PermissionError) and os.name != "nt":
            raise
        raise VerrouPris(
            f"verrou présent ({chemin.parent.name}/.verrou) : une autre exécution est en cours. "
            "S'il est orphelin, vérifier qu'aucun chargement ne tourne puis supprimer ce fichier."
        ) from None
    try:
        os.write(descripteur, f"pid {os.getpid()}\n".encode("ascii"))
    finally:
        os.close(descripteur)
    try:
        yield
    finally:
        chemin.unlink(missing_ok=True)


def ecrire_atomique(destination, contenu):
    """Le fichier final est complet ou absent."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    partiel = destination.with_name(destination.name + ".partiel")
    try:
        partiel.write_bytes(contenu)
        os.replace(partiel, destination)
    finally:
        partiel.unlink(missing_ok=True)


def ingerer(fichier, source, zone, attendu=None, motif_rejet=None):
    """Charge un fichier et renvoie la ligne ajoutée au journal."""
    if not NOM_SOURCE.fullmatch(source):
        raise ValueError(f"Nom de source invalide : {source!r}")
    fichier, zone = Path(fichier), Path(zone)
    with verrou(zone):
        reparer_fin_de_journal(zone)
        historique = lire_journal(zone)
        # Seul le nom du fichier est conservé : aucun chemin personnel dans le journal.
        ligne = {"id_chargement": uuid.uuid4().hex,
                 "horodatage_utc": datetime.now(timezone.utc).isoformat(),
                 "source": source, "fichier": fichier.name,
                 "sha256": None, "octets": None,
                 "statut": None, "integrite": "NON_CONTROLEE",
                 "motif": None, "chemin_brut": None}
        try:
            contenu = fichier.read_bytes()
            empreinte = hashlib.sha256(contenu).hexdigest()
            ligne.update(sha256=empreinte, octets=len(contenu))
            if attendu:
                ligne["integrite"] = "CONFORME" if attendu == empreinte else "ECHEC"
            if motif_rejet:
                ligne.update(statut="REJETE", motif=motif_rejet)
            elif not contenu:
                ligne.update(statut="REJETE", motif="fichier vide")
            elif ligne["integrite"] == "ECHEC":
                ligne.update(statut="REJETE", motif="empreinte différente de l'empreinte attendue")
            else:
                copier(ligne, contenu, zone, historique)
        except OSError as exc:
            ligne.update(statut="ECHEC", motif=decrire_erreur(exc))
        journal = chemin_journal(zone)
        journal.parent.mkdir(parents=True, exist_ok=True)
        with journal.open("a", encoding="utf-8", newline="\n") as sortie:
            sortie.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    return ligne


def copier(ligne, contenu, zone, historique):
    relatif = PurePosixPath(ligne["source"], ligne["sha256"], ligne["fichier"])
    destination = zone / relatif
    if destination.exists():
        if destination.read_bytes() != contenu:
            ligne.update(statut="ECHEC", motif="copie brute altérée ; non écrasée",
                         chemin_brut=str(relatif))
            return
        deja = any(h["statut"] == "CHARGE" and h["chemin_brut"] == str(relatif)
                   for h in historique)
        ligne["statut"] = "DEJA_PRESENT" if deja else "CHARGE"
        if not deja:
            ligne["motif"] = "reprise : copie présente sans ligne de journal"
    else:
        ecrire_atomique(destination, contenu)
        ligne["statut"] = "CHARGE"
    ligne["chemin_brut"] = str(relatif)


def controler_promotion(chemin, zone):
    """Empreinte d'une entrée brute promouvable vers Staging, ou ValueError.

    Conditions : la copie est dans <zone>/<source>/<sha256>/<fichier>, son contenu a
    bien cette empreinte, et le journal la déclare chargée avec une intégrité
    CONFORME. Une entrée NON_CONTROLEE n'est jamais promue automatiquement.
    """
    zone = Path(zone)
    try:
        parties = Path(chemin).resolve().relative_to(zone.resolve()).parts
    except ValueError:
        raise ValueError("fichier hors de la couche brute") from None
    if len(parties) != 3 or not NOM_SOURCE.fullmatch(parties[0]) or not EMPREINTE.fullmatch(parties[1]):
        raise ValueError("fichier hors de l'arborescence <source>/<sha256>/<fichier>")
    relatif = "/".join(parties)
    try:
        empreinte = hashlib.sha256(Path(chemin).read_bytes()).hexdigest()
    except OSError as exc:
        raise ValueError(f"copie brute illisible : {decrire_erreur(exc)}") from None
    if empreinte != parties[1]:
        raise ValueError(f"copie brute altérée : {relatif}")
    lignes = [l for l in lire_journal(zone)
              if l["chemin_brut"] == relatif and l["statut"] in ("CHARGE", "DEJA_PRESENT")]
    if not lignes:
        raise ValueError(f"aucun chargement journalisé pour {relatif}")
    if not any(l["integrite"] == "CONFORME" for l in lignes):
        raise ValueError(f"intégrité NON_CONTROLEE : promotion vers Staging interdite ({relatif})")
    return empreinte


def _empreinte_attendue(valeur, nom, autoriser_absente):
    if valeur is None and autoriser_absente:
        return None
    if not isinstance(valeur, str) or not EMPREINTE.fullmatch(valeur.lower()):
        raise ValueError(f"manifeste : empreinte SHA-256 invalide pour {nom!r}")
    return valeur.lower()


def lire_manifeste(chemin):
    """{nom de fichier: sha256 ou None}. Refuse les manifestes ambigus ou invalides.

    Formats : « extractions » (MDF, BDIFF) ou « sorties_sha256 » (COG INSEE).
    Les deux ensemble, aucun des deux, un nom répété (même dans des dossiers
    différents) ou une empreinte qui n'est pas un SHA-256 hexadécimal sont refusés.
    """
    try:
        racine = lire_json(Path(chemin).read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        raise ValueError("manifeste : JSON illisible") from None
    except ValueError as exc:  # clé répétée
        raise ValueError(f"manifeste : {exc}") from None
    if not isinstance(racine, dict):
        raise ValueError("manifeste : un objet JSON est attendu")
    formats = [cle for cle in ("extractions", "sorties_sha256") if cle in racine]
    if len(formats) != 1:
        raise ValueError("manifeste : exactement un format attendu, « extractions » "
                         "ou « sorties_sha256 »")
    if formats[0] == "extractions":
        if not isinstance(racine["extractions"], list):
            raise ValueError("manifeste : « extractions » doit être une liste")
        paires = []
        for entree in racine["extractions"]:
            if not isinstance(entree, dict) or not isinstance(entree.get("fichier"), str):
                raise ValueError("manifeste : chaque extraction doit être un objet avec « fichier »")
            paires.append((entree["fichier"], entree.get("sha256"), True))
    else:
        sorties = racine["sorties_sha256"]
        if not isinstance(sorties, dict):
            raise ValueError("manifeste : « sorties_sha256 » doit être un objet")
        paires = [(nom, empreinte, False) for nom, empreinte in sorties.items()]
    resultat = {}
    for fichier, empreinte, autoriser_absente in paires:
        nom = PurePosixPath(fichier.replace("\\", "/")).name
        if not nom:
            raise ValueError("manifeste : nom de fichier vide")
        if nom in resultat:
            raise ValueError(f"manifeste ambigu : {nom!r} apparaît plusieurs fois")
        resultat[nom] = _empreinte_attendue(empreinte, nom, autoriser_absente)
    return resultat


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("fichiers", nargs="+", type=Path)
    p.add_argument("--source", required=True, help="ex. meteo_des_forets, bdiff")
    p.add_argument("--manifeste", type=Path, help="manifeste contenant les empreintes attendues")
    p.add_argument("--zone", type=Path, default=ZONE_PAR_DEFAUT)
    a = p.parse_args(argv)
    try:
        manifeste = None if a.manifeste is None else lire_manifeste(a.manifeste)
        resultats = []
        for fichier in a.fichiers:
            attendu = motif = None
            if manifeste is not None:
                attendu = manifeste.get(fichier.name)
                if not attendu:
                    motif = "aucune empreinte pour ce fichier dans le manifeste"
            resultats.append(ingerer(fichier, a.source, a.zone, attendu, motif))
    except (OSError, ValueError, VerrouPris) as exc:
        print(f"Chargement interrompu : {decrire_erreur(exc)}", file=sys.stderr)
        return 1
    print(json.dumps(resultats, ensure_ascii=False, indent=2))
    if any(r["statut"] in ("REJETE", "ECHEC") for r in resultats):
        return 1
    return 2 if any(r["integrite"] == "NON_CONTROLEE" for r in resultats) else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
