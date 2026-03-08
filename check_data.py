import os

ASL_BASE = r"C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system\Data\asl_dataset"
GESTURE_BASE = r"C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system\Data\HandGesture\images"

print("=== ASL Dataset ===")
for cls in sorted(os.listdir(ASL_BASE)):
    path = os.path.join(ASL_BASE, cls)
    if os.path.isdir(path):
        count = len(os.listdir(path))
        print(f"  {cls}: {count} images")

print("\n=== HandGesture Dataset ===")
for cls in sorted(os.listdir(GESTURE_BASE)):
    path = os.path.join(GESTURE_BASE, cls)
    if os.path.isdir(path):
        count = len(os.listdir(path))
        print(f"  {cls}: {count} images")