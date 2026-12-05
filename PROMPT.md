# Prompt : logiciel de gestion BRICO AIT

Tu reprends le développement de **BRICO AIT Gestion**, un logiciel de gestion commerciale (type GlobusPro Gold) fait sur mesure pour **BRICO AIT**, magasin d'accessoires de cuisine, dressing, quincaillerie et fournitures de menuiserie à Hay El Farah, Agadir (Maroc). Le propriétaire est Yassine (administrateur).

## Contexte technique
- **Dépôt GitHub** : `yassineaitmbarek03-collab/brico-ait-gestion`, branche `main`.
- **Application en ligne (PWA)** : https://yassineaitmbarek03-collab.github.io/brico-ait-gestion/
- **Source unique** : `src/app.html` (HTML + CSS + JavaScript vanilla, sans framework ni build npm).
- **Build** : `python3 tools/build.py` génère `index.html` (racine) et `docs/` avec `manifest.webmanifest`, `sw.js` (service worker, cache versionné) et les icônes. Il faut toujours reconstruire avant de committer.
- **Stockage** : IndexedDB (base `bricoait`, store `kv`, clé `bricoait-gestion-ar-v1`), avec repli sur localStorage et migration automatique de l'ancien localStorage. Toutes les données sont dans un objet `S` (`S.v === 1`). `migrate(S)` ajoute les champs manquants sans jamais rien supprimer.
- **Fonctionne 100 % hors ligne** une fois ouverte une première fois. `navigator.storage.persist()` est demandé.
- **Architecture du code** : délégation d'événements (`data-a` → objet `ACT`, `data-c` → `CH` (change), `data-i` → `IN` (input)), routage par hash sur l'objet `VIEWS`, `render()` reconstruit la vue.
- **Langues** :
  - Interface en **arabe (RTL)**.
  - **La caisse (POS) est en français** (LTR), y compris l'entrée de menu « Caisse ».
  - **Factures, tickets et noms d'articles en français**.
  - Les montants à l'écran passent par `dh()` (arabe) ou `dhF()`/`dhL()` (français, « DH »).
- **Testé** avec Playwright (Chromium) : aucune erreur JS, téléphone (390 px) et PC.

## Fonctionnalités réalisées
1. **Connexion par code PIN** pour chaque utilisateur (admin par défaut 1234, vendeur 0000, à changer). Rôles : **admin** et **vendeur**. Le vendeur ne voit pas le prix d'achat, la marge, la trésorerie, les rapports ni les paramètres, et sa remise est plafonnée à 5 %.
2. **Caisse (POS)** en français :
   - recherche, catégories, scanner code-barres caméra (BarcodeDetector) et scanner USB (code + Entrée) ;
   - Ticket / Facture / BL / Devis ;
   - prix détail et gros (`pv`, `pv2`), remise fixe par client ;
   - paiements Espèces / Carte / Crédit / Chèque / Virement ;
   - plafond de crédit (dépassement possible seulement avec l'admin) ;
   - multi-dépôt (Magasin / Dépôt) ;
   - affiche l'emplacement (A1, A2…).
3. **Documents** :
   - facture marocaine légale : ICE, IF, RC, Patente, CNSS, RIB, colonnes HT, TVA par taux, montant en lettres en français (`frWords`) ;
   - ticket 80 mm ;
   - impression et PDF (CSS print) ;
   - envoi WhatsApp (wa.me) ;
   - devis transformé en facture.
4. **Retours / Avoirs (AV)** liés à la vente d'origine : le stock revient, remboursement en espèces ou déduction du crédit. **Aucune facture n'est jamais supprimée.**
5. **Achats** :
   - bon d'achat (crédit, espèces, chèque, virement) ;
   - mise à jour du stock et du **coût moyen pondéré (AVCO)**, avec le dernier prix d'achat gardé dans `pal` ;
   - **suggestion de commande** : articles sous le minimum ou couvrant moins de 15 jours de ventes, quantité pour environ 45 jours, groupés par dernier fournisseur, avec envoi du bon de commande par WhatsApp et création du bon d'achat pré-rempli.
6. **Articles et stock** :
   - stock par dépôt, historique des mouvements, transferts entre dépôts ;
   - **emplacements** par dépôt (A1, A2… dans `a.loc[depot]`), recherche par emplacement ;
   - import Excel/CSV avec modèle (colonnes `code`, `nom`, `categorie`, `marque`, `unite`, `pa`, `pv`, `pv2`, `tva`, `min`, `stock`, `stock depot`, `barcode`, `emplacement`, `emplacement depot`) et export Excel (SheetJS chargé à la demande, repli en CSV).
7. **Inventaire** : comptage physique par dépôt, trié par emplacement, écarts et valeur, application qui corrige le stock.
8. **Fabrication de kits** : création, modification et suppression des kits, puis production qui décrémente les composants.
9. **Clients** :
   - plafond et statut (OK, à risque, bloqué) ;
   - encaissements ;
   - rappel de crédit par WhatsApp ;
   - onglet **« meilleurs clients »** classés par nombre d'achats (30 jours, 3 mois, 1 an) ;
   - onglet **« clients absents »** : clients qui achetaient (au moins 2 achats) et ne viennent plus depuis 15, 30, 60 ou 90 jours, avec leur rythme habituel, un drapeau « inhabituel », WhatsApp « vous nous manquez » et un bouton d'appel.
10. **Fournisseurs** : solde, paiements, **ancienneté des dettes** (moins de 30 jours, 30 à 60, 60 à 90, plus de 90), export Excel.
11. **Trésorerie** : caisses, banques, transferts, chèques (en cours, encaissé, impayé, avec échéances), dépenses par catégorie.
12. **Clôture de caisse** :
    - le vendeur compte « à l'aveugle » sans voir le montant attendu, et peut ajouter une note ;
    - l'admin voit l'écart ;
    - **toute clôture avec écart (en plus ou en moins) crée une alerte pour l'admin** : fenêtre à la connexion, alerte sur le tableau de bord, compteur sur le bouton des alertes. L'alerte reste jusqu'au clic sur « vu ✓ », qui est enregistré dans le journal.
    - Après une clôture par l'admin, le logiciel propose d'envoyer la sauvegarde.
13. **Rapports** (période : 30 jours, ce mois, mois précédent, année, ou dates libres) :
    - CA, marge, retours, dépenses, bénéfice net ;
    - **articles les plus mouvementés** classés par **nombre de ventes** (pas par chiffre d'affaires) ;
    - **⭐ articles stars** : vendus souvent ET à forte marge (au-dessus des médianes), plus une matrice en 4 groupes (stars, rotation à faible marge, forte marge mais peu vendus, faibles) avec un conseil pour chaque groupe ;
    - **stock dormant** (30, 60, 90 ou 180 jours sans vente, avec sa valeur) ;
    - CA et marge par catégorie ;
    - **ancienneté des créances clients**, calculée en affectant le solde aux factures à crédit les plus récentes ;
    - export Excel de chaque tableau et export des ventes HT/TVA/TTC pour le comptable.
14. **Tableau de bord** : CA du jour et sur 30 jours, marge, dépenses, bénéfice net, caisses, banques, crédit clients, graphique sur 30 jours, articles les plus mouvementés, alertes (chèques à échéance, stock bas, clients au-dessus du plafond, écarts de caisse).
15. **Journal d'audit** (`S.logs`) : qui a fait quoi et quand. Il n'est jamais effacé et s'exporte en Excel.
16. **Multi-société** (sélecteur en haut) et paramètres société (champs légaux).
17. **Sauvegardes** :
    - sauvegarde manuelle en JSON (partage vers Drive ou WhatsApp, ou téléchargement) et restauration ;
    - **7 copies automatiques quotidiennes** dans le téléphone, restaurables en un clic ;
    - indicateur « stockage protégé ✓ ».
18. **Démarrage** : données de démonstration, bouton « commencer avec un magasin vide » et bouton pour remettre la démo.
19. **Casse et pertes** (menu « الكسر والضياع », accessible à tous) :
    - déclaration avec article, dépôt, quantité, cause (casse, vol, défaut fournisseur, perdu, abîmé, erreur, autre) et note ;
    - l'utilisateur et l'heure sont enregistrés ;
    - le stock diminue avec un mouvement tracé ;
    - le vendeur ne voit que ses propres déclarations ;
    - l'admin voit la valeur, les totaux par cause et par employé, et l'export Excel ;
    - jamais supprimé : l'annulation par l'admin remet le stock et garde la trace.
    - Les pertes (déclarations + écarts d'inventaire au coût) sont déduites du bénéfice net (tableau de bord et rapports).
20. **Hausses de prix d'achat** :
    - détection d'une hausse d'au moins 5 % entre deux achats (sur 90 jours) ;
    - impact sur la marge ;
    - nouveau prix détail et gros proposé, en gardant l'ancienne marge ;
    - application seulement après « appliquer » puis « confirmer » ;
    - bouton « ignorer » ;
    - section dans Achats et fenêtre juste après un achat concerné.
21. **Protection contre les erreurs** :
    - prix minimum facultatif par article (`pmin`), sinon le coût ;
    - vente sous le minimum ou à perte, ou dépassement du plafond de crédit : confirmation pour l'admin, et pour le vendeur **code PIN du gérant saisi sur place** ;
    - les tentatives refusées et les autorisations sont enregistrées dans le journal, avec `d.auth` sur le document ;
    - alerte « articles vendus sous le coût » (détail ou gros) ;
    - les modifications de prix inhabituelles (plus de 25 %, ou sous le coût) demandent une confirmation et sont marquées ⚠️ dans le journal.
22. **Performance** testée avec 5 000 articles et 50 000 ventes : chargement en moins d'une seconde. La grille de caisse est limitée à 60 articles et la liste des articles à 300 (la recherche sert à trouver le reste).

## Règles à respecter
- Écrire au propriétaire en **darija marocaine en lettres arabes** (jamais en lettres latines), de façon simple, **une seule étape à la fois**, et lui demander une capture d'écran.
- Être un conseiller franc : donner des chiffres, des risques et des priorités.
- Ne jamais supprimer de données dans `migrate()`. Ne jamais supprimer une facture : on corrige toujours par un avoir.
- **Ne jamais mettre une clé API dans le dépôt** (il est public).
- **Ne jamais renommer le compte ou le dépôt GitHub** : l'adresse changerait et l'application s'ouvrirait vide (les données sont liées à l'adresse).
- Après chaque modification : tests Playwright, `python3 tools/build.py`, commit, push. L'application se met à jour toute seule quand on la rouvre.

## Reste à faire (proposé, pas encore décidé)
1. **Synchronisation cloud** : plusieurs appareils et plusieurs magasins, suivi en direct depuis la maison, sauvegarde automatique hors du téléphone, alertes envoyées au téléphone de l'admin. C'est la priorité si un deuxième magasin ou un vendeur sur son propre téléphone arrive. En attente : savoir s'il y a un PC au comptoir.
2. **Ouverture de caisse** avec fond de caisse (le matin), à intégrer dans le calcul de la clôture.
3. Renommer « إغلاق الكاسة » en « Clôture de caisse » (si le propriétaire le veut).
4. **Groupe 2 validé** : plusieurs fournisseurs par article avec comparaison (transport compris) ; rapports avancés (jour de la semaine, panier moyen, taux de retour, comparaison mensuelle et annuelle) ; rentabilité réelle par client (remises, retours, impayés).
5. **Groupe 3 validé** : étiquettes code-barres (plusieurs formats) ; budget des dépenses par catégorie ; prévision de trésorerie sur 30, 60 et 90 jours.
   Écartés pour l'instant : pointage des présences, points de fidélité, budget d'achat par fournisseur, centre de notifications complet, rentabilité par magasin (à faire avec le cloud).
6. Droits personnalisés par utilisateur (au-delà des rôles admin et vendeur).
7. Assistant vocal IA (plus tard, avec la clé API derrière un Cloudflare Worker, jamais dans le dépôt).
