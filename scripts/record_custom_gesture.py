import os
import time
from typing import List

import cv2
import joblib
import mediapipe as mp
import numpy as np
import pandas as pd


def get_workspace_root() -> str:
  current_file = os.path.abspath(__file__)
  project_root = os.path.dirname(os.path.dirname(current_file))
  workspace_root = os.path.dirname(project_root)
  return workspace_root


def init_mediapipe_hands():
  mp_hands = mp.solutions.hands
  hands = mp_hands.Hands(
    static_image_mode=True,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5,
  )
  mp_drawing = mp.solutions.drawing_utils
  return mp_hands, hands, mp_drawing


def extract_normalized_landmarks(image_bgr: np.ndarray, hands, mp_hands) -> np.ndarray:
  image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
  results = hands.process(image_rgb)
  if not results.multi_hand_landmarks:
    return None
  hand_landmarks = results.multi_hand_landmarks[0]
  landmarks = hand_landmarks.landmark
  if len(landmarks) != 21:
    return None
  wrist = landmarks[0]
  features = np.zeros(63, dtype=np.float32)
  for i, lm in enumerate(landmarks):
    base_index = i * 3
    features[base_index] = lm.x - wrist.x
    features[base_index + 1] = lm.y - wrist.y
    features[base_index + 2] = lm.z - wrist.z
  return features


def append_to_landmarks_csv(csv_path: str, features_list: List[np.ndarray], label: str) -> None:
  records: List[List[float]] = []
  for feats in features_list:
    row = feats.tolist()
    row.append(label)
    records.append(row)

  columns = [f"feat_{i}" for i in range(63)] + ["label"]

  if os.path.exists(csv_path):
    df_existing = pd.read_csv(csv_path)
    df_new = pd.DataFrame(records, columns=columns)
    df_all = pd.concat([df_existing, df_new], ignore_index=True)
  else:
    df_all = pd.DataFrame(records, columns=columns)

  df_all.to_csv(csv_path, index=False)


def update_sgd_model(
  model_path: str,
  scaler_path: str,
  classes_path: str,
  features_list: List[np.ndarray],
  label: str,
) -> None:
  if not (os.path.isfile(model_path) and os.path.isfile(scaler_path) and os.path.isfile(classes_path)):
    print("SGD model or scaler not found. Train incremental model first.")
    return

  model = joblib.load(model_path)
  scaler = joblib.load(scaler_path)

  with open(classes_path, "r", encoding="utf-8") as f:
    classes = json.load(f)

  all_classes = list(classes)
  is_new_class = False
  if label not in all_classes:
    all_classes.append(label)
    is_new_class = True

  X_new = np.stack(features_list, axis=0)
  X_new_scaled = scaler.transform(X_new)
  y_new = np.array([label] * X_new_scaled.shape[0])

  model.partial_fit(X_new_scaled, y_new, classes=np.array(all_classes))

  joblib.dump(model, model_path)
  with open(classes_path, "w", encoding="utf-8") as f:
    json.dump(all_classes, f, ensure_ascii=False, indent=2)

  print(
    f"Model updated instantly. New class added: {is_new_class}. "
    f"Total classes: {len(all_classes)}"
  )


def record_gesture(gesture_name: str) -> None:
  workspace_root = get_workspace_root()
  custom_dir = os.path.join(workspace_root, "Data", "custom_gestures", gesture_name)
  os.makedirs(custom_dir, exist_ok=True)

  mp_hands, hands, mp_drawing = init_mediapipe_hands()

  cap = cv2.VideoCapture(0)
  if not cap.isOpened():
    print("Unable to open webcam.")
    return

  print("Press SPACE when ready to start capture.")

  while True:
    ret, frame = cap.read()
    if not ret:
      break

    frame_flipped = cv2.flip(frame, 1)
    frame_resized = cv2.resize(frame_flipped, (640, 480))

    image_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
    results = hands.process(image_rgb)
    if results.multi_hand_landmarks:
      for hand_landmarks in results.multi_hand_landmarks:
        mp_drawing.draw_landmarks(
          frame_resized,
          hand_landmarks,
          mp_hands.HAND_CONNECTIONS,
        )

    cv2.putText(
      frame_resized,
      "Press SPACE when ready",
      (20, 40),
      cv2.FONT_HERSHEY_SIMPLEX,
      1,
      (0, 255, 0),
      2,
      cv2.LINE_AA,
    )
    cv2.imshow("Record Custom Gesture", frame_resized)

    key = cv2.waitKey(1) & 0xFF
    if key == 32:
      break
    if key == 27:
      cap.release()
      cv2.destroyAllWindows()
      return

  for count in range(3, 0, -1):
    ret, frame = cap.read()
    if not ret:
      break
    frame_flipped = cv2.flip(frame, 1)
    frame_resized = cv2.resize(frame_flipped, (640, 480))
    cv2.putText(
      frame_resized,
      f"{count}...",
      (280, 240),
      cv2.FONT_HERSHEY_SIMPLEX,
      3,
      (0, 255, 255),
      4,
      cv2.LINE_AA,
    )
    cv2.imshow("Record Custom Gesture", frame_resized)
    cv2.waitKey(1000)

  captured_features: List[np.ndarray] = []
  total_frames = 50
  for i in range(total_frames):
    ret, frame = cap.read()
    if not ret:
      break
    frame_flipped = cv2.flip(frame, 1)
    frame_resized = cv2.resize(frame_flipped, (640, 480))

    img_path = os.path.join(custom_dir, f"{gesture_name}_{i:03d}.jpg")
    cv2.imwrite(img_path, frame_resized)

    image_resized = cv2.resize(frame_resized, (300, 300))
    feats = extract_normalized_landmarks(image_resized, hands, mp_hands)
    if feats is not None:
      captured_features.append(feats)

    progress = i + 1
    print(f"Captured {progress}/{total_frames} frames...")
    time.sleep(0.1)

  cap.release()
  cv2.destroyAllWindows()

  if not captured_features:
    print("No valid hand landmarks captured. Gesture not added.")
    return

  workspace_root = get_workspace_root()
  csv_path = os.path.join(
    workspace_root,
    "sign-language-system",
    "saved_models",
    "landmarks_dataset.csv",
  )
  append_to_landmarks_csv(csv_path, captured_features, gesture_name)

  saved_models_dir = os.path.join(workspace_root, "sign-language-system", "saved_models")
  model_path = os.path.join(saved_models_dir, "sgd_landmark_model.pkl")
  scaler_path = os.path.join(saved_models_dir, "scaler.pkl")
  classes_path = os.path.join(saved_models_dir, "sgd_classes.json")

  update_sgd_model(model_path, scaler_path, classes_path, captured_features, gesture_name)

  print(f"✅ {gesture_name} added! Model updated instantly.")


def main() -> None:
  print("Welcome to the Custom Gesture Recorder")
  while True:
    gesture_name = input("Enter gesture name (e.g. thank_you, sorry): ").strip()
    if not gesture_name:
      print("Gesture name cannot be empty.")
      continue
    record_gesture(gesture_name)
    again = input("Record another gesture? (y/n): ").strip().lower()
    if again != "y":
      break


if __name__ == "__main__":
  import json

  main()




