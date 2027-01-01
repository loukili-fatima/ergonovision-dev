# ErgonoVision

## But du projet
Application de suivi ergonomique en temps réel (caméra / analyse de posture) couplée à une base MySQL pour enregistrer les sessions, mesures, alertes, pauses et rapports hebdomadaires.

## Technologies utilisées
- **Backend & vision** : Python, `venv`, `python-dotenv`, `mysql-connector-python`
- **Base de données** : MySQL 8.0 (`ergonovision`, vues, triggers, procédures stockées, rôles `employe` / `medecin`)
- **Frontend** : HTML, CSS, JavaScript

## Installation
1. Cloner le dépôt et activer l'environnement virtuel :
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt