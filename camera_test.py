import cv2

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("can not open camera")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        print("can not catch movie")
        break

    frame = cv2.flip(frame, 1)
    cv2.imshow("Posture Coach", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destrouAllWindows()