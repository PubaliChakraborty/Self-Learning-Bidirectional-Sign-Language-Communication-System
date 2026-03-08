from typing import Any, Dict

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from backend.database.mongodb import get_feedback_count
from backend.models.incremental_learner import add_new_sample, get_stats
from backend.models.mediapipe_extractor import extract_landmarks
from backend.utils.image_utils import decode_base64_image


router = APIRouter()


@router.post("/feedback")
async def submit_feedback(payload: Dict[str, Any]) -> Dict[str, Any]:
  try:
    image_b64 = payload.get("image_base64")
    correct_label = payload.get("correct_label")

    if not image_b64 or not correct_label:
      raise HTTPException(
        status_code=400,
        detail="Both 'image_base64' and 'correct_label' are required.",
      )

    image_bytes = decode_base64_image(image_b64)
    if image_bytes is None:
      raise HTTPException(status_code=400, detail="Invalid base64 image data.")

    landmarks = extract_landmarks(image_bytes)
    if landmarks is None:
      raise HTTPException(status_code=400, detail="No hand detected in the provided image.")

    update_result = add_new_sample(landmarks, correct_label)

    return {
      "saved": True,
      "model_updated": update_result.get("updated", False),
      "is_new_class": update_result.get("is_new_class", False),
      "message": "Model updated instantly!",
    }
  except HTTPException:
    raise
  except FileNotFoundError as e:
    raise HTTPException(status_code=503, detail=str(e)) from e
  except Exception as e:
    return JSONResponse(status_code=500, content={"error": str(e)})


@router.get("/feedback/stats")
async def feedback_stats() -> Dict[str, Any]:
  try:
    feedback_count = await get_feedback_count()
    stats = get_stats()
    return {
      "feedback_count": feedback_count,
      "total_classes": stats.get("total_classes", 0),
      "known_classes": stats.get("known_classes", []),
      "last_updated": stats.get("last_updated"),
    }
  except Exception as e:
    return JSONResponse(status_code=500, content={"error": str(e)})




