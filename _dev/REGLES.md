# Registre des règles

Chaque règle a une origine. Le garde-fou `_dev/check.py` applique les règles R, les autres guident le travail.

| Règle | Contenu | Origine |
|---|---|---|
| R1 | `index.html` et `dist/artefact.html` sont toujours reconstruits depuis `src/`, jamais retouchés | Mise en place GitHub, 20/12/2026 |
| R2 | La version publique porte une CSP stricte (scripts par empreinte, un seul domaine sortant ; service worker et manifeste du site seulement) | Audit de sécurité, 20/12/2026 ; app installable, 20/12/2026 |
| R3 | Aucune ressource chargée de l'extérieur | Audit : les polices Google transmettaient l'IP des visiteurs |
| R4 | Ni `eval`, ni `new Function`, ni `document.write` | Audit de sécurité |
| R5 | Aucune valeur variable dans du HTML sans examen ; le texte saisi passe par `textContent` | Audit : le nom d'un favori pouvait injecter du HTML |
| R6 | Le stockage local est toujours lu dans un `try` | Fiabilité : stockage absent ou plein selon les navigateurs |
| R7 | Aucun secret dans le dépôt | Règle de Mad sur la sécurité des dépôts |
| R8 | La mesure d'audience ne vise que le domaine examiné (Umami), respecte « Ne pas me suivre » et n'envoie jamais de contenu | Demande de Mad (tout mesurer sur les visiteurs, savoir d'où ils viennent), dans le cadre du RGPD |
| R9 | `index.html` reste sous 2 Mo | Utilisable par tous, même en 4G |
| R10 | Actions GitHub épinglées par empreinte, permissions minimales | Règle de Mad sur les outils tiers |
| — | Aucun outil, dépôt ou service tiers sans examen de sécurité et accord de Mad | Règle de Mad, 19/12/2026 |
| — | Seul le travail vérifié atteint `main` (demande de fusion, `verify` vert) | Règle de Mad, reprise de FLÂNE |
| — | Vérification par capture du rendu réel avant toute livraison | Règle de Mad |
| — | La fusion d'images reste le cœur de l'app ; esprit naturel et abstrait, jamais « trop IA » | Brief d'Ando Atelier v5 et refus successifs |
