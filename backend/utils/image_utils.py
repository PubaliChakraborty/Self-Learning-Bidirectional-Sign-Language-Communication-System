import base64
import os
from typing import Optional


def decode_base64_image(image_base64: str) -> Optional[bytes]:
  """
  Decode a base64 image string (with or without data URL prefix) to raw bytes.
  """
  if not image_base64:
    return None
  if "," in image_base64:
    _, b64_data = image_base64.split(",", 1)
  else:
    b64_data = image_base64
  try:
    return base64.b64decode(b64_data)
  except (base64.binascii.Error, ValueError):
    return None


def guess_mime_type(path: str) -> str:
  ext = os.path.splitext(path)[1].lower()
  if ext in {".jpg", ".jpeg"}:
    return "image/jpeg"
  if ext == ".png":
    return "image/png"
  if ext == ".webp":
    return "image/webp"
  if ext == ".gif":
    return "image/gif"
  if ext == ".mp4":
    return "video/mp4"
  return "application/octet-stream"




