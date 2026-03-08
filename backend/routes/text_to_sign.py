import os
from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, JSONResponse

from backend.config import ASL_DATA_PATH, GESTURE_DATA_PATH, SIGN_VIDEOS_PATH
from backend.utils.image_utils import guess_mime_type


router = APIRouter()


def _list_images(directory: str) -> List[str]:
    if not os.path.isdir(directory):
        return []
    valid_exts = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".JPG", ".JPEG", ".PNG", ".WEBP", ".GIF")
    results = []
    for entry in os.listdir(directory):
        if entry.lower().endswith(valid_exts):
            results.append(os.path.join(directory, entry))
    return results


def _find_word_video(word: str) -> str:
  base_name = word.lower()
  for ext in (".gif", ".mp4"):
    candidate = os.path.join(SIGN_VIDEOS_PATH, base_name + ext)
    if os.path.isfile(candidate):
      return f"/static/signs/{base_name}{ext}"
  return ""


def _letter_image_url(letter: str) -> str:
  letter_lower = letter.lower()
  letter_dir = os.path.join(ASL_DATA_PATH, letter_lower)
  images = _list_images(letter_dir)
  if images:
    filename = os.path.basename(images[0])
    return f"/static/dataset/asl_dataset/{letter_lower}/{filename}"
  gesture_dir = os.path.join(GESTURE_DATA_PATH, letter_lower)
  images = _list_images(gesture_dir)
  if images:
    filename = os.path.basename(images[0])
    return f"/static/dataset/HandGesture/images/{letter_lower}/{filename}"
  return ""


@router.post("/text-to-sign")
async def text_to_sign(payload: Dict[str, Any]) -> Dict[str, Any]:
  try:
    text = payload.get("text", "")
    if not isinstance(text, str) or not text.strip():
      raise HTTPException(status_code=400, detail="Text is required.")

    cleaned = text.strip()
    upper_text = cleaned.upper()
    words = [w for w in upper_text.split() if w]

    tokens: List[Dict[str, Any]] = []

    for word in words:
      lower_word = word.lower()
      video_url = _find_word_video(lower_word)
      if video_url:
        tokens.append(
          {
            "word": word,
            "type": "word_sign",
            "video_url": video_url,
            "letters": None,
          }
        )
        continue

      letters_info: List[Dict[str, Any]] = []
      for ch in word:
        if not ch.isalpha():
          continue
        img_url = _letter_image_url(ch)
        if img_url:
          letters_info.append({"letter": ch, "image_url": img_url})

      tokens.append(
        {
          "word": word,
          "type": "spelled",
          "video_url": None,
          "letters": letters_info,
        }
      )

    return {"tokens": tokens}
  except HTTPException:
    raise
  except Exception as e:
    return JSONResponse(status_code=500, content={"error": str(e)})


@router.get("/signs/{label}/image")
async def get_sign_image(label: str):
  try:
    label_lower = label.lower()
    asl_dir = os.path.join(ASL_DATA_PATH, label_lower)
    images = _list_images(asl_dir)

    if not images:
      gesture_dir = os.path.join(GESTURE_DATA_PATH, label_lower)
      images = _list_images(gesture_dir)

    if not images:
      raise HTTPException(status_code=404, detail="Sign image not found.")

    path = images[0]
    media_type = guess_mime_type(path)
    return FileResponse(path, media_type=media_type)
  except HTTPException:
    raise
  except Exception as e:
    return JSONResponse(status_code=500, content={"error": str(e)})



