# tem-scenarios

Catalogue de scénarios d'incidents en vol sur F-HBCT, classés selon la taxonomie CICTT de l'OACI (LOC-I, SCF-PP, FUEL, CFIT…).

## Objectif

Améliorer l'analyse et la réaction face à un incident en vol, à partir d'un catalogue de scénarios. Usage personnel d'abord, puis briefings sécurité au club (rôle CPS ACN).

## Méthode

- Analyse : grille TEM (menaces, erreurs, états indésirables).
- Décision : FORDEC.

## État au 2026-12-12

- Huit fiches rédigées : LOC-I, SCF-PP, FUEL, UIMC/CFIT, ARC/RE, ICE, MAC, F-NI. S'y ajoutent un modèle de fiche et un format de briefing club de 30 min ([document Claude](https://claude.ai/artifact/VJXgoUtU8NVaTLxXH54uSh)).
- Correspondance avec la section 3 du manuel de vol F-HBCT :
  - décrochage et vrille → LOC-I ;
  - panne moteur, fuite de liquide de refroidissement, fuite d'huile → SCF-PP ;
  - feu moteur → F-NI ;
  - panne de volets, panne de l'EMS Dynon → SCF-NP ;
  - atterrissage d'urgence et parachute → transverses ;
  - après capotage → EVAC/F-POST.
- Le manuel ne traite pas UIMC/CFIT, MAC, ARC/RE, la fumée électrique ni la panne d'alternateur. FUEL et ICE n'y figurent qu'en section 4 (procédures normales).

## Flash cards et relecture

Les fiches sont déclinées en 27 flash cards pour entraîner les réflexes : situation, réponse attendue, auto-évaluation par boîtes de Leitner. Toutes sont au statut « brouillon » tant qu'elles ne sont pas recalées sur le manuel (issue #1). Format des cartes et fonctionnement : [flashcards/README.md](flashcards/README.md).

- **Révision :** https://reflexes-acn.pages.dev (Cloudflare Pages, accès nominatif par Cloudflare Access). Un worker y ajoute un dialogue socratique : le pilote décrit sa réaction, Claude le guide par questions sans donner la réponse. Suivi : issue #6.
- **Relecture instructeur :** https://ffdumont.github.io/tem-scenarios/, une page par fiche avec un fil de commentaires giscus (Discussions du dépôt). Suivi : issue #4.

## Contenu du dépôt

| Chemin | Contenu |
|---|---|
| `flashcards/` | cartes (`cartes.js`), page de révision, worker du dialogue |
| `docs/` | site de relecture (Jekyll, just-the-docs), généré depuis `cartes.js` |
| `outils/generer-relecture.py` | régénère `docs/` après une modification des cartes |
| `outils/publier-flashcards.py` | déploie les flash cards sur Cloudflare Pages |
| `journal/` | journal de session |

Les scripts se lancent par `uv run --no-project outils/<script>.py`.

## Suivi

Les travaux en cours sont des issues GitHub :

- #1 : corriger les fiches avec les valeurs du manuel F-HBCT ;
- #2 : citer le paragraphe du manuel dans chaque fiche ;
- #3 : ajouter deux ou trois rapports BEA réels par fiche ;
- #4 : relecture par un instructeur ;
- #5 : déclinaison pour l'ULM du club ;
- #6 : flash cards pour les membres du club.

## Sources

- Rapports BEA, filtrables par « Occurrence category » (CICTT) mais pas par facteur contributif ; pas d'open data. Les causes relèvent de la taxonomie ADREP/ECCAIRS, non publique. [Recherche BEA](https://bea.aero/en/investigation-reports/notified-events/)
- Drive partagé ACN, dossier `MANUEL-VOL-ET-CHCKLIST` : `F-HBCT-MANUEL-VOL.pdf`, `F-HBCT-PROCEDURES-URGENCE-2020.docx`.

Cote PKM : Area 4100 (Vol VFR).
