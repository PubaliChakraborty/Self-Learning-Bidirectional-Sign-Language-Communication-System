import cv2
import sys
import os
import base64
import numpy as np

sys.path.insert(0, 'backend')
from models.cnn_classifier import predict_cnn
from models.mediapipe_extractor import extract_landmarks

cap = cv2.VideoCapture(0)
print("Press Q to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Convert frame to bytes
    _, buffer = cv2.imencode('.jpg', frame)
    image_bytes = buffer.tobytes()

    # Get landmarks
    landmarks = extract_landmarks(image_bytes)
    hand_detected = landmarks is not None

    # Get CNN prediction
    result = predict_cnn(image_bytes)
    top3 = result.get('top3', [])

    # Display
    color = (0, 255, 0) if hand_detected else (0, 0, 255)
    cv2.putText(frame, f"Hand: {'YES' if hand_detected else 'NO'}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    y = 70
    for i, pred in enumerate(top3):
        text = f"{i+1}. {pred['label'].upper()}: {pred['confidence']*100:.1f}%"
        cv2.putText(frame, text, (10, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
        y += 35

    cv2.imshow("Prediction Test", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()