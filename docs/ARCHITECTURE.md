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
| moments tenus | `activeMoment`, `withLook`, `wireTenir`, `uiMoment` | une composition gardée de t à t + d sur la ligne de temps ; hors des moments, la composition de base |
| compos | `DB`, `saveNow`, `loadCompo`, `openCompo`, `newCompo`, `keepHeld`, `saveMenu`, `saveCompos`, `receiveShared` | compositions gardées sur l'appareil, ouverture, partage reçu |
| composition abstraite | `abstractComp`, `meanLuma` | tirage au hasard, rejet des résultats trop sombres ou brûlés |
| export | `exportImg`, `exportVid`, `stopRec`, `recSink`, `fixMp4`, `shareFiles`, `save` | 4K, vidéo de toute durée, écrite sur le disque au fil de l'eau |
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
             pli, pliAx, pliSide, pliSeam,                           // pli : sens, axe, côté gardé, couture
             strokes, over }],   // pastel : traits et « sur la lumière »
  light: { x, y, shape, size, soft, int, hour, shade, atm, mat, haze, grain, am },   // am : Amorce
  len: 15, rhythm: { k, every },
  moments: [{ id, t, d, look: { layers, light } }]   // compositions tenues de t à t + d
}
```

**Tenir.** La première composition abstraite d'une série garde l'état d'avant (`absBase`). « tenir » range la composition
affichée dans `S.moments` et remet l'état d'avant dans `S`. À chaque image, `loop()` cherche le moment en cours et
prête son `look` à `S` le temps du dessin (`withLook`), sans toucher aux vidéos ni au son : elles suivent la même
ligne de temps. Un fondu de 0,9 s fait l'entrée et la sortie. Toucher l'image pendant un moment rend la main à la base.

**Sens des images.** `STR` (préférence de l'appareil) dit si l'app est en « Droit » ou en « Libre ». En Droit, les gestes ne changent pas
`r` et `abstractComp` ne penche rien. Le quart de tour vit sur le média (`md.turn`, gardé dans la compo) pour suivre chaque tirage.

Les médias eux-mêmes (`media`, une `Map`) restent hors de l'état : ce sont des fichiers de l'appareil.

## Compos (stockage sur l'appareil)

Une base IndexedDB `atelier-ando` à deux tiroirs :

- `compos` : `{ id, name, parent, at, th, js, mus, media }`. Une tenue porte dans `parent` la compo d'où elle vient : le panneau
  la déplie juste après sa compo quand celle-ci est ouverte ; si la compo est supprimée, ses tenues remontent dans la rangée. `js` est l'état `S` en JSON ; `media` dit, pour chaque numéro de média de
  cet état, comment le faire renaître : un fichier (`key`), une image de démonstration (`demo`, par son nom) ou un dessin vide
  à sa taille (les traits sont dans l'état) ; `th` est une vignette rendue à part (`thumbNow`).
- `fichiers` : le fichier d'origine de chaque média importé, sous la clé nom|taille|type|date. Un seul exemplaire, partagé
  entre toutes les compos qui s'en servent ; `gcFiles` efface ceux qu'aucune compo n'utilise plus.

`commit()` programme un enregistrement 1,2 s plus tard (`scheduleSave`) ; passer en arrière-plan l'écrit tout de suite.
Une compo naît au premier changement qui contient un média à soi (la démonstration seule n'en crée pas). La compo ouverte
est notée dans `localStorage` et revient au lancement (`resume`). `loadCompo` recrée les médias avec de nouveaux numéros,
réécrit l'état en conséquence, relève `nid` au-dessus des numéros de calques et de moments, puis libère les médias de la compo
précédente. « tenir » range aussi la composition tenue comme une compo à part (`keepHeld`).

`saveCompos` ouvre chaque compo choisie à son tour, la cale sur son instant `t` (celui de la vignette), la rend et la télécharge, puis
rouvre la compo de départ. Pendant ce temps, `BATCH` bloque l'enregistrement automatique : rien n'est réécrit dans Compos.

**Film.** `filmOf` réunit les compos en une seule : chaque compo devient un moment (`S.moments`), les médias communs ne sont chargés
qu'une fois, et `L.t0` est recalculé pour qu'une vidéo présente dans deux plans continue. `FILM` dit quel plan joue ; `filmSound`
fond les sons et cale en avance les vidéos du plan suivant. L'export est celui d'une vidéo ordinaire.

**Départ du son.** `soundOf` lit le son d'une compo rangée pour le curseur ; `soundT` traduit la seconde choisie en instant de la ligne de temps.

**Règle du son.** `leader` désigne le son qui commande ; `syncMedia` ne le déplace que si l'instant a été choisi (`true`) ou en fin de boucle (`'wrap'`).

Le temps : `tickTL` suit la musique, sinon la plus longue vidéo qui joue (`videoClock`). `hearNow` relève l'instant entendu juste avant
d'ouvrir une autre compo, pour que le son ne saute pas.

Partage depuis une autre app : le manifeste déclare `share_target` ; `sw.js` reçoit l'envoi (`POST ./partage`), pose les
fichiers dans le cache `atelier-ando-partage`, puis ouvre l'app avec `?partage=1`. N'importe quel site pouvant envoyer un formulaire
à cette adresse, rien n'entre sans accord : `askShared` montre ce qui est reçu et attend « Ajouter » ; seuls les images, vidéos et
sons passent (20 au plus). Testé par `_dev/compos_test.py`, envoi piégé compris.
Raccourcis de l'icône : `?ouvrir=nouvelle`, `?ouvrir=abstraite`, `?ouvrir=compos`.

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
