# app.py : serveur Flask (étapes 7 et 9)
import threading
import time

import cv2
from flask import Flask, Response, jsonify, render_template

import db
from camera import fermer_camera, lire_image, ouvrir_camera
from vision import (
    CONSEILS,
    GRAVITES,
    ZONES,
    calculer_score,
    choisir_alerte,
    comparer,
    creer_detecteur,
    dessiner_points,
    detecter_points,
    mesurer,
    moyenner,
)

ID_USER = 1
NB_IMAGES_CALIBRATION = 30
INTERVALLE_ENREGISTREMENT = 10

app = Flask(__name__)

etat = {
    "jpg": None,
    "personne": False,
    "calibre": False,
    "en_calibration": False,
    "score": None,
    "alerte": None,
    "conseil": None,
    "minutes": 0,
    "zones": {"nuque": True, "epaules": True},
    "erreur": None,
    "blocage": None,
    "base_ok": True,
    "info": None,
}

commandes = {
    "calibrer": False,
    "pause": False,
    "ajouter_minutes": False,
    "cloturer": False,
}


def boucle_capture():
    cap = ouvrir_camera()
    if cap is None:
        etat["erreur"] = "Impossible d'ouvrir la webcam"
        return

    detecteur = creer_detecteur()
    reference = None
    echantillons = []
    debut = time.time()
    minutes_ajoutees = 0
    id_session = None
    dernier_enregistrement = 0
    derniere_alerte = None
    info_jusqua = 0

    while (resultat := lire_image(cap))[0]:
        image = resultat[1]
        points = detecter_points(detecteur, image)

        if commandes["calibrer"]:
            commandes["calibrer"] = False
            if points is not None:
                echantillons = []
                etat["en_calibration"] = True
        if commandes["pause"]:
            commandes["pause"] = False
            debut = time.time()
            minutes_ajoutees = 0
            if id_session is not None:
                db.enregistrer_pause(id_session)
            etat["blocage"] = None
        if commandes["ajouter_minutes"]:
            commandes["ajouter_minutes"] = False
            minutes_ajoutees = minutes_ajoutees + 10
        if commandes["cloturer"]:
            commandes["cloturer"] = False
            if id_session is not None:
                statut, message = db.cloturer_session(id_session)
                if statut == db.OK:
                    etat["info"] = (
                        "Session clôturée : le rapport "
                        "hebdomadaire a été généré."
                    )
                else:
                    etat["info"] = "Clôture impossible : " + str(message)
            info_jusqua = time.time() + 8
            id_session = None
            etat["blocage"] = None
            debut = time.time()
            minutes_ajoutees = 0

        if etat["info"] is not None and time.time() > info_jusqua:
            etat["info"] = None

        minutes = (time.time() - debut) / 60 + minutes_ajoutees
        score = None
        alerte = None

        if points is None:
            etat["personne"] = False
        else:
            etat["personne"] = True
            dessiner_points(image, points)
            mesures = mesurer(points)
            if etat["en_calibration"]:
                echantillons.append(mesures)
                if len(echantillons) == NB_IMAGES_CALIBRATION:
                    reference = moyenner(echantillons)
                    etat["en_calibration"] = False
                    etat["calibre"] = True
                    debut = time.time()
                    minutes_ajoutees = 0
            elif reference is not None:
                ecarts = comparer(mesures, reference)
                alerte = choisir_alerte(
                    minutes, ecarts["distance"], ecarts["cou"]
                )
                score = calculer_score(ecarts)

                maintenant = time.time()
                ecoule = maintenant - dernier_enregistrement
                if ecoule >= INTERVALLE_ENREGISTREMENT:
                    dernier_enregistrement = maintenant
                    if id_session is None:
                        id_session = db.ouvrir_session(ID_USER)
                    if id_session is None:
                        etat["base_ok"] = False
                    else:
                        statut, message = db.enregistrer_mesure(
                            id_session,
                            mesures["nuque"],
                            mesures["epaules"],
                            ecarts["distance"],
                            score,
                        )
                        etat["base_ok"] = statut != db.ERREUR
                        etat["blocage"] = (
                            message if statut == db.BLOQUE else None
                        )

                if (
                    alerte is not None
                    and alerte != derniere_alerte
                    and id_session is not None
                ):
                    statut, message = db.enregistrer_alerte(
                        id_session, alerte, ZONES[alerte], GRAVITES[alerte]
                    )
                    etat["base_ok"] = statut != db.ERREUR

        derniere_alerte = alerte
        etat["score"] = score
        etat["alerte"] = alerte
        etat["conseil"] = CONSEILS.get(alerte)
        etat["minutes"] = round(minutes, 1)
        etat["zones"] = {
            "nuque": alerte != "TETE_TROP_PROCHE",
            "epaules": alerte != "EPAULES_VOUTEES",
        }
        etat["jpg"] = cv2.imencode(".jpg", image)[1].tobytes()

    fermer_camera(cap)


def flux_video():
    while True:
        if etat["jpg"] is not None:
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + etat["jpg"]
                + b"\r\n"
            )
        time.sleep(0.04)


@app.route("/")
def accueil():
    return render_template("index.html")


@app.route("/video")
def video():
    return Response(
        flux_video(), mimetype="multipart/x-mixed-replace; boundary=frame"
    )


@app.route("/api/etat")
def api_etat():
    donnees = dict(etat)
    del donnees["jpg"]
    return jsonify(donnees)


@app.route("/api/calibrer", methods=["POST"])
def api_calibrer():
    commandes["calibrer"] = True
    return jsonify(ok=True)


@app.route("/api/pause", methods=["POST"])
def api_pause():
    commandes["pause"] = True
    return jsonify(ok=True)


@app.route("/api/ajouter_minutes", methods=["POST"])
def api_ajouter_minutes():
    commandes["ajouter_minutes"] = True
    return jsonify(ok=True)


@app.route("/api/cloturer", methods=["POST"])
def api_cloturer():
    commandes["cloturer"] = True
    return jsonify(ok=True)


@app.route("/api/historique")
def api_historique():
    donnees = db.lire_historique(ID_USER)
    if donnees is None:
        return jsonify(erreur="Base de données indisponible"), 503
    return jsonify(donnees)


if __name__ == "__main__":
    threading.Thread(target=boucle_capture, daemon=True).start()
    app.run(debug=False, threaded=True)


