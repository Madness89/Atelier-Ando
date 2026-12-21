# Confidentialité

**Tes images, vidéos, sons et dessins ne quittent jamais ton appareil.** L'app les traite dans le navigateur
et n'a aucun serveur.

## Mesure d'audience (version publique seulement)

Sur https://atelier.madness-art.com uniquement (et l'ancienne adresse https://madness89.github.io/Atelier-Ando/, qui y renvoie), l'app envoie à Umami Cloud :

- **une ouverture**, avec la page, le site d'où vient la visite, le lien marqué éventuel (`utm_source`),
  la taille d'écran et la langue du navigateur ;
- **les fonctions utilisées**, avec quelques chiffres : import (nombre d'images et de vidéos), pastel, musique, rythme,
  mouvement, silhouette, favori, composition abstraite, export image (format, nombre de calques),
  export vidéo (durée, format, avec ou sans son), partage (canal choisi), compos enregistrées (image ou vidéo, nombre), film (nombre de compos, durée), partage direct (nombre de fichiers, jamais leur contenu ni l'app choisie), sens des images (droit ou libre) ;
- **la fin de visite** : durée, nombre de calques et de vidéos, musique ou non.

Umami en déduit de lui-même le pays, la région et la ville, l'appareil, le navigateur et le système, puis jette l'adresse IP.
Aucun cookie, aucun identifiant stocké chez le visiteur, jamais le contenu créé ni un nom de fichier.
Si le navigateur demande à ne pas être suivi (« Do Not Track » ou « Global Privacy Control »), rien n'est envoyé.

Sur la version Claude, aucune mesure : l'artefact bloque tout appel extérieur.

## Ce qu'on ne peut pas savoir

Qui sont les visiteurs, nommément. C'est voulu : le RGPD l'interdit sans consentement, et l'app n'en a pas besoin.

## Stockage local

Les favoris restent dans le navigateur de chacun. Ils se suppriment depuis l'app (×) ou en vidant les données du site.

Les compos aussi : leur état, leur vignette et une copie des images, vidéos et musiques qu'elles utilisent sont gardés dans le
stockage du navigateur, sur l'appareil seulement (IndexedDB). Rien n'est envoyé nulle part. Une compo se supprime depuis l'app
(×, puis « Supprimer ») ; les fichiers qu'aucune autre compo n'utilise partent avec elle. Vider les données du site efface tout.
Les fichiers partagés depuis une autre app passent par un cache local du navigateur, vidé dès qu'ils sont dans le montage.
