import os
import csv
from typing import List, Tuple

import cv2
import mediapipe as mp
import numpy as np


def get_workspace_root() -> str:
  """Return the absolute path to the workspace root (one level above project)."""
  current_file = os.path.abspath(__file__)
  project_root = os.path.dirname(os.path.dirname(current_file))
  workspace_root = os.path.dirname(project_root)
  return workspace_root


def list_class_folders(base_path: str) -> List[str]:
  """List immediate subdirectories (class folders) inside base_path."""
  if not os.path.isdir(base_path):
    return []
  folders: List[str] = []
  for entry in os.listdir(base_path):
    full_path = os.path.join(base_path, entry)
    if os.path.isdir(full_path):
      folders.append(entry)
  folders.sort()
  return folders


def iter_images_in_folder(base_dir: str, class_name: str) -> List[str]:
  """Return absolute paths for images inside class folder (non-recursive)."""
  image_dir = os.path.join(base_dir, class_name)
  if not os.path.isdir(image_dir):
    return []
  image_paths: List[str] = []
  valid_exts = (".jpg", ".jpeg", ".png", ".webp", ".JPG", ".JPEG", ".PNG", ".WEBP")
  for fname in os.listdir(image_dir):
    if fname.lower().endswith(valid_exts):
      image_paths.append(os.path.join(image_dir, fname))
  return image_paths


def init_mediapipe_hands():
  mp_hands = mp.solutions.hands
  hands = mp_hands.Hands(
    static_image_mode=True,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5,
  )
  return mp_hands, hands


def extract_normalized_landmarks(image_bgr: np.ndarray, hands, mp_hands) -> np.ndarray:
  """Extract 63 normalized landmark features from a BGR image, or None if no hand."""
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


def main() -> None:
  workspace_root = get_workspace_root()

  asl_base = os.path.join(workspace_root, "Data", "asl_dataset")
  gesture_base = os.path.join(workspace_root, "Data", "HandGesture", "images")
  custom_base = os.path.join(workspace_root, "Data", "custom_gestures")

  saved_models_dir = os.path.join(workspace_root, "sign-language-system", "saved_models")
  os.makedirs(saved_models_dir, exist_ok=True)
  csv_path = os.path.join(saved_models_dir, "landmarks_dataset.csv")

  mp_hands, hands = init_mediapipe_hands()

  class_sources: List[Tuple[str, str]] = []

  # ASL dataset (36 folders)
  asl_classes = list_class_folders(asl_base)
  for cls in asl_classes:
    class_sources.append((asl_base, cls))

  # HandGesture images (gesture folders)
  gesture_classes = list_class_folders(gesture_base)
  for cls in gesture_classes:
    class_sources.append((gesture_base, cls))

  # Optional custom_gestures
  custom_classes: List[str] = []
  if os.path.isdir(custom_base):
    custom_classes = list_class_folders(custom_base)
    for cls in custom_classes:
      class_sources.append((custom_base, cls))

  total_images = 0
  extracted = 0
  skipped = 0
  all_classes_found: List[str] = []
  rows: List[List[float]] = []

  print("Scanning datasets for hand landmarks...")

  for base_dir, class_name in class_sources:
    image_paths = iter_images_in_folder(base_dir, class_name)
    if class_name not in all_classes_found:
      all_classes_found.append(class_name)
    for img_path in image_paths:
      total_images += 1
      image = cv2.imread(img_path)
      if image is None:
        skipped += 1
        continue
      image_resized = cv2.resize(image, (300, 300))
      features = extract_normalized_landmarks(image_resized, hands, mp_hands)
      if features is None:
        skipped += 1
        continue
      row = features.tolist()
      row.append(class_name)
      rows.append(row)
      extracted += 1

  header = [f"feat_{i}" for i in range(63)] + ["label"]

  with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)

  all_classes_found.sort()

  print(f"Saved landmarks CSV to: {csv_path}")
  print(f"Total images processed: {total_images}")
  print(f"Landmarks extracted: {extracted}")
  print(f"Images skipped (no hand): {skipped}")
  print(f"Classes found: {all_classes_found}")


if __name__ == "__main__":
  main()




