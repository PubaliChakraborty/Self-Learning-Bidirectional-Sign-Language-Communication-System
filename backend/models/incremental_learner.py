import json
import os
from datetime import datetime
from typing import Dict, List, Optional

import asyncio
import joblib
import numpy as np

from backend.config import SGD_MODEL_PATH, SCALER_PATH, SGD_CLASSES_PATH
from backend.database.mongodb import get_database


_sgd_model = None
_scaler = None
_sgd_classes: List[str] = []
_last_updated: Optional[str] = None


def load_sgd_model():
  global _sgd_model, _scaler, _sgd_classes, _last_updated

  if _sgd_model is not None and _scaler is not None and _sgd_classes:
    return _sgd_model, _scaler, _sgd_classes

  if not os.path.isfile(SGD_MODEL_PATH) or not os.path.isfile(SCALER_PATH):
    raise FileNotFoundError("SGD model not found. Run scripts/train_incremental.py first")
  if not os.path.isfile(SGD_CLASSES_PATH):
    raise FileNotFoundError("SGD classes mapping not found. Run scripts/train_incremental.py first")

  _sgd_model = joblib.load(SGD_MODEL_PATH)
  _scaler = joblib.load(SCALER_PATH)
  with open(SGD_CLASSES_PATH, "r", encoding="utf-8") as f:
    _sgd_classes = json.load(f)
  _last_updated = datetime.utcnow().isoformat()
  return _sgd_model, _scaler, _sgd_classes


def predict_sgd(landmarks_array: np.ndarray) -> Dict:
  model, scaler, _ = load_sgd_model()
  arr = np.asarray(landmarks_array, dtype=np.float32).reshape(1, -1)
  arr_scaled = scaler.transform(arr)
  proba = model.predict_proba(arr_scaled)[0]

  indices = proba.argsort()[-3:][::-1]
  top3: List[Dict[str, float]] = []
  for idx in indices:
    label = str(model.classes_[idx])
    confidence = float(proba[idx])
    top3.append({"label": label, "confidence": confidence})

  best_idx = int(indices[0])
  best_label = str(model.classes_[best_idx])
  best_conf = float(proba[best_idx])

  return {
    "label": best_label,
    "confidence": best_conf,
    "top3": top3,
  }


async def _save_feedback_to_db(
  landmarks: List[float],
  correct_label: str,
  original_prediction: str,
  original_confidence: float,
) -> None:
  db = await get_database()
  if db is None:
    return
  doc = {
    "image_path": "",
    "landmarks": landmarks,
    "correct_label": correct_label,
    "original_prediction": original_prediction,
    "original_confidence": original_confidence,
    "timestamp": datetime.utcnow(),
    "used_in_training": True,
  }
  await db.feedback_data.insert_one(doc)


def add_new_sample(landmarks_array: np.ndarray, correct_label: str) -> Dict:
  """INSTANT self-learning — NO full retraining"""
  global _last_updated, _sgd_classes

  model, scaler, classes = load_sgd_model()

  arr = np.asarray(landmarks_array, dtype=np.float32).reshape(1, -1)
  original_proba = model.predict_proba(scaler.transform(arr))[0]
  orig_idx = int(original_proba.argmax())
  original_prediction = str(model.classes_[orig_idx])
  original_confidence = float(original_proba[orig_idx])

  all_classes = list(classes)
  is_new_class = False
  if correct_label not in all_classes:
    all_classes.append(correct_label)
    is_new_class = True

  arr_scaled = scaler.transform(arr)
  y = np.array([correct_label])
  model.partial_fit(arr_scaled, y, classes=np.array(all_classes, dtype=object))

  joblib.dump(model, SGD_MODEL_PATH)
  with open(SGD_CLASSES_PATH, "w", encoding="utf-8") as f:
    json.dump(all_classes, f, ensure_ascii=False, indent=2)

  _sgd_classes = all_classes
  _last_updated = datetime.utcnow().isoformat()

  try:
    loop = asyncio.get_event_loop()
  except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
  try:
    loop.create_task(
      _save_feedback_to_db(
        landmarks=arr.flatten().tolist(),
        correct_label=correct_label,
        original_prediction=original_prediction,
        original_confidence=original_confidence,
      )
    )
  except RuntimeError:
    pass

  return {
    "updated": True,
    "is_new_class": is_new_class,
    "total_classes": len(all_classes),
  }


def get_stats() -> Dict:
  classes = list(_sgd_classes) if _sgd_classes else []
  return {
    "known_classes": classes,
    "total_classes": len(classes),
    "last_updated": _last_updated,
  }




