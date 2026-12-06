# BRICO AIT Gestion

Logiciel de gestion commerciale pour BRICO AIT (Agadir), en arabe : caisse, ventes, achats,
stock multi-dépôt, fabrication de kits, crédit clients, chèques, trésorerie, utilisateurs et droits.

- `src/app.html` : le code source de l'application (un seul fichier).
- `tools/build.py` : fabrique l'application installable (PWA) à la racine et dans `docs/`.
- `index.html`, `docs/` : la version publiée par GitHub Pages (générée, ne pas modifier à la main).

Les données restent sur l'appareil (stockage du navigateur). Faire une sauvegarde
(Paramètres → النسخة الاحتياطية) chaque jour.

Mise à jour : modifier `src/app.html`, lancer `python3 tools/build.py`, puis commit et push.

## Devis Cuisine (pour les artisans)

- `src/devis.html` : l'application Devis Cuisine (mesures, caissons, débitage, accessoires, devis, 3D).
- Publiée dans `docs/devis/` par `tools/build.py` : https://yassineaitmbarek03-collab.github.io/brico-ait-gestion/devis/
- Le service worker de la gestion ignore `/devis/` ; le devis a son propre service worker.
