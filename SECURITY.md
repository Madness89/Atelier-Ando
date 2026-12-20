# Sécurité

## Ce qui est protégé, et comment

| Risque | Protection |
|---|---|
| Fuite des images, vidéos, sons ou dessins | Tout reste sur l'appareil. La CSP n'autorise qu'un seul domaine sortant (la mesure d'audience, qui ne reçoit que des noms d'action et des chiffres) ; l'artefact Claude bloque tout appel extérieur |
| Script malveillant injecté (XSS) | CSP sans `unsafe-inline` pour les scripts : seules les empreintes exactes des scripts de l'app s'exécutent. Le texte saisi (noms de favoris, noms de fichiers) passe par `textContent`, jamais par du HTML (règle R5) |
| Bibliothèque ou service tiers compromis | Aucune bibliothèque, aucune police chargée de l'extérieur (règle R3). Les polices sont intégrées (licence SIL OFL) |
| Code fabriqué à partir de texte | `eval`, `new Function` et `document.write` sont interdits (R4) |
| Clés secrètes dans le dépôt | Le dépôt n'en contient aucune et n'en a pas besoin. Le garde-fou bloque tout ce qui y ressemble (R7) |
| Chaîne de publication détournée | Actions GitHub officielles, épinglées par empreinte (R10) ; droits minimaux ; mises à jour proposées par Dependabot |
| Modification non vérifiée en ligne | La publication relance le garde-fou ; `main` est protégée (vérification `verify` obligatoire, pas d'envoi forcé) |
| Données locales abîmées | Les favoris lus depuis le stockage local sont validés avant usage |

## Données conservées

Seulement les favoris, dans le stockage du navigateur du visiteur. Rien sur un serveur. Voir [CONFIDENTIALITE.md](CONFIDENTIALITE.md).

## Signaler un problème

Ouvrir une « issue » sur ce dépôt, sans y mettre de données personnelles.

## Règle du projet

Aucun outil, dépôt, service ou bibliothèque tiers n'est ajouté sans examen de sécurité préalable et sans l'accord de Mad.
Le seul service tiers est Umami Cloud (mesure d'audience), examiné le 20/12/2026 : logiciel open source (licence MIT),
sans cookie, l'adresse IP n'est pas conservée, et l'app n'envoie que des noms d'action et des chiffres.
Son script n'est pas chargé : l'app envoie elle-même ses signaux, vers un seul domaine (`gateway.umami.is`).
GoatCounter, examiné d'abord, a été écarté : site inaccessible pour Mad et pannes répétées en 2026.
