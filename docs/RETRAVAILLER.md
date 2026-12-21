# Retravailler l'app

## Le circuit d'une modification

1. Travailler sur une branche, jamais directement sur `main`.
2. Modifier **seulement** `src/app.html` (ou `src/demo.js`, `src/fonts/`), puis lancer `python3 _dev/build.py`.
3. Lancer `python3 _dev/check.py` : il doit dire « tout est conforme ».
4. Lancer `python3 _dev/smoke_test.py` et `python3 _dev/compos_test.py`, puis regarder les captures dans `_dev/captures/`.
   Le second ferme et rouvre l'app pour vérifier que les compos reviennent, et teste le partage (avec un envoi piégé).
5. Ouvrir une demande de fusion. La vérification `verify` doit être verte avant de fusionner.
6. Une fois fusionnée dans `main`, la version publique se met à jour seule.
7. Pour la version Claude : republier `dist/artefact.html` sur l'artefact.

## Exemples

**Ajouter une forme de lumière.** Ajouter son nom à la fin de `SHAPES` (avant « Éteinte »), puis son tracé dans
`patchSdL()` de `FS_FINAL` (une distance signée : négative dedans, positive dehors). Si elle est animée,
l'ajouter à la condition `busy` de `loop()`.

**Ajouter un mode de fusion.** Ajouter le nom à `MODES`, puis la formule dans `blend()` de `FS_LAYER`,
au même numéro. Les vignettes du panneau Mélange suivent seules.

**Ajouter un masque.** Ajouter le nom à `MASKS`, puis le cas dans `msk()` de `FS_LAYER`.

**Ajouter un panneau.** Ajouter un bouton dans `drawArea()`, un titre dans `TITLES`, puis le contenu
dans `drawPanel()`. Pour tout texte qui vient de l'utilisateur, utiliser `textContent` : le garde-fou (R5) refuse le reste.

**Changer le compteur d'audience.** Il se règle dans `AUDIENCE`, au début de la section « état ».
Le domaine doit aussi être dans `connect-src` (`_dev/build.py`, `_dev/check.py`). C'est un outil tiers :
il passe donc par un examen de sécurité et l'accord de Mad.

**Changer le logo.** Modifier `_dev/logo.py` (fonctions `fente`, `calques`, `pli`), puis lancer
`python3 _dev/logo.py` et `python3 _dev/build.py`. La planche de comparaison s'écrit dans `_dev/captures/logos.jpg`.

**Changer l'adresse du site.** Ajouter le nouveau domaine à `AUDIENCE.hosts` (`src/app.html`). L'installation et la mesure y seront actives.

## Pièges

- `index.html` et `dist/artefact.html` sont générés : une retouche à la main sera refusée (R1).
- Les scripts de `index.html` sont autorisés par leur empreinte (CSP). Toute modification demande donc de reconstruire.
- Le site public et l'artefact n'ont pas les mêmes règles réseau. L'artefact bloque tout appel extérieur, c'est voulu.
- Tester sur un vrai téléphone avant d'annoncer une nouveauté : les tests en ligne simulent la carte graphique.
