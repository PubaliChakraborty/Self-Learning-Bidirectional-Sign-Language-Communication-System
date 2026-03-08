import cv2
import mediapipe as mp
import numpy as np
from io import BytesIO
from PIL import Image

_hands_instance = None

def get_hands():
    global _hands_instance
    if _hands_instance is None:
        mp_hands = mp.solutions.hands
        _hands_instance = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.4,
            min_tracking_confidence=0.4
        )
    return _hands_instance

def extract_landmarks(image_bytes: bytes):
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if frame is None:
            img = Image.open(BytesIO(image_bytes)).convert("RGB")
            frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        frame = cv2.resize(frame, (640, 480))
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        hands = get_hands()
        results = hands.process(rgb)
        if not results.multi_hand_landmarks:
            return None
        lms = results.multi_hand_landmarks[0].landmark
        wrist = lms[0]
        features = []
        for lm in lms:
            features.extend([
                lm.x - wrist.x,
                lm.y - wrist.y,
                lm.z - wrist.z
            ])
        return np.array(features, dtype=np.float32)
    except Exception as e:
        print(f"MediaPipe extract_landmarks error: {e}")
        return None

def draw_landmarks(image_bytes: bytes):
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if frame is None:
            img = Image.open(BytesIO(image_bytes)).convert("RGB")
            frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        frame = cv2.resize(frame, (640, 480))
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        hands = get_hands()
        results = hands.process(rgb)
        if not results.multi_hand_landmarks:
            return None
        landmarks = []
        for lm in results.multi_hand_landmarks[0].landmark:
            landmarks.append({"x": lm.x, "y": lm.y})
        return landmarks
    except Exception as e:
        print(f"MediaPipe draw_landmarks error: {e}")
        return None
