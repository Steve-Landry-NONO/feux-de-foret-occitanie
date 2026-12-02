"""Inventorier les fichiers d'une PR à découper et vérifier les branches de lot (tickets #37, #12).

Usage :
    python scripts/inventorier_decoupage.py --base main --source pr/3 \
        --plan docs/pipeline/plan-decoupage-pr3.json [--sortie inventaire.csv] \
        [--verifier-branche BRANCHE ...]

Pour chaque fichier ajouté ou modifié par SOURCE par rapport à BASE, l'inventaire
donne : chemin, statut Git, blob source, taille, dernier commit, auteurs, lot,
décision et raison. Le plan associe chaque fichier à exactement une règle ; un
fichier non classé, classé deux fois, ou une règle sans effet est une erreur.

Décisions : REPRENDRE (blob identique à la source), ADAPTER (modification déclarée),
EXCLURE ou REPORTER (ne doit pas entrer dans la branche de lot).

--verifier-branche contrôle une branche de lot : aucun fichier EXCLURE ou REPORTER,
aucun blob REPRENDRE altéré, aucune suppression de fichier de BASE. Les fichiers
propres au lot (absents de la source) sont autorisés.

Codes de sortie : 0 conforme ; 1 plan invalide ou problème détecté. Sortie CSV
déterministe, sans chemin local ni horodatage.
"""
import argparse
import csv
import fnmatch
import io
import subprocess
import sys
from collections import Counter
from pathlib import Path

DECISIONS = {"REPRENDRE", "ADAPTER", "EXCLURE", "REPORTER"}
COLONNES = ["chemin", "statut", "blob_source", "octets", "commit_source", "auteurs",
            "lot", "decision", "raison"]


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
    regles = plan.get("regles") if isinstance(plan, dict) else None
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


def inventorier(depot, base, source, plan):
    """Lignes d'inventaire (dictionnaires de texte), triées par chemin. ValueError si le plan est incohérent."""
    regles = valider_plan(plan)
    modifies = fichiers_modifies(depot, base, source)
    ajoutes_ou_modifies = {c: s for c, s in modifies.items() if s != "D"}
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


def verifier_branche(depot, base, source, plan, branche):
    """Problèmes d'une branche de lot par rapport à l'inventaire ; liste vide si conforme."""
    inventaire = {x["chemin"]: x for x in inventorier(depot, base, source, plan)}
    problemes = []
    for chemin, statut in sorted(fichiers_modifies(depot, base, branche).items()):
        if statut == "D":
            problemes.append(f"{chemin} : fichier de {base} supprimé par la branche")
            continue
        ligne = inventaire.get(chemin)
        if ligne is None:
            continue  # fichier propre au lot
        if ligne["decision"] in ("EXCLURE", "REPORTER"):
            problemes.append(f"{chemin} : décision {ligne['decision']} ({ligne['raison']}) "
                             f"mais présent dans la branche")
        elif ligne["decision"] == "REPRENDRE":
            if git(depot, "rev-parse", f"{branche}:{chemin}").strip() != ligne["blob_source"]:
                problemes.append(f"{chemin} : blob altéré par rapport à {source} (décision REPRENDRE)")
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
    p.add_argument("--base", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--sortie", type=Path)
    p.add_argument("--verifier-branche", action="append", default=[], metavar="BRANCHE")
    a = p.parse_args(argv)
    import json
    try:
        plan = json.loads(a.plan.read_text(encoding="utf-8"))
        lignes = inventorier(a.depot, a.base, a.source, plan)
        problemes = [f"[{b}] {x}" for b in a.verifier_branche
                     for x in verifier_branche(a.depot, a.base, a.source, plan, b)]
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
