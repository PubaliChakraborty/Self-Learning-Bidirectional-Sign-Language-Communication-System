import cv2
import os
import time

SAVE_DIR = r"Data\my_dataset"
CLASSES = [
    '0','1','2','3','4','5','6','7','8','9',
    'a','b','c','d','e','f','g','h','i','j',
    'k','l','m','n','o','p','q','r','s','t',
    'u','v','w','x','y','z'
]
IMAGES_PER_CLASS = 100
IMAGE_SIZE = (64, 64)

def record():
    cap = cv2.VideoCapture(0)
    os.makedirs(SAVE_DIR, exist_ok=True)

    for cls in CLASSES:
        cls_dir = os.path.join(SAVE_DIR, cls)
        os.makedirs(cls_dir, exist_ok=True)

        # Check if already recorded
        existing = len(os.listdir(cls_dir))
        if existing >= IMAGES_PER_CLASS:
            print(f"✅ {cls} already done ({existing} images) - skipping")
            continue

        print(f"\n{'='*40}")
        print(f"GET READY FOR: {cls.upper()}")
        print(f"Show sign '{cls}' to camera")
        print(f"Press SPACE to start recording")
        print(f"{'='*40}")

        # Wait for spacebar
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            cv2.putText(frame, f"NEXT: {cls.upper()}", (10, 50),
                       cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
            cv2.putText(frame, "Press SPACE to start", (10, 100),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.imshow("Recording", frame)
            key = cv2.waitKey(1)
            if key == 32:  # spacebar
                break
            if key == ord('q'):
                cap.release()
                cv2.destroyAllWindows()
                return

        # Countdown
        for i in range(3, 0, -1):
            ret, frame = cap.read()
            cv2.putText(frame, str(i), (300, 300),
                       cv2.FONT_HERSHEY_SIMPLEX, 5, (0, 0, 255), 5)
            cv2.imshow("Recording", frame)
            cv2.waitKey(1000)

        # Record images
        count = existing
        print(f"Recording {cls}...")
        while count < IMAGES_PER_CLASS:
            ret, frame = cap.read()
            if not ret:
                break

            # Save image
            img_resized = cv2.resize(frame, IMAGE_SIZE)
            filename = os.path.join(cls_dir, f"{cls}_{count:04d}.jpg")
            cv2.imwrite(filename, img_resized)
            count += 1

            # Show progress
            progress = int((count / IMAGES_PER_CLASS) * 640)
            cv2.rectangle(frame, (0, 0), (progress, 20), (0, 255, 0), -1)
            cv2.putText(frame, f"{cls.upper()}: {count}/{IMAGES_PER_CLASS}", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
            cv2.imshow("Recording", frame)
            cv2.waitKey(50)  # 20fps

        print(f"✅ {cls} done! ({count} images)")

    cap.release()
    cv2.destroyAllWindows()
    print("\n🎉 ALL DONE! Dataset recorded successfully!")
    print(f"Saved to: {SAVE_DIR}")

if __name__ == "__main__":
    record()