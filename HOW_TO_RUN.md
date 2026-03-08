# How to Run SignBridge — Complete Windows Guide

This guide shows you **exact copy-paste commands** to run the project on Windows from scratch.

---

## SECTION 1 — INSTALL EVERYTHING ONCE

### Step 1.1: Install Python Dependencies

Open **Command Prompt** (CMD) or **PowerShell** and navigate to the project:

```cmd
cd C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system
```

**Expected output:**
```
C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system>
```

Install Python packages:

```cmd
pip install -r backend\requirements.txt
```

**Expected output:**
```
Collecting fastapi
Collecting uvicorn[standard]
Collecting tensorflow>=2.10
...
Successfully installed fastapi-0.104.1 uvicorn-0.24.0 tensorflow-2.13.0 ...
```

**Verification command:**
```cmd
python -c "import fastapi, tensorflow, mediapipe; print('✅ All Python packages installed')"
```

**Expected output:**
```
✅ All Python packages installed
```

---

### Step 1.2: Install Node.js Dependencies

Navigate to frontend folder:

```cmd
cd frontend
```

Install Node packages:

```cmd
npm install
```

**Expected output:**
```
added 234 packages, and audited 235 packages in 15s
found 0 vulnerabilities
```

**Verification command:**
```cmd
npm list --depth=0
```

**Expected output:**
```
signbridge-frontend@1.0.0
├── axios@1.6.0
├── react@18.2.0
├── react-dom@18.2.0
└── ...
```

Go back to root:

```cmd
cd ..
```

---

### Step 1.3: Install MongoDB on Windows

**Option A — Using MongoDB Installer (Recommended):**

1. Download MongoDB Community Server from: https://www.mongodb.com/try/download/community
2. Run installer, choose "Complete" installation
3. Install as Windows Service (check the box)
4. Install MongoDB Compass (GUI tool) — optional but helpful

**Option B — Using Chocolatey (if you have it):**

```cmd
choco install mongodb
```

**Verification command:**
```cmd
mongod --version
```

**Expected output:**
```
db version v7.0.0
Build Info: {...}
```

**Start MongoDB service:**

```cmd
net start MongoDB
```

**Expected output:**
```
The MongoDB service was started successfully.
```

**Alternative — Manual start (if service not installed):**

```cmd
"C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe" --dbpath "C:\data\db"
```

**Expected output:**
```
[initandlisten] waiting for connections on port 27017
```

**Keep this window open!** MongoDB must be running.

---

### Step 1.4: Verify All Installations

**Check Python:**
```cmd
python --version
```
**Expected:** `Python 3.10.x` or higher

**Check Node:**
```cmd
node --version
```
**Expected:** `v18.x.x` or higher

**Check npm:**
```cmd
npm --version
```
**Expected:** `9.x.x` or higher

**Check MongoDB:**
```cmd
mongo --version
```
**Expected:** MongoDB shell version info

---

## SECTION 2 — TRAIN THE MODEL

### Option A — Train on YOUR Laptop

**⚠️ WARNING:** Training CNN takes 30-60 minutes on CPU. Use Colab if your laptop is slow.

**Step 2.1: Extract Landmarks**

```cmd
cd C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system
python scripts\extract_landmarks_csv.py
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

**Expected time:** 5-10 minutes

**Step 2.2: Train CNN Model**

```cmd
python scripts\train_cnn.py
```

**Expected output:**
```
Found 46 classes
Loading images...
Train: 2000 samples, Val: 250 samples, Test: 250 samples
Epoch 1/30
[==============================] - 45s 225ms/step - loss: 2.1234 - accuracy: 0.2345
...
Epoch 15/30
[==============================] - 42s 210ms/step - loss: 0.1234 - accuracy: 0.9876
Test accuracy: 0.9850
✅ Saved: saved_models/cnn_model.h5
✅ Saved: saved_models/cnn_classes.json
```

**Expected time:** 30-60 minutes (depends on CPU/GPU)

**Step 2.3: Train SGD Incremental Model**

```cmd
python scripts\train_incremental.py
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

**Expected time:** 2-5 minutes

**Verify all files created:**

```cmd
dir saved_models
```

**Expected output:**
```
cnn_model.h5
cnn_classes.json
sgd_landmark_model.pkl
scaler.pkl
sgd_classes.json
landmarks_dataset.csv
```

**✅ Training complete!** You now have 5 model files + 1 CSV.

---

### Option B — Train on Google Colab (Recommended for Slow Laptops)

**Step 2.1: Open Colab**

1. Go to: https://colab.research.google.com
2. Click **File → New Notebook**

**Step 2.2: Enable GPU**

1. Click **Runtime → Change Runtime Type**
2. Select **T4 GPU** (free tier)
3. Click **Save**

**Step 2.3: Upload Datasets**

Run this cell to upload:

```python
from google.colab import files
import zipfile
import os

# Upload Data folder as ZIP
uploaded = files.upload()
for fn in uploaded.keys():
    if fn.endswith('.zip'):
        with zipfile.ZipFile(fn, 'r') as zip_ref:
            zip_ref.extractall('.')
        print(f'✅ Extracted {fn}')
```

**What to upload:**
- Zip your entire `Data` folder → upload `Data.zip`
- Zip your `scripts` folder → upload `scripts.zip`

**Step 2.4: Install Dependencies**

```python
!pip install mediapipe tensorflow scikit-learn opencv-python pandas pillow splitfolders
```

**Expected output:**
```
Successfully installed mediapipe-0.10.8 tensorflow-2.13.0 ...
```

**Step 2.5: Extract Landmarks**

```python
!python scripts/extract_landmarks_csv.py
```

**Expected output:** Same as Option A Step 2.1

**Step 2.6: Train CNN**

```python
!python scripts/train_cnn.py
```

**Expected output:** Same as Option A Step 2.2 (but faster on GPU — 10-20 minutes)

**Step 2.7: Train SGD**

```python
!python scripts/train_incremental.py
```

**Expected output:** Same as Option A Step 2.3

**Step 2.8: Download Model Files**

Run this cell to download all 5 files:

```python
from google.colab import files

files.download('saved_models/cnn_model.h5')
files.download('saved_models/cnn_classes.json')
files.download('saved_models/sgd_landmark_model.pkl')
files.download('saved_models/scaler.pkl')
files.download('saved_models/sgd_classes.json')
```

**Step 2.9: Paste Files to Your Laptop**

1. Create folder: `C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system\saved_models\`
2. Copy all 5 downloaded files into `saved_models\` folder
3. Verify:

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

**✅ Training complete!**

---

## SECTION 3 — RUN THE PROJECT EVERY TIME

### Step 3.1: Start MongoDB

**Open a NEW Command Prompt window** (keep it open):

```cmd
net start MongoDB
```

**Expected output:**
```
The MongoDB service was started successfully.
```

**OR if service not installed, run manually:**

```cmd
"C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe" --dbpath "C:\data\db"
```

**Expected output:**
```
[initandlisten] waiting for connections on port 27017
```

**⚠️ Keep this window open!**

---

### Step 3.2: Start Backend Server

**Open a NEW Command Prompt window:**

```cmd
cd C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system\backend
```

**Start FastAPI server:**

```cmd
uvicorn main:app --reload --port 8000
```

**Expected output:**
```
INFO:     Will watch for changes and reload.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345]
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
✅ All models loaded. Server ready.
INFO:     Application startup complete.
```

**⚠️ Keep this window open!**

**If you see:**
```
⚠️ CNN model not found. Run scripts/train_cnn.py first
⚠️ SGD model not found. Run scripts/train_incremental.py first
Server running but predictions disabled.
```

**→ You need to train models first (see Section 2).**

---

### Step 3.3: Start Frontend Server

**Open a NEW Command Prompt window:**

```cmd
cd C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system\frontend
```

**Start Vite dev server:**

```cmd
npm run dev
```

**Expected output:**
```
  VITE v5.0.0  ready in 500 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

**⚠️ Keep this window open!**

---

### Step 3.4: Open the Web App

1. Open your browser (Chrome/Firefox/Edge)
2. Go to: **http://localhost:5173**

**What you should see:**
- Dark navy blue background
- Top navbar: "🤟 SignBridge" with mode toggles
- Two columns:
  - **Left:** Webcam feed (green border when hand detected)
  - **Right:** Prediction display + transcript box
- Bottom status bar: "🟢 Models Ready"

**If models not loaded:**
- Yellow warning banner: "⚠️ Models not found. Please run training scripts first."
- Status bar: "🔴 Models Not Loaded"

---

### Step 3.5: Test Backend Health

Open in browser: **http://localhost:8000/health**

**Expected JSON response:**
```json
{
  "status": "ok",
  "cnn_loaded": true,
  "sgd_loaded": true,
  "db_connected": true,
  "message": "Ready"
}
```

---

### Step 3.6: View API Documentation

Open in browser: **http://localhost:8000/docs**

**What you should see:**
- Swagger UI with all API endpoints
- Try "POST /api/recognize/frame" → click "Try it out"
- Upload a test image

---

## SECTION 4 — ADD CUSTOM GESTURES

### Record a New Gesture

**Open Command Prompt:**

```cmd
cd C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system
```

**Run recording script:**

```cmd
python scripts\record_custom_gesture.py
```

**Expected output:**
```
🤟 SignBridge Custom Gesture Recorder
=====================================
Enter gesture name (e.g. thank_you, sorry): thank_you
✅ Created folder: Data/custom_gestures/thank_you/
Opening webcam...
Press SPACE when ready to record
```

**What happens on screen:**
1. Webcam window opens
2. MediaPipe skeleton drawn on your hand (red dots + white lines)
3. Press **SPACE** when ready
4. Countdown: "3... 2... 1... GO!"
5. Auto-captures 50 frames (shows progress: "Captured 10/50... 20/50...")
6. After capture:
   ```
   Extracting landmarks...
   Updating model...
   ✅ thank_you added! Model updated instantly.
   Record another gesture? (y/n):
   ```

**Recommended gestures to record:**
- `thank_you`
- `sorry`
- `hi` or `hello`
- `please`
- `help`

**After recording, the model updates INSTANTLY** — no retraining needed!

---

## SECTION 5 — FIX COMMON ERRORS

### Error 1: Port 8000 Already in Use

**Problem:**
```
ERROR: [Errno 10048] Only one usage of each socket address is permitted
```

**Solution — Find and kill process:**

```cmd
netstat -ano | findstr :8000
```

**Expected output:**
```
TCP    0.0.0.0:8000    0.0.0.0:0    LISTENING    12345
```

**Note the PID (last number): 12345**

**Kill the process:**

```cmd
taskkill /PID 12345 /F
```

**Expected output:**
```
SUCCESS: The process with PID 12345 has been terminated.
```

**Now start backend again:**

```cmd
cd C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system\backend
uvicorn main:app --reload --port 8000
```

---

### Error 2: Port 5173 Already in Use

**Problem:**
```
Port 5173 is in use, trying another one...
```

**Solution — Find and kill process:**

```cmd
netstat -ano | findstr :5173
```

**Expected output:**
```
TCP    0.0.0.0:5173    0.0.0.0:0    LISTENING    67890
```

**Kill the process:**

```cmd
taskkill /PID 67890 /F
```

**Now start frontend again:**

```cmd
cd C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system\frontend
npm run dev
```

---

### Error 3: MongoDB Not Connecting

**Problem:**
```
pymongo.errors.ServerSelectionTimeoutError: connection refused
```

**Solution 1 — Check if MongoDB is running:**

```cmd
net start MongoDB
```

**If service doesn't exist, start manually:**

```cmd
"C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe" --dbpath "C:\data\db"
```

**Solution 2 — Create data directory if missing:**

```cmd
mkdir C:\data\db
```

**Solution 3 — Check MongoDB port:**

```cmd
netstat -ano | findstr :27017
```

**Expected output:**
```
TCP    0.0.0.0:27017    0.0.0.0:0    LISTENING    11111
```

**If nothing shows, MongoDB is not running.**

---

### Error 4: Module Not Found

**Problem:**
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution — Reinstall dependencies:**

```cmd
cd C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system
pip install -r backend\requirements.txt
```

**If using virtual environment, activate it first:**

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r backend\requirements.txt
```

---

### Error 5: Model Not Found Error

**Problem:**
```
FileNotFoundError: CNN model not found. Run scripts/train_cnn.py first
```

**Solution — Train models (see Section 2):**

```cmd
cd C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system
python scripts\extract_landmarks_csv.py
python scripts\train_cnn.py
python scripts\train_incremental.py
```

**Verify files exist:**

```cmd
dir saved_models
```

**Must see these 5 files:**
- `cnn_model.h5`
- `cnn_classes.json`
- `sgd_landmark_model.pkl`
- `scaler.pkl`
- `sgd_classes.json`

---

### Error 6: Webcam Not Working

**Problem:**
- Browser shows "Camera permission denied"
- Black screen in webcam feed

**Solution:**
1. Click the **lock icon** in browser address bar
2. Set **Camera** to **Allow**
3. Refresh page (F5)

**Or in Chrome:**
1. Go to `chrome://settings/content/camera`
2. Add `http://localhost:5173` to allowed sites

---

## SECTION 6 — TEST EVERYTHING IS WORKING

### Test 1: Backend Health Check

**Open browser:** http://localhost:8000/health

**✅ Working state:**
```json
{
  "status": "ok",
  "cnn_loaded": true,
  "sgd_loaded": true,
  "db_connected": true,
  "message": "Ready"
}
```

**❌ Not working:**
```json
{
  "status": "ok",
  "cnn_loaded": false,
  "sgd_loaded": false,
  "db_connected": false,
  "message": "Run training scripts first"
}
```

---

### Test 2: API Documentation

**Open browser:** http://localhost:8000/docs

**✅ Working state:**
- Swagger UI loads
- All endpoints visible:
  - `/api/recognize/frame`
  - `/api/feedback`
  - `/api/text-to-sign`
  - `/api/tts`
  - `/api/stt`
  - `/api/vocabulary`

**Try a test:**
1. Click **POST /api/recognize/frame**
2. Click **Try it out**
3. Paste a base64 image in JSON body
4. Click **Execute**
5. Should return prediction with confidence

---

### Test 3: Web App

**Open browser:** http://localhost:5173

**✅ Working state:**
- Page loads without errors
- Navbar shows: "🤟 SignBridge"
- Status bar shows: "🟢 Models Ready"
- Webcam feed shows your face/hand
- When you show hand:
  - Green border appears
  - "🟢 Hand Detected" pill shows
  - Predictions appear in right column
  - Confidence bar shows percentage

**❌ Not working:**
- Yellow banner: "⚠️ Models not found"
- Status bar: "🔴 Models Not Loaded"
- No predictions appear

---

### Test 4: Sign-to-Text Flow

1. **Show hand to camera**
2. **Wait 1-2 seconds**
3. **✅ Should see:**
   - Letter/word appears in giant text
   - Confidence bar fills (green if ≥80%, yellow if 65-79%, red if <65%)
   - If confidence ≥65% and stable for 1.5s → auto-appends to transcript
4. **Click 🔊 Speak button**
5. **✅ Should hear:** Computer voice says transcript out loud

---

### Test 5: Text-to-Sign Flow

1. **Type text in input box:** "hello"
2. **Click ➡️ Translate**
3. **✅ Should see:**
   - Sign images/videos appear
   - Letters displayed in sequence (if spelled)
   - Or GIF/video plays (if word sign found)
4. **Click 🎤 Mic button (hold)**
5. **Speak:** "thank you"
6. **Release button**
7. **✅ Should see:** Text appears in input box
8. **Click Translate again**
9. **✅ Should see:** Signs for "thank you"

---

### Test 6: Self-Learning Feedback

1. **Show a hand gesture with low confidence (<65%)**
2. **✅ Feedback modal auto-opens**
3. **Select correct label from dropdown** (or type new one)
4. **Click Submit**
5. **✅ Should see:** "✅ Model Updated Instantly!" message
6. **Show same gesture again**
7. **✅ Should see:** Higher confidence now!

---

## QUICK REFERENCE — All Commands

**Start everything (3 separate CMD windows):**

```cmd
REM Window 1: MongoDB
net start MongoDB

REM Window 2: Backend
cd C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system\backend
uvicorn main:app --reload --port 8000

REM Window 3: Frontend
cd C:\Users\pubal\OneDrive\Desktop\Major5\sign-language-system\frontend
npm run dev
```

**URLs to open:**
- Web App: http://localhost:5173
- Backend Health: http://localhost:8000/health
- API Docs: http://localhost:8000/docs

**Stop everything:**
- Press `CTRL+C` in each CMD window
- Stop MongoDB: `net stop MongoDB`

---

## ✅ SUCCESS CHECKLIST

- [ ] All Python packages installed
- [ ] All Node packages installed
- [ ] MongoDB running on port 27017
- [ ] Backend running on port 8000
- [ ] Frontend running on port 5173
- [ ] Health check returns all `true`
- [ ] Web app loads without errors
- [ ] Webcam shows live feed
- [ ] Hand detection works (green border)
- [ ] Predictions appear in real-time
- [ ] Text-to-sign translation works
- [ ] Speech-to-text works (mic button)
- [ ] Text-to-speech works (speaker button)
- [ ] Feedback modal opens on low confidence
- [ ] Self-learning updates model instantly

**If all checked → Your project is fully working! 🎉**



