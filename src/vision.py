
import cv2
import mediapipe as mp

from camera import ouvrir_camera, lire_image, fermer_camera

NEZ = 0
OREILLE_G = 7
OREILLE_D = 8
EPAULE_G = 11
EPAULE_D = 12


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
            cv2.imshow("ErgonoVision - vision", image)
            touche = cv2.waitKey(1) & 0xFF
            if touche == ord("p") and points is not None:
                print("nez :", points[NEZ], "| epaule G :", points[EPAULE_G],
                      "| epaule D :", points[EPAULE_D])
            if touche == ord("q"):
                break
        fermer_camera(cap)
