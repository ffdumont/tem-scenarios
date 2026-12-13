# /// script
# requires-python = ">=3.11"
# dependencies = ["requests", "blake3"]
# ///
"""Publie le prototype de flash cards sur Cloudflare Pages (projet `reflexes-acn`).

Repris de acn-workspace/outils/publier-transfert-ecrit.py : même méthode de téléversement direct
de Wrangler (hachage blake3, jeton d'envoi, manifeste), sans Node.

Le jeton de compte Cloudflare et l'identifiant du compte viennent de 1Password, coffre `pc-acn`,
élément « CloudFlare API tiny-tooth-f61a » : champ `credential` pour le jeton, `username` pour le
compte. Le script lit l'élément au format JSON sur son entrée standard ; rien ne passe par argv,
par l'environnement ni par un fichier :

    opsa pc-acn -- op item get fzyikdclberpnk4ul4mxsjmnhi --vault pc-acn --format json \\
      | uv run --no-project outils/publier-flashcards.py [--simuler | --projet-seul]

--simuler     : lectures seules (jeton, projets, empreintes), rien n'est écrit.
--projet-seul : crée le projet Pages sans rien déployer, pour poser Cloudflare Access avant
                toute mise en ligne.

Retour arrière : « Rollback » sur le déploiement précédent dans le tableau de bord, ou
DELETE /accounts/{compte}/pages/projects/reflexes-acn pour tout retirer.
"""
import argparse
import base64
import json
import mimetypes
import sys
from pathlib import Path

import requests
from blake3 import blake3

API = "https://api.cloudflare.com/client/v4"
PROJET = "reflexes-acn"
DOSSIER = Path(__file__).resolve().parent.parent / "flashcards"
PUBLIES = ["index.html", "cartes.js"]
ENTETES = "/*\n  X-Robots-Tag: noindex, nofollow\n  Referrer-Policy: no-referrer\n"


def cf(methode, chemin, jeton, **kw):
    r = requests.request(methode, API + chemin, headers={"Authorization": f"Bearer {jeton}"}, timeout=60, **kw)
    try:
        corps = r.json()
    except ValueError:
        sys.exit(f"{methode} {chemin} : réponse illisible ({r.status_code})")
    if not corps.get("success", r.ok):
        erreurs = "; ".join(f"{e.get('code')} {e.get('message')}" for e in corps.get("errors", []))
        raise RuntimeError(f"{methode} {chemin} : {r.status_code} {erreurs}")
    return corps.get("result")


def empreinte(chemin: Path) -> str:
    # Wrangler, pages/hash.ts : blake3(base64(contenu) + extension), 32 premiers caractères.
    contenu = base64.b64encode(chemin.read_bytes()).decode()
    return blake3((contenu + chemin.suffix[1:]).encode()).hexdigest()[:32]


def lire_element():
    try:
        champs = {f.get("id"): f.get("value") for f in json.load(sys.stdin)["fields"]}
    except (ValueError, KeyError, TypeError):
        sys.exit("Entrée illisible : passer l'élément 1Password en JSON sur l'entrée standard (voir l'en-tête).")
    jeton, compte = champs.get("credential"), champs.get("username")
    if not jeton or not compte:
        sys.exit("Champs `credential` ou `username` absents de l'élément.")
    return jeton, compte


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = p.add_mutually_exclusive_group()
    g.add_argument("--simuler", action="store_true", help="lectures seules, rien n'est écrit")
    g.add_argument("--projet-seul", action="store_true", help="crée le projet sans déployer")
    args = p.parse_args()
    jeton, compte = lire_element()

    # Jeton de compte : vérification par le compte, et non par /user/tokens/verify.
    print(f"Jeton : {cf('GET', f'/accounts/{compte}/tokens/verify', jeton).get('status')}")
    projets = {pr["name"]: pr for pr in cf("GET", f"/accounts/{compte}/pages/projects", jeton)}
    print(f"Projets Pages existants : {', '.join(sorted(projets)) or 'aucun'}")

    fichiers = {f"/{n}": DOSSIER / n for n in PUBLIES}
    manifeste = {cle: empreinte(f) for cle, f in fichiers.items()}
    for cle, h in manifeste.items():
        print(f"  {cle:12} {h}  {fichiers[cle].stat().st_size} octets")

    if args.simuler:
        print(f"Simulation : {'création du projet, puis ' if PROJET not in projets else ''}déploiement de "
              f"{len(manifeste)} fichiers et de _headers sur {PROJET}. Rien n'est écrit.")
        return

    if PROJET not in projets:
        cf("POST", f"/accounts/{compte}/pages/projects", jeton, json={"name": PROJET, "production_branch": "main"})
        print(f"Projet {PROJET} créé.")
    if args.projet_seul:
        print(f"Aucun déploiement. Adresse réservée : https://{PROJET}.pages.dev")
        return

    jwt = cf("GET", f"/accounts/{compte}/pages/projects/{PROJET}/upload-token", jeton)["jwt"]
    manquants = cf("POST", "/pages/assets/check-missing", jwt, json={"hashes": list(manifeste.values())})
    envoi = []
    for cle, f in fichiers.items():
        if manifeste[cle] in manquants:
            type_ = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
            if f.suffix == ".js":
                type_ = "application/javascript"
            envoi.append({"key": manifeste[cle], "value": base64.b64encode(f.read_bytes()).decode(),
                          "metadata": {"contentType": type_}, "base64": True})
    if envoi:
        cf("POST", "/pages/assets/upload", jwt, json=envoi)
    cf("POST", "/pages/assets/upsert-hashes", jwt, json={"hashes": list(manifeste.values())})
    print(f"Fichiers envoyés : {len(envoi)} (les autres étaient déjà connus de Cloudflare).")

    dep = cf("POST", f"/accounts/{compte}/pages/projects/{PROJET}/deployments", jeton,
             data={"manifest": json.dumps(manifeste), "branch": "main"},
             files={"_headers": ("_headers", ENTETES.encode(), "text/plain")})
    print(f"Déploiement {dep['id']} : {dep.get('url')}")
    print(f"Adresse de production : https://{PROJET}.pages.dev")


if __name__ == "__main__":
    main()
