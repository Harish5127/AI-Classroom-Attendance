import face_recognition
import cv2
import os
from datetime import datetime
import sqlite3

known_encodings = []
known_names = []

dataset_dir = "dataset"

for person in os.listdir(dataset_dir):

    for img in os.listdir(f"{dataset_dir}/{person}"):

        image = face_recognition.load_image_file(f"{dataset_dir}/{person}/{img}")

        encoding = face_recognition.face_encodings(image)[0]

        known_encodings.append(encoding)
        known_names.append(person)


cam = cv2.VideoCapture(0)

marked = []

while True:

    ret, frame = cam.read()

    rgb = frame[:, :, ::-1]

    faces = face_recognition.face_locations(rgb)
    encodings = face_recognition.face_encodings(rgb, faces)

    for encode, face in zip(encodings, faces):

        matches = face_recognition.compare_faces(known_encodings, encode)

        name = "Unknown"

        if True in matches:

            index = matches.index(True)
            name = known_names[index]

            if name not in marked:

                marked.append(name)

                now = datetime.now()

                date = now.strftime("%Y-%m-%d")
                time = now.strftime("%H:%M:%S")

                conn = sqlite3.connect("students.db")
                cursor = conn.cursor()

                cursor.execute("INSERT INTO attendance VALUES (?,?,?)",
                               (name, date, time))

                conn.commit()
                conn.close()

        top, right, bottom, left = face

        cv2.rectangle(frame, (left, top), (right, bottom), (0,255,0), 2)
        cv2.putText(frame, name, (left, top-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255,255,255),2)

    cv2.imshow("Attendance System", frame)

    if cv2.waitKey(1) == 27:
        break

cam.release()
cv2.destroyAllWindows()