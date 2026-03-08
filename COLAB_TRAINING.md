# Training on Google Colab (Recommended for Slow Laptops)

This guide shows you how to train the SignBridge models on Google Colab's free GPU, which is much faster than training on a regular laptop CPU.

## Why Use Colab?

- **Free GPU**: T4 GPU speeds up CNN training 5-10x
- **No local resources**: Doesn't slow down your laptop
- **Cloud storage**: Models saved to Google Drive automatically
- **Easy sharing**: Share notebook with team members

## Step-by-Step Guide

### Step 1: Open Google Colab

1. Go to: https://colab.research.google.com
2. Click **File → New Notebook**
3. Name it: `SignBridge Training`

### Step 2: Enable GPU Runtime

1. Click **Runtime → Change Runtime Type**
2. Select **T4 GPU** (or T4 GPU if available)
3. Click **Save**

**Verify GPU is enabled:**
```python
!nvidia-smi
```

**Expected output:**
```
+-----------------------------------------------------------------------------+
| NVIDIA-SMI 525.xx       Driver Version: 525.xx       CUDA Version: 12.0   |
|-------------------------------+----------------------+----------------------+
| GPU  Name        Persistence-M| Bus-Id        Disp.A | Volatile Uncorr. ECC |
| Fan  Temp  Perf  Pwr:Usage/Cap|         Memory-Usage | GPU-Util  Compute M. |
|===============================+======================+======================|
|   0  Tesla T4            Off  | 00000000:00:04.0 Off |                    0 |
| N/A   45C    P0    26W /  70W |      0MiB / 15360MiB |      0%      Default |
+-------------------------------+----------------------+----------------------+
```

### Step 3: Install Dependencies

Run this cell:

```python
!pip install mediapipe tensorflow scikit-learn opencv-python pandas pillow splitfolders
```

**Expected output:**
```
Collecting mediapipe
Collecting tensorflow
...
Successfully installed mediapipe-0.10.8 tensorflow-2.13.0 ...
```

### Step 4: Upload Datasets

**Option A: Upload ZIP files (Recommended)**

1. On your laptop, zip the `Data` folder:
   - Right-click `Data` folder → Send to → Compressed (zipped) folder
   - Name it `Data.zip`

2. In Colab, run this cell:

```python
from google.colab import files
import zipfile
import os

# Upload Data.zip
uploaded = files.upload()

# Extract
for filename in uploaded.keys():
    if filename.endswith('.zip'):
        with zipfile.ZipFile(filename, 'r') as zip_ref:
            zip_ref.extractall('.')
        print(f'✅ Extracted {filename}')
```

3. Click **Choose Files** and select `Data.zip`
4. Wait for upload to complete (may take 5-10 minutes for large datasets)

**Option B: Mount Google Drive**

If your datasets are already in Google Drive:

```python
from google.colab import drive
drive.mount('/content/drive')

# Copy datasets to Colab workspace
!cp -r /content/drive/MyDrive/SignBridge/Data ./
```

### Step 5: Upload Training Scripts

**Upload scripts folder:**

1. On your laptop, zip the `scripts` folder:
   - Right-click `scripts` folder → Send to → Compressed (zipped) folder
   - Name it `scripts.zip`

2. In Colab, run:

```python
from google.colab import files
import zipfile

uploaded = files.upload()

for filename in uploaded.keys():
    if filename.endswith('.zip'):
        with zipfile.ZipFile(filename, 'r') as zip_ref:
            zip_ref.extractall('.')
        print(f'✅ Extracted {filename}')
```

3. Upload `scripts.zip`

**Verify scripts are extracted:**
```python
!ls scripts/
```

**Expected output:**
```
extract_landmarks_csv.py
train_cnn.py
train_incremental.py
record_custom_gesture.py
```

### Step 6: Extract Landmarks

Run this cell:

```python
!python scripts/extract_landmarks_csv.py
```

**Expected output:**
```
Scanning Data/asl-dataset/...
Found 36 classes: ['0', '1', '2', ..., 'z']
Scanning Data/HandGesture/images/...
Found 10 classes: ['call_me', 'fingers_crossed', ...]
Processing images...
[Progress: 100/2500] Extracted landmarks...
Total images processed: 2500
Landmarks extracted: 2450
Images skipped (no hand): 50
Classes found: 46
✅ Saved to saved_models/landmarks_dataset.csv
```

**Expected time:** 3-5 minutes (faster on Colab CPU)

### Step 7: Train CNN Model

Run this cell:

```python
!python scripts/train_cnn.py
```

**Expected output:**
```
Found 46 classes
Loading images...
Train: 2000 samples, Val: 250 samples, Test: 250 samples
Epoch 1/30
[==============================] - 12s 60ms/step - loss: 2.1234 - accuracy: 0.2345
...
Epoch 15/30
[==============================] - 10s 50ms/step - loss: 0.1234 - accuracy: 0.9876
Test accuracy: 0.9850
✅ Saved: saved_models/cnn_model.h5
✅ Saved: saved_models/cnn_classes.json
```

**Expected time:** 10-20 minutes (much faster on GPU vs 30-60 min on CPU)

**Monitor GPU usage:**
```python
!nvidia-smi
```

You should see GPU utilization around 80-100% during training.

### Step 8: Train SGD Incremental Model

Run this cell:

```python
!python scripts/train_incremental.py
```

**Expected output:**
```
Loading landmarks_dataset.csv...
Features shape: (2450, 63)
Labels shape: (2450,)
Train: 1960 samples, Test: 490 samples
Fitting StandardScaler...
Training SGDClassifier...
Test accuracy: 0.9785
✅ Saved: saved_models/sgd_landmark_model.pkl
✅ Saved: saved_models/scaler.pkl
✅ Saved: saved_models/sgd_classes.json
```

**Expected time:** 1-2 minutes

### Step 9: Verify All Files Created

```python
!ls -lh saved_models/
```

**Expected output:**
```
-rw-r--r-- 1 root root  15M saved_models/cnn_model.h5
-rw-r--r-- 1 root root  2.5K saved_models/cnn_classes.json
-rw-r--r-- 1 root root  850K saved_models/sgd_landmark_model.pkl
-rw-r--r-- 1 root root   12K saved_models/scaler.pkl
-rw-r--r-- 1 root root   1.2K saved_models/sgd_classes.json
-rw-r--r-- 1 root root   1.8M saved_models/landmarks_dataset.csv
```

### Step 10: Download Model Files

**Option A: Download Individually**

Run this cell to download all 5 model files:

```python
from google.colab import files

files.download('saved_models/cnn_model.h5')
files.download('saved_models/cnn_classes.json')
files.download('saved_models/sgd_landmark_model.pkl')
files.download('saved_models/scaler.pkl')
files.download('saved_models/sgd_classes.json')
```

**Option B: Download as ZIP**

```python
import zipfile
import os

# Create ZIP
with zipfile.ZipFile('saved_models.zip', 'w') as zipf:
    for file in ['cnn_model.h5', 'cnn_classes.json', 'sgd_landmark_model.pkl', 
                 'scaler.pkl', 'sgd_classes.json']:
        if os.path.exists(f'saved_models/{file}'):
            zipf.write(f'saved_models/{file}', file)

# Download
files.download('saved_models.zip')
```

### Step 11: Save to Google Drive (Optional)

If you want to keep models in Drive:

```python
from google.colab import drive
drive.mount('/content/drive')

# Copy models to Drive
!cp -r saved_models /content/drive/MyDrive/SignBridge/
```

### Step 12: Transfer to Your Laptop

1. **Create folder on laptop:**
   ```
   C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system\saved_models\
   ```

2. **Copy all 5 downloaded files** into `saved_models\` folder:
   - `cnn_model.h5`
   - `cnn_classes.json`
   - `sgd_landmark_model.pkl`
   - `scaler.pkl`
   - `sgd_classes.json`

3. **Verify on laptop:**
   ```cmd
   dir C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system\saved_models
   ```

**Expected output:**
```
cnn_model.h5
cnn_classes.json
sgd_landmark_model.pkl
scaler.pkl
sgd_classes.json
```

## ✅ Training Complete!

Your models are now ready. Continue with **HOW_TO_RUN.md** Section 3 to run the project.

## 💡 Tips

1. **Colab Session Timeout**: Colab sessions timeout after ~12 hours of inactivity. Save your work to Drive.

2. **GPU Limits**: Free tier has usage limits. If you hit limits, wait a few hours or use CPU runtime.

3. **Large Files**: If `Data.zip` is >100MB, consider uploading to Drive first, then mounting.

4. **Resume Training**: If training stops, you can resume by loading the last checkpoint (if implemented).

5. **Monitor Progress**: Use `tqdm` or print statements to track training progress.

## 🐛 Common Issues

### GPU Not Available
- **Solution**: Runtime → Change Runtime Type → T4 GPU → Save
- Wait a few minutes if all GPUs are in use

### Out of Memory
- **Solution**: Reduce batch size in `train_cnn.py` (change `batch_size=32` to `batch_size=16`)

### Upload Timeout
- **Solution**: Upload to Google Drive first, then mount Drive in Colab

### Files Not Downloading
- **Solution**: Right-click file in Colab file browser → Download

---

**Next Step**: See **HOW_TO_RUN.md** Section 3 to run the project with your trained models.



