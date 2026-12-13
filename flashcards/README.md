# Flash cards

Prototype de flash cards tirées des fiches, pour s'entraîner aux réflexes face aux incidents en vol. Suivi : issue #6.

## Lancer le prototype

Deux façons de l'ouvrir :

- **En local :** ouvrir `index.html` dans le navigateur, sans serveur ni build. On y fait la révision classique : lire la situation, voir la réponse, s'auto-évaluer.
- **En artifact Claude :** la page publiée sur claude.ai ajoute le dialogue socratique. Le pilote propose sa réaction en ses mots. Claude connaît la réponse attendue et le guide par questions, sans la donner. Cette zone n'apparaît que là où la page peut appeler Claude.

La progression reste dans le navigateur (`localStorage`, clé `tem-flash-v1`). Pour la passer sur un autre appareil, l'exporter puis l'importer depuis le bas de la page.

## Format d'une carte

Les cartes sont dans `cartes.js`, sous la forme d'un tableau `window.CARTES`. Un fichier JS plutôt qu'un JSON permet d'ouvrir la page en local, où `fetch` est refusé.

```js
{
  id: "scfpp-decollage",      // stable : la progression y est rattachée
  fiche: "SCF-PP",            // code CICTT de la fiche, ou « Méthode »
  type: "reflexe",            // voir le tableau ci-dessous
  statut: "brouillon",        // « brouillon » tant que la réponse n'est pas recalée sur le manuel
  manuel: null,               // « § x.x » du manuel de vol F-HBCT, une fois vérifié
  question: "Panne moteur totale en montée initiale, sous la hauteur de sécurité.",
  reponse: [                  // points attendus, dans l'ordre d'exécution
    "Vitesse de meilleure finesse, tout de suite.",
    "Atterrir droit devant, dans un secteur de ±30° environ.",
    "Pas de demi-tour."
  ]
}
```

| Type | La carte demande… | Tiré de la rubrique de la fiche |
|---|---|---|
| `reflexe` | les actions face à une situation | Actions immédiates |
| `signal` | les indices qui annoncent l'incident | Signaux faibles |
| `decision` | la décision à prendre, ou à préparer avant le vol | Décision |
| `tem` | les menaces et erreurs typiques | Menaces et erreurs typiques |
| `methode` | un outil transverse : FORDEC, priorités | Méthode |

Règles d'écriture :

- La question décrit une situation, au présent, comme le pilote la perçoit. Elle ne contient pas le nom de l'incident quand c'est lui qu'il faut reconnaître.
- Chaque point de la réponse est une action ou un fait vérifiable : le dialogue socratique compte les points trouvés un à un.
- Un `id` ne change plus une fois publié, sinon la progression de la carte est perdue.
- Une valeur chiffrée propre à l'avion n'entre dans une réponse qu'avec son paragraphe du manuel dans `manuel`.

## Relecture instructeur

Les réponses de référence sont publiées sur GitHub Pages, une page par fiche : https://ffdumont.github.io/tem-scenarios/. Sous chaque page, un fil de commentaires giscus est enregistré dans les Discussions du dépôt (catégorie General). Les instructeurs y commentent avec un compte GitHub, en citant l'identifiant de la carte et le numéro du point. Même montage que le dépôt chorals-orgue.

Le site vit dans `docs/` (Jekyll, thème just-the-docs). Ses pages sont générées depuis `cartes.js` ; après une modification des cartes, les régénérer puis pousser :

    uv run --no-project outils/generer-relecture.py

Une remarque retenue se reporte dans `cartes.js`, puis les pages sont régénérées. Le fil d'une page est rattaché à son chemin (`/fiches/<slug>/`) : changer le nom d'une fiche dans `cartes.js` change le slug et coupe la page de ses commentaires.

Les pages portent un bandeau « brouillon » et demandent aux moteurs de ne pas les indexer.

## Répétition espacée

Le prototype applique des boîtes de Leitner, plus simples que SM-2 :

| Auto-évaluation | Effet |
|---|---|
| Raté | retour en boîte 1, carte reposée en fin de session |
| Hésité | même boîte, carte revue dans un délai d'au moins un jour |
| Réflexe | boîte suivante |

Les cartes sont revues tous les 0, 1, 3, 7 et 21 jours selon leur boîte, par sessions de 15 cartes au plus. Le chronomètre mesure le temps jusqu'à la première proposition, ou jusqu'à l'affichage de la réponse.
