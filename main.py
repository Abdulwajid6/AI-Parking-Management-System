"""
AI-Based Parking & Traffic Management System
Main Execution File

Technologies:
- OpenCV
- YOLOv3
- Python
- Firebase (via database.py)
"""

from parking_slots import draw_slots
from predictor import ParkingPredictor
from database import insert_data   # This will later push to Firebase

import cv2
import numpy as np
import datetime

# ---------------- INITIALIZATION ---------------- #

# Prediction model
predictor = ParkingPredictor()

# Load YOLO model
net = cv2.dnn.readNet("yolov3.weights", "yolov3.cfg")

# Load class names
with open("coco.names", "r") as f:
    classes = f.read().splitlines()

# Start camera
cap = cv2.VideoCapture(0)

print("[INFO] AI Parking System Started...")

# ---------------- MAIN LOOP ---------------- #
while True:
    ret, frame = cap.read()
    if not ret:
        print("[ERROR] Camera not detected")
        break

    height, width, _ = frame.shape

    # Convert frame to blob for YOLO
    blob = cv2.dnn.blobFromImage(
        frame, 1 / 255, (416, 416), swapRB=True, crop=False
    )
    net.setInput(blob)

    # Forward pass
    layer_names = net.getUnconnectedOutLayersNames()
    outputs = net.forward(layer_names)

    vehicle_count = 0
    detections_list = []

    # ---------------- VEHICLE DETECTION ---------------- #
    for output in outputs:
        for detection in output:
            scores = detection[5:]
            class_id = np.argmax(scores)
            confidence = scores[class_id]

            if (
                confidence > 0.5
                and classes[class_id] in ["car", "bus", "truck", "motorbike"]
            ):
                vehicle_count += 1

                center_x = int(detection[0] * width)
                center_y = int(detection[1] * height)
                w = int(detection[2] * width)
                h = int(detection[3] * height)

                x = int(center_x - w / 2)
                y = int(center_y - h / 2)

                detections_list.append((x, y, w, h))

                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    # ---------------- PARKING SLOT CHECK ---------------- #
    free_slots = draw_slots(frame, detections_list)

    # ---------------- PREDICTION ---------------- #
    predictor.add_data(vehicle_count)
    future = predictor.predict()

    # ---------------- DATABASE (Firebase) ---------------- #
    insert_data(vehicle_count, free_slots)

    # ---------------- DISPLAY ---------------- #
    cv2.putText(
        frame,
        f"Vehicles: {vehicle_count}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 0, 255),
        2,
    )

    cv2.putText(
        frame,
        f"Free Slots: {free_slots}",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 255),
        2,
    )

    if future:
        cv2.putText(
            frame,
            f"Prediction: {future}",
            (20, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 0, 0),
            2,
        )

    time_now = datetime.datetime.now().strftime("%H:%M:%S")
    cv2.putText(
        frame,
        f"Time: {time_now}",
        (20, 160),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255, 255, 255),
        2,
    )

    cv2.imshow("AI Parking System", frame)

    # Press ESC to exit
    if cv2.waitKey(1) == 27:
        print("[INFO] Exiting system...")
        break

# ---------------- CLEANUP ---------------- #
cap.release()
cv2.destroyAllWindows()
