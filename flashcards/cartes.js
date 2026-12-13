// Cartes du prototype, tirées du premier jet des fiches (document Claude du 2026-12-12).
// Format décrit dans flashcards/README.md. Le tableau est du JSON strict : le worker
// (_worker.js) le relit pour connaître la réponse attendue, sans faire confiance au navigateur.
// Statut « brouillon » : réponses génériques, pas encore recalées sur le manuel F-HBCT (issue #1).
window.CARTES = [
  {
    "id": "methode-priorites",
    "fiche": "Méthode",
    "type": "methode",
    "statut": "brouillon",
    "manuel": null,
    "question": "Une panne survient. Quelle priorité avant toute réflexion ?",
    "reponse": [
      "Piloter, naviguer, communiquer, dans cet ordre."
    ]
  },
  {
    "id": "methode-fordec",
    "fiche": "Méthode",
    "type": "methode",
    "statut": "brouillon",
    "manuel": null,
    "question": "Actions immédiates faites, avion stabilisé. Dérouler FORDEC.",
    "reponse": [
      "Facts : que se passe-t-il, combien de temps et de carburant reste-t-il ?",
      "Options : terrains, demi-tour, déroutement, poursuite.",
      "Risks & benefits de chaque option.",
      "Decision : en choisir une et l'annoncer (à soi, au passager, à l'ATC).",
      "Execution : la mettre en œuvre.",
      "Check : est-ce que ça marche ? Sinon, reboucler."
    ]
  },
  {
    "id": "loci-decrochage",
    "fiche": "LOC-I",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Dernier virage. La vitesse s'érode, l'alarme de décrochage retentit, buffeting.",
    "reponse": [
      "Réduire l'incidence : rendre la main, même près du sol.",
      "Ailes à plat à la bille, pas aux ailerons pendant le décrochage.",
      "Puissance selon la situation, puis ressource souple."
    ]
  },
  {
    "id": "loci-vrille",
    "fiche": "LOC-I",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "L'avion part en vrille.",
    "reponse": [
      "Procédure du manuel : réduire, pied contraire, manche en avant.",
      "Neutraliser à l'arrêt de la rotation, puis ressource souple."
    ]
  },
  {
    "id": "loci-signaux",
    "fiche": "LOC-I",
    "type": "signal",
    "statut": "brouillon",
    "manuel": null,
    "question": "Quels signaux faibles annoncent une perte de contrôle en dernier virage ?",
    "reponse": [
      "Vitesse sous 1,3 Vs, inclinaison qui augmente.",
      "Virage dérapé : pied du côté du virage pour « rattraper » l'axe.",
      "Alarme de décrochage, buffeting, commandes molles.",
      "Attention captée ailleurs : trafic, radio, panne, passager."
    ]
  },
  {
    "id": "loci-decision",
    "fiche": "LOC-I",
    "type": "decision",
    "statut": "brouillon",
    "manuel": null,
    "question": "Alerte de décrochage en finale, approche instable.",
    "reponse": [
      "Remise de gaz plutôt que sauvetage d'une approche instable."
    ]
  },
  {
    "id": "scfpp-decollage",
    "fiche": "SCF-PP",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Panne moteur totale en montée initiale, sous la hauteur de sécurité.",
    "reponse": [
      "Vitesse de meilleure finesse, tout de suite.",
      "Atterrir droit devant, dans un secteur de ±30° environ.",
      "Pas de demi-tour."
    ]
  },
  {
    "id": "scfpp-croisiere",
    "fiche": "SCF-PP",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Panne moteur en croisière, avec de la hauteur.",
    "reponse": [
      "Vitesse de meilleure finesse.",
      "Choisir un champ.",
      "Redémarrage selon la check-list : essence, robinet, pompe, magnétos, réchauffage carburateur si prévu.",
      "Échec : check-list atterrissage forcé, message de détresse, parachute de cellule si la situation l'impose."
    ]
  },
  {
    "id": "scfpp-partielle",
    "fiche": "SCF-PP",
    "type": "decision",
    "statut": "brouillon",
    "manuel": null,
    "question": "Le moteur vibre et ne donne plus toute sa puissance, mais il tourne encore.",
    "reponse": [
      "Une panne partielle se traite comme une panne imminente.",
      "Atterrir au plus tôt, terrain ou champ."
    ]
  },
  {
    "id": "scfpp-erreurs",
    "fiche": "SCF-PP",
    "type": "tem",
    "statut": "brouillon",
    "manuel": null,
    "question": "Quelles erreurs typiques aggravent une panne moteur ?",
    "reponse": [
      "Demi-tour à basse hauteur.",
      "Champ choisi trop tard.",
      "Insister sur le redémarrage au lieu de piloter.",
      "Panne partielle sous-estimée."
    ]
  },
  {
    "id": "fuel-rates",
    "fiche": "FUEL",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Ratés moteur, la pression d'essence fluctue.",
    "reponse": [
      "Vitesse de finesse, champ en vue.",
      "Changer de réservoir ou vérifier le robinet.",
      "Pompe électrique selon le manuel."
    ]
  },
  {
    "id": "fuel-jaugeurs",
    "fiche": "FUEL",
    "type": "decision",
    "statut": "brouillon",
    "manuel": null,
    "question": "À mi-parcours, les jaugeurs sont plus bas que le devis.",
    "reponse": [
      "Se dérouter tout de suite, pas « au prochain point »."
    ]
  },
  {
    "id": "fuel-prevol",
    "fiche": "FUEL",
    "type": "decision",
    "statut": "brouillon",
    "manuel": null,
    "question": "Que fixer avant le vol pour le carburant ?",
    "reponse": [
      "Une réserve finale non négociable, par exemple 30 min.",
      "L'heure limite de dégagement qui en découle (bingo fuel), notée sur le log de nav."
    ]
  },
  {
    "id": "uimc-limite",
    "fiche": "UIMC / CFIT",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Le plafond baisse, la visibilité se réduit, mais le sol se voit encore.",
    "reponse": [
      "Demi-tour tant que le sol se voit, vers là où il faisait beau."
    ]
  },
  {
    "id": "uimc-nuages",
    "fiche": "UIMC / CFIT",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Entrée involontaire dans les nuages.",
    "reponse": [
      "Ailes à plat aux instruments, assiette et puissance de croisière, ne rien brusquer.",
      "Virage de 180° au taux standard.",
      "Monter vers une altitude de sécurité.",
      "Appeler l'ATC : SIV, 121,5 si besoin."
    ]
  },
  {
    "id": "uimc-signaux",
    "fiche": "UIMC / CFIT",
    "type": "signal",
    "statut": "brouillon",
    "manuel": null,
    "question": "Quels signaux faibles annoncent une poursuite VFR dangereuse ?",
    "reponse": [
      "Plafond qui oblige à descendre sous l'altitude prévue, visibilité qui se réduit.",
      "Horizon qui disparaît, repères au sol de moins en moins nets.",
      "Suivre une route ou une vallée « pour passer ».",
      "Pression à arriver : passagers, retour prévu, avion à rendre."
    ]
  },
  {
    "id": "arc-rebond",
    "fiche": "ARC / RE",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Rebond important au premier contact avec la piste.",
    "reponse": [
      "Remise de gaz.",
      "Ne pas « pousser » pour reposer l'avion."
    ]
  },
  {
    "id": "arc-sortie",
    "fiche": "ARC / RE",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Au roulage après l'atterrissage, une sortie latérale s'amorce.",
    "reponse": [
      "Palonnier et freins différentiels.",
      "Réduire complètement."
    ]
  },
  {
    "id": "arc-stabilisation",
    "fiche": "ARC / RE",
    "type": "decision",
    "statut": "brouillon",
    "manuel": null,
    "question": "300 ft en finale : vitesse hors tolérance, plan trop fort.",
    "reponse": [
      "Critères de stabilisation non tenus : remise de gaz, sans discussion."
    ]
  },
  {
    "id": "arc-apres",
    "fiche": "ARC / RE",
    "type": "decision",
    "statut": "brouillon",
    "manuel": null,
    "question": "L'atterrissage a été dur. Et ensuite ?",
    "reponse": [
      "Ne pas repartir.",
      "Inspection du train, compte rendu et REX."
    ]
  },
  {
    "id": "ice-regime",
    "fiche": "ICE",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Air humide à +15 °C. Le régime baisse lentement sans action sur la manette.",
    "reponse": [
      "Réchauffage carburateur en entier, si l'installation en comporte un ; une aggravation momentanée est normale.",
      "Sans réchauffage : suivre le manuel.",
      "Préparer une panne moteur : vitesse de finesse, champ en vue."
    ]
  },
  {
    "id": "ice-conditions",
    "fiche": "ICE",
    "type": "signal",
    "statut": "brouillon",
    "manuel": null,
    "question": "Dans quelles conditions craindre le givrage carburateur ?",
    "reponse": [
      "Air humide : temps couvert, brume, après la pluie.",
      "Même à température positive, jusqu'à +25 °C environ.",
      "Surtout à puissance réduite."
    ]
  },
  {
    "id": "mac-collision",
    "fiche": "MAC",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Un trafic reste immobile dans le pare-brise et grossit.",
    "reponse": [
      "Route de collision : manœuvre d'évitement franche.",
      "En principe à droite si face à face, en gardant le contrôle de l'avion."
    ]
  },
  {
    "id": "mac-nonvu",
    "fiche": "MAC",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Un trafic est annoncé à la radio, mais il reste invisible.",
    "reponse": [
      "Demander sa position.",
      "Ajuster sa trajectoire ou son altitude."
    ]
  },
  {
    "id": "fni-moteur",
    "fiche": "F-NI",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Feu moteur en vol.",
    "reponse": [
      "Robinet carburant fermé.",
      "Plein gaz jusqu'à l'arrêt du moteur.",
      "Magnétos et contact coupés, chauffage cabine fermé.",
      "Atterrissage forcé."
    ]
  },
  {
    "id": "fni-fumee",
    "fiche": "F-NI",
    "type": "reflexe",
    "statut": "brouillon",
    "manuel": null,
    "question": "Odeur d'isolant brûlé, fumée légère dans le cockpit.",
    "reponse": [
      "Couper le master et les consommateurs suspects.",
      "Aérer.",
      "Rétablir un à un, uniquement si nécessaire.",
      "Atterrir au plus vite, terrain ou champ."
    ]
  },
  {
    "id": "fni-decision",
    "fiche": "F-NI",
    "type": "decision",
    "statut": "brouillon",
    "manuel": null,
    "question": "Feu confirmé. Le terrain le plus proche est à 15 min.",
    "reponse": [
      "Un feu ne se « surveille » pas : se poser dès que possible, même hors terrain."
    ]
  }
];
