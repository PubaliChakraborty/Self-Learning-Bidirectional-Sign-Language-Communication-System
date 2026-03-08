# SignBridge — Self-Learning Bidirectional Sign Language Communication System

A complete full-stack ML project for real-time sign language recognition and translation, featuring instant self-learning capabilities.

## 🎯 Project Overview

SignBridge enables bidirectional communication between sign language users and non-signers through:
- **Sign → Text**: Real-time hand gesture recognition with dual-model prediction (CNN + SGD)
- **Text → Sign**: Visual sign language display from text input
- **Speech Integration**: Text-to-speech and speech-to-text for complete accessibility
- **Self-Learning**: Instant model updates via user feedback (no retraining required)

## 🏗️ System Architecture

### Layer 1: Web/Mobile App
- Camera input for gesture capture
- Audio input for speech recognition
- Text input for translation
- Real-time UI display

### Layer 2: Processing Layer
- **Gesture Processing**: MediaPipe Hands → 21 landmarks → Dual model prediction
- **Speech Processing**: STT (audio → text) and TTS (text → audio)
- **Self-Learning**: Confidence-based feedback → instant `partial_fit()` updates

### Layer 3: Backend API (FastAPI)
- RESTful endpoints for all operations
- Model inference and management
- Database integration

### Layer 4: MongoDB Database
- `sign_vocabulary`: Available signs and gestures
- `feedback_data`: User feedback samples
- `model_versions`: Model metadata

## 📁 Project Structure

```
sign-language-system/
├── Data/                          # Dataset folders (NEVER MODIFY)
│   ├── asl-dataset/              # 36 classes (0-9, a-z)
│   └── HandGesture/images/       # 10 gesture classes
│
├── backend/                       # FastAPI backend
│   ├── main.py                   # FastAPI app entry point
│   ├── config.py                 # Configuration
│   ├── models/                   # ML model loaders
│   ├── routes/                   # API endpoints
│   ├── database/                 # MongoDB integration
│   └── utils/                    # Helper functions
│
├── scripts/                      # Training scripts
│   ├── extract_landmarks_csv.py  # Extract MediaPipe landmarks
│   ├── train_cnn.py              # Train CNN on raw images
│   ├── train_incremental.py      # Train SGD on landmarks
│   └── record_custom_gesture.py  # Record new gestures
│
├── saved_models/                 # Trained models (created after training)
│   ├── cnn_model.h5
│   ├── cnn_classes.json
│   ├── sgd_landmark_model.pkl
│   ├── scaler.pkl
│   ├── sgd_classes.json
│   └── landmarks_dataset.csv
│
├── sign_videos/                  # Sign language videos/GIFs
│
└── frontend/                     # React + Vite frontend
    └── src/
        ├── components/           # UI components
        ├── hooks/                # Custom React hooks
        ├── store/                # Zustand state management
        └── api/                  # API client
```

## 🚀 Quick Start

### First Time Setup

1. **Install Python dependencies:**
   ```bash
   pip install -r backend/requirements.txt
   ```

2. **Install Node.js dependencies:**
   ```bash
   cd frontend
   npm install
   cd ..
   ```

3. **Install MongoDB:**
   - Download from: https://www.mongodb.com/try/download/community
   - Install as Windows Service
   - Or use: `choco install mongodb`

4. **Create `.env` file:**
   ```bash
   copy .env.example .env
   ```
   Edit `.env` with your MongoDB URI if needed.

### Training the Models

**Option A: Train on Your Laptop**
```bash
python scripts/extract_landmarks_csv.py
python scripts/train_cnn.py
python scripts/train_incremental.py
```

**Option B: Train on Google Colab (Recommended)**
See `COLAB_TRAINING.md` for detailed instructions.

### Running the Project

1. **Start MongoDB:**
   ```bash
   net start MongoDB
   ```

2. **Start Backend (new terminal):**
   ```bash
   cd backend
   uvicorn main:app --reload --port 8000
   ```

3. **Start Frontend (new terminal):**
   ```bash
   cd frontend
   npm run dev
   ```

4. **Open Browser:**
   - Web App: http://localhost:5173
   - API Docs: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

## 📖 Detailed Instructions

For complete step-by-step instructions with Windows CMD commands, see **[HOW_TO_RUN.md](HOW_TO_RUN.md)**.

## 🎓 Features

### Dual Model Prediction
- **CNN Model**: Trained on raw 64x64 RGB images (46 classes)
- **SGD Model**: Trained on MediaPipe landmarks (63 features)
- **Winner Selection**: Returns prediction with higher confidence

### Self-Learning System
- Low confidence (<65%) triggers feedback modal
- User provides correct label
- `SGDClassifier.partial_fit()` updates model instantly
- New classes added automatically
- No full retraining required

### Speech Integration
- **Text-to-Speech**: Converts transcript to audio (plays automatically)
- **Speech-to-Text**: Converts microphone input to text

### Real-Time Recognition
- Webcam captures frames every 800ms
- MediaPipe extracts hand landmarks
- Both models predict simultaneously
- Best result displayed with confidence bar
- Auto-appends to transcript when stable (≥65% confidence for 1.5s)

## 🔧 API Endpoints

- `POST /api/recognize/frame` - Recognize sign from base64 image
- `POST /api/feedback` - Submit feedback for self-learning
- `POST /api/text-to-sign` - Translate text to sign language
- `POST /api/tts` - Text-to-speech conversion
- `POST /api/stt` - Speech-to-text conversion
- `GET /api/vocabulary` - Get all available signs
- `GET /health` - Health check with model status

Full API documentation: http://localhost:8000/docs

## 🎬 Adding Custom Gestures

Record new gestures interactively:

```bash
python scripts/record_custom_gesture.py
```

Follow prompts to:
1. Enter gesture name
2. Show hand to webcam
3. Press SPACE to capture 50 frames
4. Model updates instantly!

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Find process on port 8000
netstat -ano | findstr :8000
# Kill process (replace PID)
taskkill /PID <PID> /F
```

### MongoDB Not Connecting
```bash
# Start MongoDB service
net start MongoDB
# Or start manually
"C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe" --dbpath "C:\data\db"
```

### Models Not Found
Run training scripts first (see Training section above).

For more troubleshooting, see **HOW_TO_RUN.md** Section 5.

## 📊 Model Performance

- **CNN Accuracy**: ~98-99% on test set
- **SGD Accuracy**: ~97-98% on test set
- **Inference Time**: <100ms per frame
- **Self-Learning**: Instant (no retraining delay)

## 🛠️ Technology Stack

- **Backend**: FastAPI, TensorFlow, MediaPipe, scikit-learn
- **Frontend**: React 18, Vite, Tailwind CSS, Zustand
- **Database**: MongoDB with Motor (async driver)
- **ML Models**: CNN (Keras) + SGDClassifier (scikit-learn)

## 📝 License

This project is developed for academic purposes (RV University Bangalore Final Year Project).

## 👥 Credits

Developed as a final year project demonstrating:
- Full-stack ML application development
- Real-time computer vision
- Incremental learning systems
- Accessible communication technology

---

**For detailed setup instructions, see [HOW_TO_RUN.md](HOW_TO_RUN.md)**



