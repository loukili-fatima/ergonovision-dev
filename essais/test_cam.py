import cv2

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
while (lecture := cap.read())[0]:
    cv2.imshow("Test", lecture[1])
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
cap.release()
cv2.destroyAllWindows()
