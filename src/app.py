
import threading
import time

import cv2
from flask import Flask, Response, jsonify, render_template

from camera import ouvrir_camera, lire_image, fermer_camera
from vision import (CONSEILS, creer_detecteur, detecter_points,
                    dessiner_points, mesurer, moyenner, comparer,
                    choisir_alerte, calculer_score)

NB_IMAGES_CALIBRATION = 30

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
}

commandes = {"calibrer": False, "pause": False, "ajouter_minutes": False}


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
        if commandes["ajouter_minutes"]:
            commandes["ajouter_minutes"] = False
            minutes_ajoutees = minutes_ajoutees + 10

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
                alerte = choisir_alerte(minutes, ecarts["distance"],
                                        ecarts["cou"])
                score = calculer_score(ecarts)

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
            yield (b"--frame\r\n"
                   b"Content-Type: image/jpeg\r\n\r\n"
                   + etat["jpg"] + b"\r\n")
        time.sleep(0.04)


@app.route("/")
def accueil():
    return render_template("index.html")


@app.route("/video")
def video():
    return Response(flux_video(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")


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


if __name__ == "__main__":
    threading.Thread(target=boucle_capture, daemon=True).start()
    app.run(debug=False, threaded=True)


