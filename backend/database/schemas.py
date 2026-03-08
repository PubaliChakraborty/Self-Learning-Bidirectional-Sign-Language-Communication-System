from datetime import datetime
from typing import List, Optional, Dict, Any

from pydantic import BaseModel


class FeedbackData(BaseModel):
  image_path: str
  landmarks: List[float]
  correct_label: str
  original_prediction: str
  original_confidence: float
  timestamp: datetime
  used_in_training: bool = False


class PredictionResult(BaseModel):
  label: str
  confidence: float
  needs_feedback: bool
  method: str
  top3: List[Dict[str, Any]]
  landmarks_detected: bool


class TextToSignToken(BaseModel):
  word: str
  type: str
  video_url: Optional[str] = None
  letters: Optional[List[Dict[str, Any]]] = None




