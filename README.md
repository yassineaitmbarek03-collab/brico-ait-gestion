# BRICO AIT Gestion

Logiciel de gestion commerciale pour BRICO AIT (Agadir), en arabe : caisse, ventes, achats,
stock multi-dépôt, fabrication de kits, crédit clients, chèques, trésorerie, utilisateurs et droits.

- `index.html` : le code source de l'application (un seul fichier).
- `tools/build.py` : fabrique l'application installable (PWA) dans `docs/`.
- `docs/` : la version publiée par GitHub Pages, à installer sur le téléphone ou le PC.

Les données restent sur l'appareil (stockage du navigateur). Faire une sauvegarde
(Paramètres → النسخة الاحتياطية) chaque jour.

Mise à jour : modifier `index.html`, lancer `python3 tools/build.py`, puis commit et push.
