import json
import os
from typing import List, Tuple

import cv2
import numpy as np
from sklearn.model_selection import train_test_split
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import (
  Conv2D,
  MaxPooling2D,
  Dropout,
  Flatten,
  Dense,
  BatchNormalization,
)
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau


def get_workspace_root() -> str:
  current_file = os.path.abspath(__file__)
  project_root = os.path.dirname(os.path.dirname(current_file))
  workspace_root = os.path.dirname(project_root)
  return workspace_root


def list_class_folders(base_path: str) -> List[str]:
  if not os.path.isdir(base_path):
    return []
  folders: List[str] = []
  for entry in os.listdir(base_path):
    full_path = os.path.join(base_path, entry)
    if os.path.isdir(full_path):
      folders.append(entry)
  folders.sort()
  return folders


def iter_images_with_label(base_dir: str, class_name: str) -> List[Tuple[str, str]]:
  class_dir = os.path.join(base_dir, class_name)
  if not os.path.isdir(class_dir):
    return []
  images: List[Tuple[str, str]] = []
  valid_exts = (".jpg", ".jpeg", ".png", ".webp", ".JPG", ".JPEG", ".PNG", ".WEBP")
  for fname in os.listdir(class_dir):
    if fname.lower().endswith(valid_exts):
      images.append((os.path.join(class_dir, fname), class_name))
  return images


def load_images_and_labels() -> Tuple[np.ndarray, np.ndarray, List[str]]:
  workspace_root = get_workspace_root()
  asl_base = os.path.join(workspace_root, "Data", "asl_dataset")
  gesture_base = os.path.join(workspace_root, "Data", "HandGesture", "images")
  custom_base = os.path.join(workspace_root, "Data", "custom_gestures")

  image_paths: List[Tuple[str, str]] = []
  class_names: List[str] = []

  # ASL dataset
  asl_classes = list_class_folders(asl_base)
  for cls in asl_classes:
    class_names.append(cls)
    image_paths.extend(iter_images_with_label(asl_base, cls))

  # HandGesture dataset
  gesture_classes = list_class_folders(gesture_base)
  for cls in gesture_classes:
    if cls not in class_names:
      class_names.append(cls)
    image_paths.extend(iter_images_with_label(gesture_base, cls))

  # Optional custom_gestures
  if os.path.isdir(custom_base):
    custom_classes = list_class_folders(custom_base)
    for cls in custom_classes:
      if cls not in class_names:
        class_names.append(cls)
      image_paths.extend(iter_images_with_label(custom_base, cls))

  class_names.sort()
  class_to_index = {name: idx for idx, name in enumerate(class_names)}

  images: List[np.ndarray] = []
  labels: List[int] = []

  print(f"Total classes detected: {len(class_names)}")
  print(f"Loading images from datasets...")

  for img_path, label_name in image_paths:
    img = cv2.imread(img_path)
    if img is None:
      continue
    img_resized = cv2.resize(img, (64, 64))
    img_rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
    images.append(img_rgb)
    labels.append(class_to_index[label_name])

  X = np.array(images, dtype=np.float32)
  y = np.array(labels, dtype=np.int32)

  return X, y, class_names


def build_cnn_model(num_classes: int) -> Sequential:
  model = Sequential(
    [
      Conv2D(
        32,
        (3, 3),
        activation="relu",
        padding="same",
        input_shape=(64, 64, 3),
      ),
      BatchNormalization(),
      MaxPooling2D(2, 2),
      Dropout(0.25),
      Conv2D(64, (3, 3), activation="relu", padding="same"),
      BatchNormalization(),
      MaxPooling2D(2, 2),
      Dropout(0.25),
      Conv2D(128, (3, 3), activation="relu", padding="same"),
      BatchNormalization(),
      MaxPooling2D(2, 2),
      Dropout(0.4),
      Flatten(),
      Dense(512, activation="relu"),
      Dropout(0.3),
      Dense(256, activation="relu"),
      Dropout(0.3),
      Dense(num_classes, activation="softmax"),
    ]
  )
  optimizer = Adam(learning_rate=0.001)
  model.compile(optimizer=optimizer, loss="categorical_crossentropy", metrics=["accuracy"])
  return model


def main() -> None:
  X, y, class_names = load_images_and_labels()

  if X.size == 0:
    print("No images found in datasets. Ensure Data folders are correctly populated.")
    return

  num_classes = len(class_names)

  X = X / 255.0
  y_categorical = tf.keras.utils.to_categorical(y, num_classes=num_classes)

  X_train, X_temp, y_train, y_temp = train_test_split(
    X, y_categorical, test_size=0.2, random_state=42, stratify=y
  )
  X_val, X_test, y_val, y_test = train_test_split(
    X_temp,
    y_temp,
    test_size=0.5,
    random_state=42,
  )

  train_datagen = ImageDataGenerator(
    rescale=1.0,
    horizontal_flip=True,
    rotation_range=20,
    zoom_range=0.2,
    width_shift_range=0.2,
    height_shift_range=0.2,
    fill_mode="nearest",
  )

  val_datagen = ImageDataGenerator(rescale=1.0)
  test_datagen = ImageDataGenerator(rescale=1.0)

  batch_size = 32

  train_generator = train_datagen.flow(X_train, y_train, batch_size=batch_size, shuffle=True)
  val_generator = val_datagen.flow(X_val, y_val, batch_size=batch_size, shuffle=False)
  test_generator = test_datagen.flow(X_test, y_test, batch_size=batch_size, shuffle=False)

  model = build_cnn_model(num_classes)

  callbacks = [
    EarlyStopping(
      monitor="val_loss",
      patience=5,
      restore_best_weights=True,
    ),
    ReduceLROnPlateau(
      monitor="val_accuracy",
      patience=2,
      factor=0.5,
      verbose=1,
    ),
  ]

  history = model.fit(
    train_generator,
    validation_data=val_generator,
    epochs=30,
    verbose=1,
    callbacks=callbacks,
  )

  test_loss, test_accuracy = model.evaluate(test_generator, verbose=0)

  workspace_root = get_workspace_root()
  saved_models_dir = os.path.join(workspace_root, "sign-language-system", "saved_models")
  os.makedirs(saved_models_dir, exist_ok=True)

  model_path = os.path.join(saved_models_dir, "cnn_model.h5")
  classes_path = os.path.join(saved_models_dir, "cnn_classes.json")

  model.save(model_path)

  class_to_index = {name: idx for idx, name in enumerate(class_names)}
  with open(classes_path, "w", encoding="utf-8") as f:
    json.dump(class_to_index, f, ensure_ascii=False, indent=2)

  print(f"Final test accuracy: {test_accuracy:.4f}")
  print(f"Total classes trained: {num_classes}")
  print(f"Model saved to: {model_path}")
  print(f"Class mapping saved to: {classes_path}")


if __name__ == "__main__":
  main()




