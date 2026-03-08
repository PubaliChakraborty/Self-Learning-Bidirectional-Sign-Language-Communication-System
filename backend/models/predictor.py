from typing import Dict
from backend.config import CONFIDENCE_THRESHOLD
from backend.models.cnn_classifier import predict_cnn, load_cnn_model
from backend.models.mediapipe_extractor import extract_landmarks, draw_landmarks
from backend.models.incremental_learner import predict_sgd


def predict(image_bytes: bytes) -> Dict:
    try:
        load_cnn_model()
    except FileNotFoundError:
        pass

    landmarks = extract_landmarks(image_bytes)
    landmarks_detected = landmarks is not None

    print(f"DEBUG: landmarks_detected={landmarks_detected}")

    if not landmarks_detected:
        return {
            "label": "",
            "confidence": 0.0,
            "needs_feedback": False,
            "method": "none",
            "top3": [],
            "landmarks_detected": False,
            "landmarks": None,
        }

    sgd_result = None
    confidence_sgd = 0.0
    try:
        sgd_result = predict_sgd(landmarks)
        confidence_sgd = sgd_result["confidence"]
        print(f"DEBUG: SGD={sgd_result['label']} ({confidence_sgd:.2f})")
    except Exception as e:
        print(f"DEBUG: SGD failed: {e}")
        confidence_sgd = 0.0

    cnn_result = predict_cnn(image_bytes)
    confidence_cnn = cnn_result["confidence"]
    print(f"DEBUG: CNN={cnn_result['label']} ({confidence_cnn:.2f})")

    if sgd_result is not None and confidence_sgd >= confidence_cnn:
        winner = sgd_result
        method = "sgd_landmarks"
    else:
        winner = cnn_result
        method = "cnn"

    confidence = float(winner["confidence"])
    needs_feedback = confidence < float(CONFIDENCE_THRESHOLD)
    landmark_points = draw_landmarks(image_bytes)

    print(f"DEBUG: Winner={winner['label']} method={method}")

    return {
        "label": winner["label"],
        "confidence": confidence,
        "needs_feedback": needs_feedback,
        "method": method,
        "top3": winner.get("top3", []),
        "landmarks_detected": True,
        "landmarks": landmark_points,
    }
