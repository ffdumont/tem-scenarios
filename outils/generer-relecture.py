# /// script
# requires-python = ">=3.11"
# ///
"""Génère le site de relecture des flash cards (`docs/`, publié par GitHub Pages).

Une page par fiche, tirée de `flashcards/cartes.js`, avec un fil de commentaires giscus
(GitHub Discussions) sous la page. Les instructeurs y commentent les réponses de référence
(issue #4).

    uv run --no-project outils/generer-relecture.py

Le script réécrit `docs/index.md` et `docs/fiches/*.md`, et retire la page d'une fiche qui
n'a plus de carte. Les commentaires vivent dans les Discussions du dépôt, rattachés au
chemin de la page : ne pas changer le slug d'une fiche, sinon son fil est perdu.
"""
import json
import re
import unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CARTES = RACINE / "flashcards" / "cartes.js"
DOCS = RACINE / "docs"
FICHES = DOCS / "fiches"
TYPES = {
    "reflexe": "réflexe",
    "signal": "signaux faibles",
    "decision": "décision",
    "tem": "menaces et erreurs",
    "methode": "méthode",
}
AVERTISSEMENT = (
    "{: .warning }\n"
    "Brouillon. Ces réponses ne sont pas encore recalées sur le manuel de vol F-HBCT : "
    "elles ne valent pas procédure."
)


def lire_cartes() -> list[dict]:
    texte = CARTES.read_text(encoding="utf-8")
    debut = texte.index("window.CARTES = ") + len("window.CARTES = ")
    return json.loads(texte[debut:].strip().rstrip(";"))


def slug(fiche: str) -> str:
    sans_accent = unicodedata.normalize("NFKD", fiche).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", sans_accent.lower()).strip("-")


def yaml_texte(valeur: str) -> str:
    return json.dumps(valeur, ensure_ascii=False)


def page_fiche(fiche: str, cartes: list[dict], ordre: int) -> str:
    lignes = [
        "---",
        "layout: default",
        f"title: {yaml_texte(fiche)}",
        f"nav_order: {ordre}",
        f"permalink: /fiches/{slug(fiche)}/",
        "---",
        "",
        "<!-- Généré par outils/generer-relecture.py depuis flashcards/cartes.js : "
        "ne pas modifier à la main. -->",
        "",
        f"# {fiche}",
        "",
        AVERTISSEMENT,
        "",
        "Pour commenter, citer l'identifiant de la carte et le numéro du point, par exemple "
        f"« `{cartes[0]['id']}`, point 1 : … ». Les commentaires sont en bas de page.",
    ]
    for carte in cartes:
        manuel = carte["manuel"] or "à vérifier"
        lignes += [
            "",
            f"## `{carte['id']}`",
            "",
            f"*{TYPES.get(carte['type'], carte['type'])} · {carte['statut']} · "
            f"manuel : {manuel}*",
            "",
            f"> {carte['question']}",
            "",
        ]
        lignes += [f"{i}. {point}" for i, point in enumerate(carte["reponse"], 1)]
    return "\n".join(lignes) + "\n"


def page_accueil(fiches: dict[str, list[dict]]) -> str:
    lignes = [
        "---",
        "layout: default",
        "title: Accueil",
        "nav_order: 1",
        "---",
        "",
        "<!-- Généré par outils/generer-relecture.py : ne pas modifier à la main. -->",
        "",
        "# Relecture des flash cards",
        "",
        AVERTISSEMENT,
        "",
        "Les flash cards entraînent les pilotes de l'ACN aux réflexes face aux incidents en "
        "vol sur F-HBCT. Chaque page reprend les cartes d'une fiche : la situation, puis les "
        "points de la réponse attendue, dans l'ordre d'exécution.",
        "",
        "Les instructeurs sont invités à les relire : réponse fausse, point manquant ou en "
        "trop, formulation ambiguë, valeur à caler sur le manuel. Les commentaires se postent "
        "en bas de chaque page, avec un compte GitHub.",
        "",
        "| Fiche | Cartes |",
        "|---|---|",
    ]
    for fiche, cartes in fiches.items():
        lignes.append(
            f"| [{fiche}]({{{{ '/fiches/{slug(fiche)}/' | relative_url }}}}) | {len(cartes)} |"
        )
    return "\n".join(lignes) + "\n"


def main() -> None:
    fiches: dict[str, list[dict]] = {}
    for carte in lire_cartes():
        fiches.setdefault(carte["fiche"], []).append(carte)

    FICHES.mkdir(parents=True, exist_ok=True)
    (DOCS / "index.md").write_text(page_accueil(fiches), encoding="utf-8", newline="\n")
    ecrites = set()
    for ordre, (fiche, cartes) in enumerate(fiches.items(), 2):
        chemin = FICHES / f"{slug(fiche)}.md"
        chemin.write_text(page_fiche(fiche, cartes, ordre), encoding="utf-8", newline="\n")
        ecrites.add(chemin)
        print(f"{chemin.relative_to(RACINE)} : {len(cartes)} cartes")
    for chemin in set(FICHES.glob("*.md")) - ecrites:
        chemin.unlink()
        print(f"{chemin.relative_to(RACINE)} retirée")


if __name__ == "__main__":
    main()
