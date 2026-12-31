
import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()

COMPTES = (("employe", "ERGO_EMPLOYE_PWD"), ("medecin", "ERGO_MEDECIN_PWD"))

for compte, variable in COMPTES:
    try:
        bd = mysql.connector.connect(
            host=os.getenv("ERGO_DB_HOST", "localhost"),
            user=compte,
            password=os.getenv(variable),
            database="ergonovision",
        )
        curseur = bd.cursor()
        curseur.execute("SELECT VERSION()")
        print(compte, ": connexion réussie, serveur", curseur.fetchone()[0])
        bd.close()
    except mysql.connector.Error as erreur:
        print(compte, ": ECHEC :", erreur)