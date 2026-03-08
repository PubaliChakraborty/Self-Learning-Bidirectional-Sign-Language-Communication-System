import sys
import os
import cv2

sys.path.insert(0, 'backend')

from models.mediapipe_extractor import extract_landmarks
from models.cnn_classifier import predict_cnn

# Test with a rock image
test_img_path = r"Data\HandGesture\images\rock"
images = os.listdir(test_img_path)

img = cv2.imread(os.path.join(test_img_path, images[0]))
_, buffer = cv2.imencode('.jpg', img)
image_bytes = buffer.tobytes()

# Check if mediapipe detects hand
landmarks = extract_landmarks(image_bytes)
print(f"Hand detected: {landmarks is not None}")

# Check CNN prediction
result = predict_cnn(image_bytes)
print(f"CNN prediction: {result['label']} ({result['confidence']*100:.1f}%)")
print(f"Top 3: {result['top3']}")