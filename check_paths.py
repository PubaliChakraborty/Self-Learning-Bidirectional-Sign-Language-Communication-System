import sys
sys.path.insert(0, 'backend')
from config import ASL_DATA_PATH, GESTURE_DATA_PATH, SIGN_VIDEOS_PATH
import os

print(f"ASL_DATA_PATH: {ASL_DATA_PATH}")
print(f"ASL exists: {os.path.isdir(ASL_DATA_PATH)}")
print(f"GESTURE_DATA_PATH: {GESTURE_DATA_PATH}")
print(f"GESTURE exists: {os.path.isdir(GESTURE_DATA_PATH)}")
print(f"SIGN_VIDEOS_PATH: {SIGN_VIDEOS_PATH}")
print(f"SIGNS exists: {os.path.isdir(SIGN_VIDEOS_PATH)}")

dataset_root = os.path.dirname(ASL_DATA_PATH)
print(f"dataset_root: {dataset_root}")
print(f"dataset_root exists: {os.path.isdir(dataset_root)}")

# Check sample image URL
import os
letter_dir = os.path.join(ASL_DATA_PATH, 'a')
files = os.listdir(letter_dir)
print(f"\nSample 'a' image: {files[0] if files else 'EMPTY'}")