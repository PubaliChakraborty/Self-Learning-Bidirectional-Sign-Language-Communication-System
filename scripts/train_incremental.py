import json
import os
from typing import Tuple

import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib


def get_workspace_root() -> str:
  current_file = os.path.abspath(__file__)
  project_root = os.path.dirname(os.path.dirname(current_file))
  workspace_root = os.path.dirname(project_root)
  return workspace_root


def load_landmarks_csv() -> Tuple[np.ndarray, np.ndarray]:
  workspace_root = get_workspace_root()
  csv_path = os.path.join(
    workspace_root,
    "sign-language-system",
    "saved_models",
    "landmarks_dataset.csv",
  )
  if not os.path.isfile(csv_path):
    raise FileNotFoundError(
      f"Landmarks CSV not found at {csv_path}. Run extract_landmarks_csv.py first."
    )

  df = pd.read_csv(csv_path)
  feature_cols = [col for col in df.columns if col.startswith("feat_")]
  X = df[feature_cols].values.astype(np.float32)
  y = df["label"].values
  return X, y


def main() -> None:
  X, y = load_landmarks_csv()

  X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
  )

  scaler = StandardScaler()
  X_train_scaled = scaler.fit_transform(X_train)
  X_test_scaled = scaler.transform(X_test)

  model = SGDClassifier(
    loss="modified_huber",
    max_iter=1000,
    random_state=42,
    n_jobs=-1,
  )

  classes = np.unique(y_train)
  model.partial_fit(X_train_scaled, y_train, classes=classes)

  y_pred = model.predict(X_test_scaled)
  acc = accuracy_score(y_test, y_pred)

  workspace_root = get_workspace_root()
  saved_models_dir = os.path.join(workspace_root, "sign-language-system", "saved_models")
  os.makedirs(saved_models_dir, exist_ok=True)

  model_path = os.path.join(saved_models_dir, "sgd_landmark_model.pkl")
  scaler_path = os.path.join(saved_models_dir, "scaler.pkl")
  classes_path = os.path.join(saved_models_dir, "sgd_classes.json")

  joblib.dump(model, model_path)
  joblib.dump(scaler, scaler_path)

  with open(classes_path, "w", encoding="utf-8") as f:
    json.dump(model.classes_.tolist(), f, ensure_ascii=False, indent=2)

  print(f"SGDClassifier test accuracy: {acc:.4f}")
  print(f"Total classes trained: {len(model.classes_)}")
  print(f"Model saved to: {model_path}")
  print(f"Scaler saved to: {scaler_path}")
  print(f"Classes saved to: {classes_path}")


if __name__ == "__main__":
  main()




