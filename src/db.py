import logging
import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

HOTE = os.getenv("ERGO_DB_HOST", "localhost")
BASE = "ergonovision"
MOTS_DE_PASSE = {
    "employe": os.getenv("ERGO_EMPLOYE_PWD"),
    "medecin": os.getenv("ERGO_MEDECIN_PWD"),
}

OK = "ok"
BLOQUE = "bloque"
ERREUR = "erreur"


def connexion(utilisateur):
    mot_de_passe = MOTS_DE_PASSE.get(utilisateur)
    if not mot_de_passe:
        raise RuntimeError(
            f"Mot de passe manquant pour l'utilisateur MySQL '{utilisateur}' "
            f"(vérifiez le fichier .env)."
        )
    return mysql.connector.connect(
        host=HOTE,
        user=utilisateur,
        password=mot_de_passe,
        database=BASE,
        charset="utf8mb4",
    )


def ecrire(utilisateur, requete, parametres=()):
    bd = None
    try:
        bd = connexion(utilisateur)
        curseur = bd.cursor()
        curseur.execute(requete, parametres)
        bd.commit()
        return OK, None, curseur.lastrowid
    except mysql.connector.Error as erreur:
        if erreur.errno == 1644:
            return BLOQUE, erreur.msg, None
        return ERREUR, str(erreur), None
    finally:
        if bd is not None:
            bd.close()


def ouvrir_session(id_user):
    statut, message, identifiant = ecrire(
        "employe",
        "INSERT INTO session_travail (id_user) VALUES (%s)",
        (id_user,),
    )
    if statut != OK:
        logger.warning("Échec ouverture session (%s): %s", statut, message)
    return identifiant


def enregistrer_mesure(id_session, nuque, epaules, distance, score):
    statut, message, _ = ecrire(
        "employe",
        "INSERT INTO mesure (id_session, angle_nuque, incl_epaules,"
        " distance_rel, score) VALUES (%s, %s, %s, %s, %s)",
        (id_session, nuque, epaules, distance, score),
    )
    return statut, message


def enregistrer_alerte(id_session, type_alerte, zone, gravite):
    statut, message, _ = ecrire(
        "employe",
        "INSERT INTO alerte (id_session, type_alerte, zone, gravite)"
        " VALUES (%s, %s, %s, %s)",
        (id_session, type_alerte, zone, gravite),
    )
    return statut, message


def enregistrer_pause(id_session):
    statut, message, _ = ecrire(
        "employe",
        "INSERT INTO pause (id_session) VALUES (%s)",
        (id_session,),
    )
    return statut, message


def cloturer_session(id_session):
    statut, message, _ = ecrire(
        "employe",
        "CALL sp_cloturer_session(%s)",
        (id_session,),
    )
    return statut, message


def lire_historique(id_user):
    bd = None
    try:
        bd = connexion("medecin")
        curseur = bd.cursor()
        curseur.execute(
            "SELECT jour, zone, nb_alertes FROM v_historique_hebdo"
            " WHERE id_user = %s",
            (id_user,),
        )
        lignes = [
            {"jour": str(jour), "zone": zone, "nb": int(nb)}
            for jour, zone, nb in curseur.fetchall()
        ]
        curseur.execute(
            "SELECT contenu FROM rapport_hebdo WHERE id_user = %s"
            " ORDER BY id_rapport DESC LIMIT 1",
            (id_user,),
        )
        ligne = curseur.fetchone()
        rapport = ligne[0] if ligne else ""
        return {"lignes": lignes, "rapport": rapport}
    except (mysql.connector.Error, RuntimeError) as erreur:
        logger.exception("Erreur lecture historique MySQL: %s", erreur)
        return None
    finally:
        if bd is not None:
            bd.close()
