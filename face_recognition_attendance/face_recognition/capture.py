from tkinter import messagebox
import cv2
import numpy as np
from config.db import get_connection


def capture_image(name, reg_no, reg_window):

    cam = cv2.VideoCapture(0)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    messagebox.showinfo(
        "Camera Started",
        "Camera opened.\nPress SPACE to capture, ESC to exit."
    )

    print("📷 Press SPACE to capture, ESC to exit")

    while True:
        ret, frame = cam.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

        cv2.imshow("Register Face", frame)

        key = cv2.waitKey(1)

        # ================= SPACE TO CAPTURE =================
        if key == 32:

            if len(faces) == 0:
                messagebox.showwarning(
                    "No Face Detected",
                    "Please ensure your face is clearly visible and try again."
                )
                continue

            (x, y, w, h) = faces[0]
            face = frame[y:y+h, x:x+w]

            _, img_encoded = cv2.imencode('.jpg', face)
            image_bytes = img_encoded.tobytes()

            conn = get_connection()
            cursor = conn.cursor()

            try:
                # 🔍 CHECK IF EXISTS FIRST
                cursor.execute(
                    "SELECT id FROM students WHERE reg_no = %s",
                    (reg_no,)
                )
                existing = cursor.fetchone()

                if existing:
                    # ================= UPDATE =================
                    cursor.execute("""
                        UPDATE students
                        SET name = %s, image = %s
                        WHERE reg_no = %s
                    """, (name, image_bytes, reg_no))

                    conn.commit()

                    messagebox.showinfo(
                        "Updated",
                        "Existing student updated successfully"
                    )

                    print("🟡 UPDATE operation done")

                else:
                    # ================= INSERT =================
                    cursor.execute("""
                        INSERT INTO students (name, reg_no, image)
                        VALUES (%s, %s, %s)
                    """, (name, reg_no, image_bytes))

                    conn.commit()

                    messagebox.showinfo(
                        "Inserted",
                        "New student registered successfully"
                    )

                    print("🟢 INSERT operation done")

                reg_window.destroy()

            except Exception as e:
                messagebox.showerror("Database Error", str(e))

            finally:
                conn.close()

            break

        # ================= ESC TO EXIT =================
        elif key == 27:
            break

    cam.release()
    cv2.destroyAllWindows()