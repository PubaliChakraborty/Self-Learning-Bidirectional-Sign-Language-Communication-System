import json
import os
from io import BytesIO
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image
from tensorflow.keras.models import load_model

from backend.config import CNN_MODEL_PATH, CNN_CLASSES_PATH


_cnn_model = None
_cnn_classes: Dict[str, int] = {}


def load_cnn_model():
  global _cnn_model, _cnn_classes
  if _cnn_model is not None and _cnn_classes:
    return _cnn_model, _cnn_classes

  if not os.path.isfile(CNN_MODEL_PATH):
    raise FileNotFoundError("CNN model not found. Run scripts/train_cnn.py first")
  if not os.path.isfile(CNN_CLASSES_PATH):
    raise FileNotFoundError("CNN classes mapping not found. Run scripts/train_cnn.py first")

  _cnn_model = load_model(CNN_MODEL_PATH)
  with open(CNN_CLASSES_PATH, "r", encoding="utf-8") as f:
    _cnn_classes = json.load(f)

  return _cnn_model, _cnn_classes


def _prepare_image(image_bytes: bytes) -> np.ndarray:
  image = Image.open(BytesIO(image_bytes)).convert("RGB")
  image = image.resize((64, 64))
  arr = np.array(image, dtype=np.float32) / 255.0
  arr = np.expand_dims(arr, axis=0)
  return arr


def _index_to_label_mapping(classes: Dict[str, int]) -> List[str]:
  index_to_label: List[str] = [""] * len(classes)
  for label, idx in classes.items():
    if 0 <= idx < len(index_to_label):
      index_to_label[idx] = label
  return index_to_label


def predict_cnn(image_bytes: bytes) -> Dict:
  model, classes = load_cnn_model()
  img_array = _prepare_image(image_bytes)

  preds = model.predict(img_array, verbose=0)[0]
  index_to_label = _index_to_label_mapping(classes)

  top_indices = preds.argsort()[-3:][::-1]
  top3: List[Dict[str, float]] = []
  for idx in top_indices:
    label = index_to_label[idx] if idx < len(index_to_label) else str(idx)
    confidence = float(preds[idx])
    top3.append({"label": label, "confidence": confidence})

  top_idx = int(top_indices[0])
  top_label = index_to_label[top_idx] if top_idx < len(index_to_label) else str(top_idx)
  top_confidence = float(preds[top_idx])

  return {
    "label": top_label,
    "confidence": top_confidence,
    "top3": top3,
  }




