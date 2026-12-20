# Architecture d'Atelier Ando

Une seule page HTML, sans serveur, sans bibliothèque. Tout se calcule dans le navigateur,
sur la carte graphique (WebGL2). Les images, vidéos, sons et dessins de l'utilisateur ne quittent jamais son appareil.

## Le chemin d'une image

```
médias (images, vidéos, dessins)            état S (JSON)
        │ textures WebGL                         │
        ▼                                        ▼
 compose()  ── un passage par calque ──►  image fusionnée   (FS_LAYER : transformation, masque,
        │      (ping-pong entre deux tampons)                 mode de fusion, mouvement, silhouette)
        ▼
 finish()   ── lumière d'Ando ──────────►  image éclairée   (FS_FINAL : forme de la lumière, heure,
        │                                                     ambiance, brume, matière, grain)
        ▼
 renderAll() ── calques « sur la lumière » (pastel) ──► écran, vignette ou export
```

- `loop()` dessine en continu, et ralentit à environ 12 images par seconde quand rien ne bouge (batterie).
- Les exports réutilisent le même chemin à une autre taille : 4K pour l'image, 1080 px pour la vidéo.

## Les sections du code (`src/app.html`)

Chaque section est repérée par un commentaire `/* ───────── nom ───────── */`.

| Section | Fonctions clés | Rôle |
|---|---|---|
| shaders | `FS_LAYER`, `FS_FINAL`, `FS_TRAIL`, `FS_BG` | calques, lumière, traînées, fond appris |
| vocabulaire | `MODES`, `MASKS`, `SHAPES`, `ATMS`, `IC` | noms affichés et icônes |
| état | `S`, `TL`, `MUS`, `BR`, `RY`, `FAV`, `audience()` | état de la composition, temps, musique, pastel, rythme, favoris, mesure d'audience |
| médias | `loadImage`, `loadVideo`, `loadAudio`, `attachAudio`, `syncMedia`, `rhythmStep` | chargement, son (WebAudio), synchronisation sur la ligne de temps, temps forts |
| pastel | `strokeR`, `renderDraw`, `addPastel` | traits cireux rejoués à l'identique depuis leurs points |
| calques | `newLayer`, `coverS`, `cropRect`, `hit` | géométrie d'un calque |
| rendu | `layerPass`, `compose`, `finish`, `renderAll`, `updateTrail`, `updateBg`, `loop` | le chemin ci-dessus |
| historique | `commit`, `restore`, `undo` | Retour et Chemin (80 étapes) |
| interface | `drawStrip`, `drawArea`, `drawPanel`, `chips`, `slider` | bande des calques, outils, panneaux |
| temps | `transport`, `wireTL`, `tlDur`, `lw` | ligne de temps et apparitions |
| gestes | pointerdown/move/up, `startStroke`, `shapePts` | déplacer, pincer, dessiner |
| composition abstraite | `abstractComp`, `meanLuma` | tirage au hasard, rejet des résultats trop sombres ou brûlés |
| export | `exportImg`, `exportVid`, `stopRec`, `recSink`, `save` | 4K, vidéo de toute durée, écrite sur le disque au fil de l'eau |
| départ | `showNews`, `start` | guide des nouveautés, composition de démonstration |

## L'état (`S`)

Tout ce qui définit une composition est du JSON, ce qui permet Retour, Chemin et Favoris :

```js
S = {
  ratio: '4:5',
  layers: [{ id, mid,            // mid = média (image, vidéo ou dessin)
             x, y, s, r, flip,   // position, taille, rotation
             mode, op, mask, msoft, mang, minv, crop, adj,
             t0, t1, fade, loop, speed, frozen,             // temps
             fx, fxAng, fxAmp, fxN, fxDecay, fxRate, fxAnim, fxDark,  // mouvement
             strokes, over }],   // pastel : traits et « sur la lumière »
  light: { x, y, shape, size, soft, int, hour, shade, atm, mat, haze, grain },
  len: 15, rhythm: { k, every }
}
```

Les médias eux-mêmes (`media`, une `Map`) restent hors de l'état : ce sont des fichiers de l'appareil.

## Version installable (site public seulement)

- `manifest.webmanifest` : nom, icônes, couleurs, ouverture en plein écran. Le lancement depuis l'icône arrive dans la mesure d'audience avec `utm_source=app`.
- `sw.js` : passe d'abord par le réseau, pour que les mises à jour arrivent, et se rabat sur la copie locale hors connexion. Le nom de son cache change à chaque version.
- `installApp()` : bouton « Installer l'app » du guide, qui ouvre l'invite du navigateur ou explique la marche à suivre sur iPhone.
- Rien de tout cela dans l'artefact Claude, qui n'autorise pas les service workers.

## Choix qui comptent

- **Un seul fichier** : l'app marche hors ligne, dans Claude comme sur GitHub Pages, sans installation.
- **Aucune bibliothèque extérieure** : rien à mettre à jour, rien qui puisse être compromis à distance.
- **Le son passe par WebAudio** : on peut à la fois l'entendre, le mesurer (rythme) et l'enregistrer dans la vidéo.
- **La silhouette sans IA** : un fond appris par médiane approchée ; ça marche avec un plan fixe.
- **Les traits de pastel sont des données**, pas des pixels : Retour, Favoris et duplication les rejouent à l'identique.

## Limites connues

- Il faut WebGL2 : iPhone sous iOS 15 ou plus récent, et la plupart des Android depuis 2017.
- Beaucoup de vidéos 4K à la fois peuvent saturer la mémoire d'un téléphone. Au-delà de 6 vidéos, l'app prévient. Si l'affichage tombe quand même, elle propose de recharger.
- Une vidéo d'une heure pèse environ 2 Go. Elle s'écrit sur le stockage du navigateur quand c'est possible, sinon en mémoire.
