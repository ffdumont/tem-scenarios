# /// script
# requires-python = ">=3.11"
# dependencies = ["requests", "blake3", "urllib3"]
# ///
"""Publie le prototype de flash cards sur Cloudflare Pages (projet `reflexes-acn`).

Repris de acn-workspace/outils/publier-transfert-ecrit.py : même méthode de téléversement direct
de Wrangler (hachage blake3, jeton d'envoi, manifeste), sans Node. S'y ajoute le worker du
dialogue socratique (`flashcards/_worker.js`, mode avancé de Pages), envoyé comme Wrangler sous
la forme d'un `_worker.bundle`, avec un `_routes.json` qui le limite à /api/*.

Secrets, tous lus au format JSON sur l'entrée standard ; rien ne passe par argv, par
l'environnement ni par un fichier :

- jeton et identifiant du compte Cloudflare : coffre `pc-acn`, élément « CloudFlare API
  tiny-tooth-f61a » (champs `credential` et `username`) ;
- avec --cle seulement : clé API Anthropic, coffre `pc-acn`, élément dont l'identifiant est
  passé à `op item get` (champ `credential`, sinon `password`).

Déployer :

    opsa pc-acn -- op item get fzyikdclberpnk4ul4mxsjmnhi --vault pc-acn --format json \\
      | uv run --no-project outils/publier-flashcards.py [--simuler | --projet-seul]

Poser la clé API en secret du projet (ANTHROPIC_API_KEY, production), à faire avant un
déploiement, qui la prend en compte :

    { opsa pc-acn -- op item get fzyikdclberpnk4ul4mxsjmnhi --vault pc-acn --format json;
      opsa pc-acn -- op item get <id-clé-anthropic> --vault pc-acn --format json; } \\
      | uv run --no-project outils/publier-flashcards.py --cle

--simuler     : lectures seules (jeton, projets, empreintes), rien n'est écrit.
--projet-seul : crée le projet Pages sans rien déployer, pour poser Cloudflare Access avant
                toute mise en ligne.
--cle         : pose la clé API Anthropic, sans déployer.

Retour arrière : « Rollback » sur le déploiement précédent dans le tableau de bord, ou
DELETE /accounts/{compte}/pages/projects/reflexes-acn pour tout retirer. Pour couper le seul
dialogue : supprimer la variable ANTHROPIC_API_KEY du projet, puis redéployer.
"""
import argparse
import base64
import json
import mimetypes
import sys
from pathlib import Path

import requests
from blake3 import blake3
from urllib3 import encode_multipart_formdata
from urllib3.fields import RequestField

API = "https://api.cloudflare.com/client/v4"
PROJET = "reflexes-acn"
DATE_COMPAT = "2026-12-01"
DOSSIER = Path(__file__).resolve().parent.parent / "flashcards"
PUBLIES = ["index.html", "cartes.js"]
WORKER = DOSSIER / "_worker.js"
ROUTES = json.dumps({"version": 1, "include": ["/api/*"], "exclude": []})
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


def paquet_worker() -> bytes:
    # Wrangler, create-worker-bundle-contents.ts : le formulaire d'envoi d'un Worker (partie
    # `metadata` en JSON, puis le module principal), sérialisé en un corps multipart.
    meta = RequestField("metadata", json.dumps({"main_module": "_worker.js", "compatibility_date": DATE_COMPAT}))
    meta.make_multipart(content_type="application/json")
    module = RequestField("_worker.js", WORKER.read_bytes(), filename="_worker.js")
    module.make_multipart(content_type="application/javascript+module")
    corps, _ = encode_multipart_formdata([meta, module])
    return corps


def lire_elements(n):
    texte, dec, elements, i = sys.stdin.read(), json.JSONDecoder(), [], 0
    try:
        while len(elements) < n:
            while i < len(texte) and texte[i].isspace():
                i += 1
            obj, i = dec.raw_decode(texte, i)
            elements.append({f.get("id"): f.get("value") for f in obj["fields"]})
    except (ValueError, KeyError, TypeError):
        sys.exit(f"Entrée illisible : {n} élément(s) 1Password en JSON attendus sur l'entrée standard (voir l'en-tête).")
    return elements


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = p.add_mutually_exclusive_group()
    g.add_argument("--simuler", action="store_true", help="lectures seules, rien n'est écrit")
    g.add_argument("--projet-seul", action="store_true", help="crée le projet sans déployer")
    g.add_argument("--cle", action="store_true", help="pose la clé API Anthropic, sans déployer")
    args = p.parse_args()
    elements = lire_elements(2 if args.cle else 1)
    jeton, compte = elements[0].get("credential"), elements[0].get("username")
    if not jeton or not compte:
        sys.exit("Champs `credential` ou `username` absents de l'élément Cloudflare.")

    # Jeton de compte : vérification par le compte, et non par /user/tokens/verify.
    print(f"Jeton : {cf('GET', f'/accounts/{compte}/tokens/verify', jeton).get('status')}")
    projets = {pr["name"]: pr for pr in cf("GET", f"/accounts/{compte}/pages/projects", jeton)}
    print(f"Projets Pages existants : {', '.join(sorted(projets)) or 'aucun'}")

    if args.cle:
        cle = elements[1].get("credential") or elements[1].get("password")
        if not cle or not cle.startswith("sk-ant-"):
            sys.exit("Clé API Anthropic absente ou mal formée dans le second élément.")
        cf("PATCH", f"/accounts/{compte}/pages/projects/{PROJET}", jeton, json={"deployment_configs": {"production": {
            "compatibility_date": DATE_COMPAT,
            "env_vars": {"ANTHROPIC_API_KEY": {"type": "secret_text", "value": cle}}}}})
        print("Clé API posée en secret ANTHROPIC_API_KEY (production). Elle prend effet au prochain déploiement.")
        return

    fichiers = {f"/{n}": DOSSIER / n for n in PUBLIES}
    manifeste = {cle: empreinte(f) for cle, f in fichiers.items()}
    for cle, h in manifeste.items():
        print(f"  {cle:12} {h}  {fichiers[cle].stat().st_size} octets")
    paquet = paquet_worker()
    print(f"  _worker.js   {WORKER.stat().st_size} octets, paquet de {len(paquet)} octets, routes /api/*")

    if args.simuler:
        print(f"Simulation : {'création du projet, puis ' if PROJET not in projets else ''}déploiement de "
              f"{len(manifeste)} fichiers, du worker et de _headers sur {PROJET}. Rien n'est écrit.")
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
            type_ = "application/javascript" if f.suffix == ".js" else (mimetypes.guess_type(f.name)[0] or "application/octet-stream")
            envoi.append({"key": manifeste[cle], "value": base64.b64encode(f.read_bytes()).decode(),
                          "metadata": {"contentType": type_}, "base64": True})
    if envoi:
        cf("POST", "/pages/assets/upload", jwt, json=envoi)
    cf("POST", "/pages/assets/upsert-hashes", jwt, json={"hashes": list(manifeste.values())})
    print(f"Fichiers envoyés : {len(envoi)} (les autres étaient déjà connus de Cloudflare).")

    dep = cf("POST", f"/accounts/{compte}/pages/projects/{PROJET}/deployments", jeton,
             data={"manifest": json.dumps(manifeste), "branch": "main"},
             files={"_headers": ("_headers", ENTETES.encode(), "text/plain"),
                    "_worker.bundle": ("_worker.bundle", paquet, "application/octet-stream"),
                    "_routes.json": ("_routes.json", ROUTES.encode(), "application/json")})
    print(f"Déploiement {dep['id']} : {dep.get('url')}")
    print(f"Adresse de production : https://{PROJET}.pages.dev")


if __name__ == "__main__":
    main()
