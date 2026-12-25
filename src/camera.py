
import cv2


def ouvrir_camera(numero=0):
    cap = cv2.VideoCapture(numero)
    if not cap.isOpened():
        return None
    return cap


def lire_image(cap):
    ok, image = cap.read()
    if ok:
        image = cv2.flip(image, 1)
    return ok, image


def fermer_camera(cap):
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    cap = ouvrir_camera()
    if cap is None:
        print("Impossible d'ouvrir la webcam")
    else:
        premiere_image = True
        while (resultat := lire_image(cap))[0]:
            image = resultat[1]
            if premiere_image:
                hauteur, largeur = image.shape[:2]
                print(f"Taille de l'image : {largeur} x {hauteur}")
                premiere_image = False
            cv2.putText(image, "q : quitter", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            cv2.imshow("ErgonoVision - camera", image)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        fermer_camera(cap)
