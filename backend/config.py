import os
from typing import Dict

from dotenv import load_dotenv


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)
WORKSPACE_ROOT = os.path.dirname(PROJECT_ROOT)

env_path = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(env_path):
  load_dotenv(env_path)
else:
  load_dotenv()


def _join_workspace(*parts: str) -> str:
  return os.path.join(WORKSPACE_ROOT, *parts)


def _join_project(*parts: str) -> str:
  return os.path.join(PROJECT_ROOT, *parts)


ASL_DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Data", "asl_dataset")
GESTURE_DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Data", "HandGesture", "images")
CUSTOM_DATA_PATH = os.path.normpath(
  os.getenv("CUSTOM_DATA_PATH", _join_workspace("Data", "custom_gestures"))
)

CNN_MODEL_PATH = os.path.normpath(
  os.getenv("CNN_MODEL_PATH", _join_project("saved_models", "cnn_model.h5"))
)
CNN_CLASSES_PATH = os.path.normpath(
  os.getenv("CNN_CLASSES_PATH", _join_project("saved_models", "cnn_classes.json"))
)
SGD_MODEL_PATH = os.path.normpath(
  os.getenv("SGD_MODEL_PATH", _join_project("saved_models", "sgd_landmark_model.pkl"))
)
SCALER_PATH = os.path.normpath(
  os.getenv("SCALER_PATH", _join_project("saved_models", "scaler.pkl"))
)
SGD_CLASSES_PATH = os.path.normpath(
  os.getenv("SGD_CLASSES_PATH", _join_project("saved_models", "sgd_classes.json"))
)
LANDMARKS_CSV_PATH = os.path.normpath(
  os.getenv("LANDMARKS_CSV_PATH", _join_project("saved_models", "landmarks_dataset.csv"))
)
SIGN_VIDEOS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sign_videos")

CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.65"))

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "sign_language_db")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173")


def _scan_gesture_label_map() -> Dict[str, str]:
  label_map: Dict[str, str] = {}
  if not os.path.isdir(GESTURE_DATA_PATH):
    return label_map
  for entry in os.listdir(GESTURE_DATA_PATH):
    full_path = os.path.join(GESTURE_DATA_PATH, entry)
    if not os.path.isdir(full_path):
      continue
    folder_name = entry.strip()
    if not folder_name:
      continue
    readable = folder_name.replace("_", " ").replace("-", " ").upper()
    label_map[folder_name] = readable
  return label_map


GESTURE_LABEL_MAP: Dict[str, str] = _scan_gesture_label_map()




