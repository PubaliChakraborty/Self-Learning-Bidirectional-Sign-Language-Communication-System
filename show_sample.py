import cv2
import os

# Show first 5 images of class "4"
base = r'Data\my_dataset\4'
files = os.listdir(base)[:5]

for i, f in enumerate(files):
    img = cv2.imread(os.path.join(base, f))
    img = cv2.resize(img, (300, 300))
    cv2.imshow(f"4 sample {i+1}", img)

cv2.waitKey(0)
cv2.destroyAllWindows()