# Atelier Ando

Atelier de fusion d'images et de vidéos, sous une lumière naturelle à la manière de Tadao Ando.
On empile autant de médias qu'on veut en calques (modes de fusion, masques, mouvements, temps).
Une lumière qu'on déplace au doigt porte la composition. On peut y ajouter sa musique et dessiner au pastel,
puis exporter en image 4K ou en vidéo de la durée voulue.

- **App en ligne (version publique)** : https://atelier.madness-art.com (l'ancienne adresse https://madness89.github.io/Atelier-Ando/ y renvoie)
- **Version Claude (artefact)** : https://claude.ai/artifact/B3zqscqxoVFCv86LgagTvc
- **Auteur** : Mad (fondateur). Tous droits réservés, voir [LICENSE](LICENSE).

## Ce que fait l'app

| Partie | En bref |
|---|---|
| Calques | Images et vidéos sans limite, en PIP ou plein cadre ; 18 modes de fusion avec vignettes, opacité, 12 masques, découpe, couleur, vitesse, gel |
| Lumière | 7 formes (fente, fenêtre, oculus, verre d'eau, feuillage, voile, albâtre) ou éteinte, heure de l'aube à la nuit, 6 ambiances, matière béton ou eau, Amorce (grain, chaleur et lumière qui fuit d'une pellicule) |
| Mouvement | Filé, échos, traces : des silhouettes en plusieurs mouvements ; « Ce qui bouge » isole la personne d'une vidéo |
| Sens | « Droit » par défaut : rien ne penche ; « Libre » pour tourner ; redresser d'un geste ; quart de tour pour une vidéo filmée couchée |
| Pli | Un calque se replie sur lui-même le long d'un axe, vertical ou horizontal, avec une couture nette ou fondue |
| Temps | Ligne de temps : chaque calque apparaît au moment choisi, avec un fondu |
| Son | Son des vidéos, musique ajoutée, mélange des volumes ; l'image respire sur les temps forts |
| Pastel | Dessin au doigt (pastel gras, craie, gomme ; main levée, ligne, arc, rond, carré) |
| Composition abstraite | Tire un accord complet à l'infini ; les vidéos jouent toujours, les dessins restent |
| Tenir | Garde une composition abstraite 3 s (ou tant que le doigt reste posé) sur la vidéo qui continue, puis revient à la composition d'avant ; les moments tenus se règlent dans Temps et passent dans l'export ; chaque composition tenue est aussi gardée dans Compos |
| Le texte | Toucher le titre « Atelier Ando » ouvre le texte de l'atelier ; les Nouveautés sont à un geste |
| Compos | Chaque composition s'enregistre seule sur l'appareil (médias, dessins, musique, lumière, moments) et revient à la réouverture de l'app ; les retrouver, les nommer, les supprimer, en commencer une nouvelle ; en enregistrer une, plusieurs ou toutes en image 4K ou en vidéo, ou les enchaîner dans un seul film, en choisissant où commence le son ; le son continue d'une compo à l'autre |
| Favoris | Garde un réglage réussi et l'applique à d'autres images |
| Export | Image 4K (PNG) ; vidéo de 8 s à 1 h, libre, ou d'un tour complet de la piste, son compris, à partir de l'instant en cours ; « Partager » vers une autre app (10 fichiers et 50 Mo au plus) |

## L'installer comme une app

Sur la version publique, l'app s'installe sur l'écran d'accueil, avec son icône « Fente » (une fente de lumière dans le béton).
Elle s'ouvre en plein écran et marche même hors connexion.

- **Android** : Chrome propose « Installer l'application ». Sinon : menu ⋮, puis « Ajouter à l'écran d'accueil ».
  Le guide de l'app (toucher le titre) a aussi un bouton « Installer l'app ».
- **iPhone** : dans Safari, Partager, puis « Sur l'écran d'accueil ».

Une fois installée sur Android, l'app apparaît dans le menu Partager des autres apps (Google Photos, galerie) : la photo
ou la vidéo partagée arrive dans le montage. Un appui long sur l'icône propose Nouvelle composition, Composition abstraite et Mes compos.

## Où sont les choses

```
index.html            l'app publiée (générée, ne pas modifier à la main)
dist/artefact.html    la même app pour Claude (générée)
src/app.html          le code source de l'app (HTML, CSS, JavaScript, shaders)
src/demo.js           les 3 images de démonstration
src/fonts/            polices intégrées (licence SIL OFL)
src/brand/            logo et icônes (générés par _dev/logo.py)
src/manifest.webmanifest, src/sw.js   fiche d'installation et fonctionnement hors ligne
manifest.webmanifest, sw.js, icons/   leurs versions publiées (générées)
_dev/build.py         construit index.html et dist/artefact.html depuis src/
_dev/check.py         garde-fou de sécurité (règles R1 à R10)
_dev/smoke_test.py    test de fumée dans un vrai navigateur
_dev/pwa_test.py      test de la version installable et du hors-ligne
_dev/compos_test.py   test des compos : fermeture et réouverture, tenir, partage, raccourcis
_dev/fixtures/        images et vidéo neutres pour les tests (aucune œuvre)
_dev/logo.py          dessine le logo et les icônes
_dev/REGLES.md        registre des règles et de leur origine
docs/ARCHITECTURE.md  comment l'app est construite
docs/RETRAVAILLER.md  comment la modifier pas à pas
SECURITY.md           modèle de sécurité
CONFIDENTIALITE.md    ce que l'app sait (et ne sait pas) des visiteurs
CHANGELOG.md          historique des versions
CLAUDE.md             consignes pour toute session Claude qui travaille ici
```

## Travailler dessus en 3 commandes

```bash
python3 _dev/build.py        # reconstruit l'app depuis src/
python3 _dev/check.py        # garde-fou : doit dire « tout est conforme »
python3 _dev/smoke_test.py   # test dans Chrome (pip install playwright==1.63.0)
```

Chaque envoi sur GitHub relance ces vérifications (onglet **Actions**, vérification `verify`).
La version publique se met à jour toute seule quand `main` change, après un nouveau passage du garde-fou.
`main` est protégée : on n'y entre que par une demande de fusion dont la vérification `verify` est verte ; ni écrasement ni suppression.

## Audience

La version publique mesure les visites de façon anonyme avec Umami Cloud, sans cookie ni adresse IP gardée.
Tableau de bord : https://cloud.umami.is (compte de Mad). On y lit le nombre de visiteurs, leur pays, région et ville,
l'appareil, le navigateur, la langue, le site d'où ils viennent, la durée des visites et les fonctions utilisées
(imports, pastel, musique, mouvements, exports, partages). Pour savoir par quel canal arrive une visite,
partage un lien marqué, par exemple `https://atelier.madness-art.com/?utm_source=instagram&utm_medium=partage`.
Le menu Exporter de l'app les prépare. L'identifiant du site Umami se règle dans `AUDIENCE`, au début de `src/app.html`.
La porte secrète au bout de « La visite » sur madness-art.com (une fente de lumière chaude, visible dès la sortie, avec la phrase « passe par la lumière »)
mène ici avec `utm_source=madness-art&utm_medium=porte-secrete` : ces visites se lisent à part dans Umami.
Détails dans [CONFIDENTIALITE.md](CONFIDENTIALITE.md).
