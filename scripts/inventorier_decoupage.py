"""Inventorier les fichiers d'une PR à découper et vérifier les branches de lot (tickets #37, #12).

Usage :
    python scripts/inventorier_decoupage.py --plan docs/pipeline/plan-decoupage-pr3.json \
        [--sortie inventaire.csv] [--verifier-branche BRANCHE --lot LOT [--integration origin/main]]

Le plan FIGE la base et la source de l'inventaire (SHA complets) : l'avancée des branches ne change
pas le classement. Pour chaque fichier ajouté ou modifié, l'inventaire donne : chemin, statut Git,
blob source, taille, dernier commit, auteurs, lot, décision et raison. Un fichier non classé, classé
deux fois, une règle sans effet ou une suppression faite par la source sont des erreurs.

Décisions : REPRENDRE (blob identique à la source), ADAPTER (modification déclarée),
EXCLURE ou REPORTER (ne doit pas entrer dans une branche de lot).

--verifier-branche contrôle UNE branche pour UN lot, par rapport à la branche d'intégration :
- tous les fichiers REPRENDRE et ADAPTER du lot sont présents (blob identique pour REPRENDRE) ;
- la branche n'apporte aucun autre fichier que ceux-là et ceux que le plan autorise pour ce lot
  (plan["lots"][LOT]["autorises"], chemins exacts) ;
- elle ne supprime aucun fichier.

Codes de sortie : 0 conforme ; 1 plan invalide ou problème détecté. Sortie CSV
déterministe, sans chemin local ni horodatage.
"""
import argparse
import csv
import fnmatch
import io
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

DECISIONS = {"REPRENDRE", "ADAPTER", "EXCLURE", "REPORTER"}
COLONNES = ["chemin", "statut", "blob_source", "octets", "commit_source", "auteurs",
            "lot", "decision", "raison"]
SHA_COMPLET = re.compile(r"[0-9a-f]{40}")
PORTEES = ("REPRENDRE", "ADAPTER")


def git(depot, *args):
    r = subprocess.run(["git", "-C", str(depot), "-c", "core.quotepath=off", *args],
                       capture_output=True)
    if r.returncode != 0:
        raise ValueError(f"git {args[0]} a échoué : {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout.decode("utf-8")


def fichiers_modifies(depot, base, source):
    """{chemin: statut} des fichiers ajoutés, modifiés ou supprimés de BASE à SOURCE."""
    morceaux = git(depot, "diff", "--name-status", "-z", "--no-renames", f"{base}...{source}").split("\0")
    morceaux.pop()  # fin de flux
    return {morceaux[i + 1]: morceaux[i] for i in range(0, len(morceaux), 2)}


def valider_plan(plan):
    if not isinstance(plan, dict):
        raise ValueError("plan : objet JSON attendu")
    for champ in ("base_sha", "source_sha"):
        if not isinstance(plan.get(champ), str) or not SHA_COMPLET.fullmatch(plan[champ]):
            raise ValueError(f"plan : « {champ} » doit être un SHA complet (40 caractères), pas une branche")
    lots = plan.get("lots", {})
    if not isinstance(lots, dict) or not all(
            isinstance(v, dict) and isinstance(v.get("autorises"), list) for v in lots.values()):
        raise ValueError("plan : « lots » associe chaque lot à une liste « autorises »")
    regles = plan.get("regles")
    if not isinstance(regles, list) or not regles:
        raise ValueError("plan : une liste « regles » non vide est attendue")
    for numero, regle in enumerate(regles, 1):
        if not isinstance(regle, dict) or not all(isinstance(regle.get(c), str)
                                                  for c in ("motif", "lot", "decision", "raison")):
            raise ValueError(f"plan règle {numero} : motif, lot, decision et raison (texte) attendus")
        if regle["decision"] not in DECISIONS:
            raise ValueError(f"plan règle {numero} : décision inconnue {regle['decision']!r}")
        if not regle["raison"].strip() or not regle["motif"].strip():
            raise ValueError(f"plan règle {numero} : motif et raison ne peuvent pas être vides")
    return regles


def inventorier(depot, plan):
    """Lignes d'inventaire (dictionnaires de texte), triées par chemin. ValueError si le plan est incohérent."""
    regles = valider_plan(plan)
    base, source = plan["base_sha"], plan["source_sha"]
    modifies = fichiers_modifies(depot, base, source)
    supprimes = sorted(c for c, s in modifies.items() if s == "D")
    if supprimes:
        raise ValueError("la source supprime un ou des fichiers de la base, à arbitrer : " + ", ".join(supprimes))
    ajoutes_ou_modifies = modifies
    non_classes, multiples, utilisees, lignes = [], [], Counter(), []
    for chemin in sorted(ajoutes_ou_modifies):
        trouvees = [r for r in regles if fnmatch.fnmatchcase(chemin, r["motif"])]
        if not trouvees:
            non_classes.append(chemin)
            continue
        if len(trouvees) > 1:
            multiples.append(chemin)
            continue
        regle = trouvees[0]
        utilisees[regle["motif"]] += 1
        auteurs = {a for a in git(depot, "log", f"{base}..{source}", "--format=%an", "--", chemin).splitlines() if a}
        lignes.append({
            "chemin": chemin, "statut": ajoutes_ou_modifies[chemin],
            "blob_source": git(depot, "rev-parse", f"{source}:{chemin}").strip(),
            "octets": git(depot, "cat-file", "-s", f"{source}:{chemin}").strip(),
            "commit_source": git(depot, "log", "-1", "--format=%H", source, "--", chemin).strip(),
            "auteurs": "|".join(sorted(auteurs)),
            "lot": regle["lot"], "decision": regle["decision"], "raison": regle["raison"],
        })
    erreurs = []
    if non_classes:
        erreurs.append("fichier(s) non classé(s) : " + ", ".join(non_classes))
    if multiples:
        erreurs.append("plusieurs règles pour : " + ", ".join(multiples))
    inutiles = [r["motif"] for r in regles if utilisees[r["motif"]] == 0]
    if inutiles and not non_classes and not multiples:
        erreurs.append("aucun fichier ne correspond à la règle : " + ", ".join(inutiles))
    if erreurs:
        raise ValueError(" ; ".join(erreurs))
    return lignes


def verifier_branche(depot, plan, branche, lot, integration):
    """Problèmes d'une branche pour le lot choisi ; liste vide si conforme."""
    inventaire = {x["chemin"]: x for x in inventorier(depot, plan)}
    attendus = {c: x for c, x in inventaire.items() if x["lot"] == lot and x["decision"] in PORTEES}
    if not attendus:
        raise ValueError(f"lot {lot!r} inconnu ou sans fichier à reprendre dans le plan")
    autorises = set(plan.get("lots", {}).get(lot, {}).get("autorises", []))
    presents = {}
    for entree in git(depot, "ls-tree", "-r", "-z", branche).split("\0"):
        if entree:
            meta, chemin = entree.split("\t", 1)
            presents[chemin] = meta.split()[2]
    problemes = []
    for chemin, ligne in sorted(attendus.items()):
        if chemin not in presents:
            problemes.append(f"{chemin} : fichier attendu du lot {lot} manquant")
        elif ligne["decision"] == "REPRENDRE" and presents[chemin] != ligne["blob_source"]:
            problemes.append(f"{chemin} : blob altéré par rapport à la source (décision REPRENDRE)")
    for chemin, statut in sorted(fichiers_modifies(depot, integration, branche).items()):
        ligne = inventaire.get(chemin)
        if statut == "D":
            problemes.append(f"{chemin} : fichier supprimé par la branche")
        elif chemin in attendus or chemin in autorises:
            continue
        elif ligne is None:
            problemes.append(f"{chemin} : fichier non autorisé pour le lot {lot}")
        elif ligne["decision"] in PORTEES:
            problemes.append(f"{chemin} : fichier du lot {ligne['lot']}, pas du lot {lot}")
        else:
            problemes.append(f"{chemin} : décision {ligne['decision']} ({ligne['raison']}) "
                             "mais présent dans la branche")
    return problemes


def ecrire_csv(lignes, destination):
    flux = io.StringIO(newline="")
    ecrivain = csv.DictWriter(flux, fieldnames=COLONNES, lineterminator="\n")
    ecrivain.writeheader()
    ecrivain.writerows(lignes)
    Path(destination).write_bytes(flux.getvalue().encode("utf-8"))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--depot", type=Path, default=Path("."))
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--sortie", type=Path)
    p.add_argument("--verifier-branche", metavar="BRANCHE")
    p.add_argument("--lot", help="lot contrôlé (obligatoire avec --verifier-branche)")
    p.add_argument("--integration", default="origin/main", help="branche que le lot doit rejoindre")
    a = p.parse_args(argv)
    try:
        if a.verifier_branche and not a.lot:
            raise ValueError("--lot est obligatoire avec --verifier-branche")
        plan = json.loads(a.plan.read_text(encoding="utf-8"))
        lignes = inventorier(a.depot, plan)
        problemes = [] if not a.verifier_branche else [
            f"[{a.verifier_branche} / {a.lot}] {x}"
            for x in verifier_branche(a.depot, plan, a.verifier_branche, a.lot, a.integration)]
    except (OSError, ValueError) as exc:
        print(f"Inventaire impossible : {type(exc).__name__} : {exc}", file=sys.stderr)
        return 1
    if a.sortie:
        ecrire_csv(lignes, a.sortie)
    resume = Counter((x["lot"], x["decision"]) for x in lignes)
    for (lot, decision), nombre in sorted(resume.items()):
        print(f"{lot:4} {decision:10} {nombre:3} fichier(s)")
    print(f"total : {len(lignes)} fichier(s) classé(s)")
    for probleme in problemes:
        print(f"PROBLEME {probleme}", file=sys.stderr)
    return 1 if problemes else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
