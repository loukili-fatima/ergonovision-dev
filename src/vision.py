
import math

import cv2
import mediapipe as mp

from camera import ouvrir_camera, lire_image, fermer_camera

NEZ = 0
OREILLE_G = 7
OREILLE_D = 8
EPAULE_G = 11
EPAULE_D = 12

SEUIL_PAUSE = 50
SEUIL_DISTANCE = 1.25
SEUIL_COU = 0.8

ZONES = {
    "TETE_TROP_PROCHE": "nuque",
    "EPAULES_VOUTEES": "epaules",
    "PAUSE_REQUISE": "general",
}


GRAVITES = {
    "TETE_TROP_PROCHE": "LEGERE",
    "EPAULES_VOUTEES": "LEGERE",
    "PAUSE_REQUISE": "CRITIQUE",
}

CONSEILS = {
    "TETE_TROP_PROCHE": "Reculez de 20 cm et rentrez le menton 10 fois.",
    "EPAULES_VOUTEES": "Roulez les épaules en arrière 10 fois.",
    "PAUSE_REQUISE": "Levez-vous 3 minutes : marchez et étirez la nuque.",
}



def creer_detecteur():
    return mp.solutions.pose.Pose()


def detecter_points(detecteur, image):
    hauteur, largeur = image.shape[:2]
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    resultat = detecteur.process(image_rgb)
    if resultat.pose_landmarks is None:
        return None
    points = []
    for repere in resultat.pose_landmarks.landmark:
        x = int(repere.x * largeur)
        y = int(repere.y * hauteur)
        points.append((x, y))
    return points


def dessiner_points(image, points):
    for indice in (NEZ, OREILLE_G, OREILLE_D, EPAULE_G, EPAULE_D):
        cv2.circle(image, points[indice], 6, (0, 255, 0), -1)
    cv2.line(image, points[EPAULE_G], points[EPAULE_D], (0, 255, 0), 2)


def milieu(point_a, point_b):
    x = (point_a[0] + point_b[0]) / 2
    y = (point_a[1] + point_b[1]) / 2
    return (x, y)


def mesurer(points):
    nez = points[NEZ]
    epaule_g = points[EPAULE_G]
    epaule_d = points[EPAULE_D]
    milieu_epaules = milieu(epaule_g, epaule_d)
    milieu_oreilles = milieu(points[OREILLE_G], points[OREILLE_D])

    largeur = math.dist(epaule_g, epaule_d)
    if largeur == 0:
        largeur = 1

    ecart_x = nez[0] - milieu_epaules[0]
    hauteur_tete = milieu_epaules[1] - nez[1]
    nuque = math.degrees(math.atan2(abs(ecart_x), hauteur_tete))

    dx = abs(epaule_g[0] - epaule_d[0])
    dy = abs(epaule_g[1] - epaule_d[1])
    epaules = math.degrees(math.atan2(dy, dx))

    cou = (milieu_epaules[1] - milieu_oreilles[1]) / largeur

    return {"nuque": nuque, "epaules": epaules, "largeur": largeur, "cou": cou}


def moyenner(liste_mesures):
    somme = {"nuque": 0, "epaules": 0, "largeur": 0, "cou": 0}
    for mesures in liste_mesures:
        for nom in somme:
            somme[nom] = somme[nom] + mesures[nom]
    moyenne = {}
    for nom in somme:
        moyenne[nom] = somme[nom] / len(liste_mesures)
    return moyenne


def comparer(mesures, reference):
    return {
        "nuque": mesures["nuque"] - reference["nuque"],
        "epaules": mesures["epaules"] - reference["epaules"],
        "distance": mesures["largeur"] / reference["largeur"],
        "cou": mesures["cou"] / reference["cou"],
    }


def choisir_alerte(minutes, distance, cou):
    match minutes, distance, cou:
        case m, _, _ if m >= SEUIL_PAUSE:
            return "PAUSE_REQUISE"
        case _, d, _ if d > SEUIL_DISTANCE:
            return "TETE_TROP_PROCHE"
        case _, _, c if c < SEUIL_COU:
            return "EPAULES_VOUTEES"
        case _:
            return None


def calculer_score(ecarts):
    penalite_nuque = 2 * abs(ecarts["nuque"])
    penalite_epaules = 2 * abs(ecarts["epaules"])
    penalite_distance = 100 * max(0, ecarts["distance"] - 1)
    penalite_cou = 100 * max(0, 1 - ecarts["cou"])
    total = (penalite_nuque + penalite_epaules
             + penalite_distance + penalite_cou)
    return round(max(0, 100 - total))


def afficher_mesures(image, mesures):
    textes = [
        f"Nuque : {round(mesures['nuque'], 1)} deg",
        f"Epaules : {round(mesures['epaules'], 1)} deg",
        f"Largeur epaules : {round(mesures['largeur'])} px",
        f"Hauteur cou : {round(mesures['cou'], 2)}",
    ]
    y = 60
    for texte in textes:
        cv2.putText(image, texte, (10, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        y = y + 30


if __name__ == "__main__":
    cap = ouvrir_camera()
    if cap is None:
        print("Impossible d'ouvrir la webcam")
    else:
        detecteur = creer_detecteur()
        while (resultat := lire_image(cap))[0]:
            image = resultat[1]
            points = detecter_points(detecteur, image)
            if points is None:
                cv2.putText(image, "Aucune personne detectee", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            else:
                dessiner_points(image, points)
                mesures = mesurer(points)
                afficher_mesures(image, mesures)
            cv2.imshow("ErgonoVision - vision", image)
            touche = cv2.waitKey(1) & 0xFF
            if touche == ord("p") and points is not None:
                print("points :", points[NEZ], points[EPAULE_G],
                      points[EPAULE_D])
                print("mesures :", mesures)
            if touche == ord("q"):
                break
        fermer_camera(cap)
