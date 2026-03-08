import base64
from typing import Any, Dict

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from backend.models.predictor import predict
from backend.utils.image_utils import decode_base64_image


router = APIRouter()


@router.post("/recognize")
async def recognize_image(file: UploadFile = File(...)) -> Dict[str, Any]:
  try:
    image_bytes = await file.read()
    if not image_bytes:
      raise HTTPException(status_code=400, detail="Empty image file.")
    result = predict(image_bytes)
    return result
  except FileNotFoundError as e:
    raise HTTPException(status_code=503, detail=str(e)) from e
  except HTTPException:
    raise
  except Exception as e:
    return JSONResponse(status_code=500, content={"error": str(e)})


@router.post("/recognize/frame")
async def recognize_frame(payload: Dict[str, Any]) -> Dict[str, Any]:
  try:
    image_b64 = payload.get("image")
    if not image_b64:
      raise HTTPException(status_code=400, detail="Missing 'image' field in request body.")

    image_bytes = decode_base64_image(image_b64)
    if image_bytes is None:
      raise HTTPException(status_code=400, detail="Invalid base64 image data.")

    result = predict(image_bytes)
    return result
  except FileNotFoundError as e:
    raise HTTPException(status_code=503, detail=str(e)) from e
  except HTTPException:
    raise
  except Exception as e:
    return JSONResponse(status_code=500, content={"error": str(e)})




