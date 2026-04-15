import cv2
import os
import numpy as np
from PIL import Image

dataset_path = "data/dataset"

recognizer = cv2.face.LBPHFaceRecognizer_create()

faces = []
ids = []

for file in os.listdir(dataset_path):

    if file.endswith(".jpg") or file.endswith(".png"):

        path = os.path.join(dataset_path, file)

        img = Image.open(path).convert("L")
        img_np = np.array(img, "uint8")

        id_ = int(file.split(".")[1])  # example: user.1.jpg

        faces.append(img_np)
        ids.append(id_)

recognizer.train(faces, np.array(ids))

recognizer.save("trainer.yml")

print("✅ Training complete. trainer.yml created")