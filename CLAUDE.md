# Consignes pour Claude dans ce dépôt

Projet de Mad (le fondateur). L'app : un atelier de fusion d'images et de vidéos sous une lumière à la manière d'Ando.
Lire `docs/ARCHITECTURE.md` avant de toucher au code, et `docs/RETRAVAILLER.md` pour le circuit.

## Méthode

- Ouvrir chaque demande de travail par un brief court (5 lignes maximum) : mission avec critère mesurable, contraintes, contrôle prévu.
- Modifier seulement `src/`, puis `python3 _dev/build.py`, `python3 _dev/check.py` et `python3 _dev/smoke_test.py`.
- Livrer des preuves (captures du rendu réel, mesures), jamais de simples affirmations.
- Finir chaque livraison par 1 à 3 pistes d'amélioration argumentées. Ne rien appliquer sans l'accord de Mad.
- Signaler et corriger ses propres erreurs en une phrase.

## Interdits

- Pousser directement sur `main` : passer par une branche et une demande de fusion. Mad seul décide de fusionner.
- Ajouter un outil, une bibliothèque ou un service tiers sans examen de sécurité et sans l'accord de Mad.
- Retoucher `index.html` ou `dist/artefact.html` à la main.
- Insérer du texte venu de l'utilisateur dans du HTML.
- Ajouter des effets figuratifs ou « trop IA » (croix, portails, silhouettes inventées, arcs-en-ciel, mosaïques) : Mad les a refusés.

## Direction artistique

Béton brut, brume, crépuscule bleu avec un seul accent chaud, grain, halo doux, eau ; Rothko et De Staël pour la couleur.
L'image reste lisible et au centre : la lumière la sert. Interface épurée, noms qui évoquent des matières et des sensations.
