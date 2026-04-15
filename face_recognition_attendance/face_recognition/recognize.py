import cv2
import numpy as np
from config.db import get_connection


def get_db_faces():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, name, reg_no, image FROM students")
    data = cursor.fetchall()

    conn.close()
    return data


def recognize_face():

    data = get_db_faces()

    if len(data) == 0:
        print("No data in DB")
        return False, None, None, None, None

    cam = cv2.VideoCapture(0)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    print("📷 Attendance mode: press SPACE to scan, ESC to exit")

    while True:
        ret, frame = cam.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        cv2.imshow("Attendance", frame)

        key = cv2.waitKey(1)

        # ESC → exit
        if key == 27:
            cam.release()
            cv2.destroyAllWindows()
            return False, None, None, None, None

        # SPACE → scan
        if key == 32:

            if len(faces) == 0:
                continue

            (x, y, w, h) = faces[0]
            live_face = frame[y:y+h, x:x+w]

            for id_, name, reg_no, img_bytes in data:

                try:
                    nparr = np.frombuffer(img_bytes, np.uint8)
                    db_img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

                    if db_img is None:
                        continue

                    # resize safely
                    live_resized = cv2.resize(live_face, (200, 200))
                    db_resized = cv2.resize(db_img, (200, 200))

                    diff = cv2.absdiff(live_resized, db_resized)
                    score = np.mean(diff)

                    if score < 40:
                        cam.release()
                        cv2.destroyAllWindows()

                        # ✅ FIXED RETURN FORMAT (5 VALUES)
                        return True, id_, name, reg_no, None

                except Exception as e:
                    print("Compare error:", e)
                    continue

            cam.release()
            cv2.destroyAllWindows()
            return False, None, None, None, None

    cam.release()
    cv2.destroyAllWindows()
    return False, None, None, None, None