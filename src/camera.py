
import cv2


def ouvrir_camera(numero=0):
    cap = cv2.VideoCapture(numero)
    if not cap.isOpened():
        return None
    return cap


def lire_image(cap):
    ok, image = cap.read()
    return ok, image


def fermer_camera(cap):
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    cap = ouvrir_camera()
    if cap is None:
        print("Impossible d'ouvrir la webcam")
    else:
        while (resultat := lire_image(cap))[0]:
            cv2.imshow("ErgonoVision - camera", resultat[1])
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        fermer_camera(cap)
