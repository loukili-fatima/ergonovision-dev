# Journal de bord
# Journal de bord

- Ce que j'ai fait : Création de l'arborescence complète du projet ErgonoVision (src, database, docs, essais), configuration de Git/GitHub et test de la webcam.
- Ce qui a bloqué : Erreurs de chemin dans le terminal, fichier créé dans .venv au lieu de la racine, et conflit de pilote caméra (MSMF) sous Windows.
- Comment je l'ai réglé : Utilisation des commandes PowerShell dans le bon dossier, création d'un seul venv propre, et ajout de cv2.CAP_DSHOW dans test_cam.py.


- **Fait :** Réalisation des exercices Python (variables, saisie, conditions, listes, dictionnaires, fonctions, match/case et boucle while walrus) dans `essais/bases_python.py`.
- **Bloqué :** Erreur de syntaxe car le corps de la fonction `choisir_alerte` était commenté, et la boucle `while` redemandait une valeur en continu.
- **Réglé :** Décommenté le corps de la fonction (`Ctrl + :`) et utilisé le mot `stop` pour quitter la boucle proprement.



## Étape 3 : module camera.py
- Ce qui a été fait : création des fonctions `ouvrir_camera`, `lire_image` (avec effet miroir) et `fermer_camera`, affichage du texte `q : quitter` et de la taille de l'image, puis fusion sur `main` via une branche `python/camera`.
- Problème rencontré : Git Bash ne s'ouvrait pas dans VS Code 
- Solution : utilisation de PowerShell à la place de Git Bash, et `Ctrl + C` pour annuler la commande bloquée.




## Étape 4 : module vision.py
- Ce qui a été fait : détection des 33 points du corps avec MediaPipe, conversion en pixels, et dessin des 5 points utiles (nez, oreilles, épaules) reliés par une ligne verte entre les épaules.
- Problème rencontré : la dernière version de MediaPipe a supprimé `mp.solutions.pose` (et la version `0.10.14` conseillée au départ n'est plus disponible).
- Solution : installation et fixation de `mediapipe==0.10.21` dans `requirements.txt`.



## Étapes 5 et 6 : mesures, alertes, score et programme console
- Ce qui a été fait :
  - Ajout du calcul des 4 mesures ergonomiques (`nuque`, `epaules`, `largeur`, `cou`) dans `src/vision.py` et validation avec `src/test_mesures.py`.
  - Ajout des seuils, de la moyenne de calibration (`moyenner`), de la comparaison à la référence (`comparer`), du choix d'alerte (`choisir_alerte` avec `match`/`case`) et du calcul du score (`calculer_score`), validés avec `src/test_alertes.py`.
  - Création du programme complet `src/main_console.py` avec calibration sur 30 images, affichage du score en temps réel et touches de test (`c`, `t`, `n`, `q`).
- Problème rencontré : erreurs `ImportError: cannot import name 'ouvrir_camera'` lors des tests sur les nouvelles branches.
- Solution : ajout et fusion définitive de `src/camera.py` dans `main` via Pull Request.




## Étape 7 : serveur Flask
- **Ce qui a été fait** : création du serveur Flask (`src/app.py`) avec un thread de capture en arrière-plan pour la webcam, le flux vidéo MJPEG (`/video`), les routes API (`/api/etat`, `/api/calibrer`, `/api/pause`, `/api/ajouter_minutes`) et une page de test provisoire (`src/templates/index.html`).
- **Compris sur les threads** : le thread de capture tourne en parallèle du serveur Flask. Il lit la webcam en continu et met à jour le dictionnaire `etat` sans bloquer les requêtes du navigateur ; les routes API lisent `etat` ou écrivent dans `commandes`.
- **Blocages corrigés** :
  - Suppression d'une ligne parasite en fin de fichier dans `src/app.py` (ligne 147) qui provoquait une `SyntaxError`.
  - Après modification du commit avec `git commit --amend`, envoi forcé de la branche avec `git push -u origin flask/backend --force-with-lease` pour résoudre le rejet `non-fast-forward`.



  ##  — Liaison UI / Flask / MySQL & préparation étape 10
- **Code** : finalisation de la liaison entre l'interface (`src/static/app.js`), Flask (`src/app.py`) et la couche base (`src/db.py`), avec `.env` exclu via `.gitignore`.
- **État MySQL** : blocage persistant `1045 (28000): Access denied` sur `employe@localhost` et `medecin@localhost` (`503` sur `/api/historique` et échec d'ouverture de session) ; vérification/alignement des comptes à faire côté binôme.
- **Suite (étape 10)** : assemblage et tests finaux (parcours employé, parcours médecin, contrôle des droits/triggers, nettoyage des données de test) dès confirmation des accès MySQL.



##Intégration MySQL, correction `rapport_hebdo` et validation

- **Environnement & accès** : service Windows `MySQL80` opérationnel avec le `venv` PowerShell sur la base `ergonovision` (`root`, `employe`, `medecin` vérifiés côté `localhost` ; mots de passe non consignés en clair).
- **Résolution des erreurs** :
  - `1045` / `1044` : accès et privilèges rétablis.
  - `1146` : import de `database/schema.sql` et `database/donnees_test.sql` via `Get-Content -Raw | & mysql.exe` (la redirection `<` étant refusée par PowerShell).
  - `1054` : alignement de la requête `lire_historique` dans `src/db.py` sur la colonne `id_rapport` de `rapport_hebdo` (`ORDER BY id_rapport DESC LIMIT 1`).
- **Validation applicative** :
  - `python src/test_liaison.py` : OK (session ouverte `12`, mesure/alerte/pause/clôture `('ok', None)`, historique `5` lignes, rapport hebdomadaire récupéré).
  - `python src/test_blocage.py` : OK (`sans pause` et `après une pause` retournent `('ok', None)`).
- **Validation SQL** :
  - Revue de `database/tests_droits.sql` et exécution de `database/tests_mysql.sql` (déclenchement attendu de `ERROR 1644` sur session sans pause ; journalisation `journal_critique` observée).
  - Contrôle des rôles : `medecin` lit `v_historique_hebdo` (5 lignes) ; un `1045` ponctuel à la saisie CLI a été noté comme point à re-vérifier si besoin avant archivage.
- **Preuves & dépôt** : captures enregistrées dans `docs/tests/` (sans mot de passe en clair), vérification de l'absence de fichiers temporaires `*-init.txt`, préparation du commit/push sur `main`.