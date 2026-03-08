import os
from typing import Any, Dict, List

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.config import ASL_DATA_PATH, GESTURE_DATA_PATH, CUSTOM_DATA_PATH


router = APIRouter()


def _list_immediate_subdirs(path: str) -> List[str]:
  if not os.path.isdir(path):
    return []
  items: List[str] = []
  for entry in os.listdir(path):
    full = os.path.join(path, entry)
    if os.path.isdir(full):
      items.append(entry)
  items.sort()
  return items


@router.get("/vocabulary")
async def get_vocabulary() -> Dict[str, Any]:
  try:
    letters = _list_immediate_subdirs(ASL_DATA_PATH)
    gestures = _list_immediate_subdirs(GESTURE_DATA_PATH)
    custom = _list_immediate_subdirs(CUSTOM_DATA_PATH)

    all_labels = set(letters) | set(gestures) | set(custom)

    return {
      "letters": letters,
      "gestures": gestures,
      "custom": custom,
      "total": len(all_labels),
    }
  except Exception as e:
    return JSONResponse(status_code=500, content={"error": str(e)})




