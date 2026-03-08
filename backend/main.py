import os
from typing import Any, Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.config import (
  ASL_DATA_PATH,
  CORS_ORIGINS,
  SIGN_VIDEOS_PATH,
)
from backend.database.mongodb import get_database, is_db_connected
from backend.models.cnn_classifier import load_cnn_model
from backend.models.incremental_learner import load_sgd_model
from backend.routes.feedback import router as feedback_router
from backend.routes.recognize import router as recognize_router
from backend.routes.speech import router as speech_router
from backend.routes.text_to_sign import router as text_to_sign_router
from backend.routes.vocab import router as vocab_router


app = FastAPI(title="SignBridge Backend")


origins = [origin.strip() for origin in CORS_ORIGINS.split(",") if origin.strip()]

app.add_middleware(
  CORSMiddleware,
  allow_origins=origins,
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)


cnn_loaded = False
sgd_loaded = False
db_connected = False


@app.on_event("startup")
async def startup() -> None:
  global cnn_loaded, sgd_loaded, db_connected
  try:
    load_cnn_model()
    cnn_loaded = True
  except FileNotFoundError as e:
    print(f"⚠️ {e}")

  try:
    load_sgd_model()
    sgd_loaded = True
  except FileNotFoundError as e:
    print(f"⚠️ {e}")

  try:
    db = await get_database()
    db_connected = db is not None and is_db_connected()
  except Exception as e:
    db_connected = False
    print(f"⚠️ MongoDB connection failed: {e}")

  if cnn_loaded and sgd_loaded:
    print("✅ All models loaded. Server ready.")
  else:
    print("Server running but predictions may be disabled.")
    print("Run training scripts first.")


dataset_root = os.path.dirname(ASL_DATA_PATH)

if os.path.isdir(SIGN_VIDEOS_PATH):
  app.mount(
    "/static/signs",
    StaticFiles(directory=SIGN_VIDEOS_PATH),
    name="signs",
  )

if os.path.isdir(dataset_root):
  app.mount(
    "/static/dataset",
    StaticFiles(directory=dataset_root),
    name="dataset",
  )


app.include_router(recognize_router, prefix="/api")
app.include_router(feedback_router, prefix="/api")
app.include_router(text_to_sign_router, prefix="/api")
app.include_router(speech_router, prefix="/api")
app.include_router(vocab_router, prefix="/api")


@app.get("/health")
async def health() -> Dict[str, Any]:
  global cnn_loaded, sgd_loaded, db_connected
  ready = cnn_loaded and sgd_loaded and db_connected
  message = "Ready" if ready else "Run training scripts first"
  return {
    "status": "ok" if ready else "degraded",
    "cnn_loaded": bool(cnn_loaded),
    "sgd_loaded": bool(sgd_loaded),
    "db_connected": bool(db_connected),
    "message": message,
  }


