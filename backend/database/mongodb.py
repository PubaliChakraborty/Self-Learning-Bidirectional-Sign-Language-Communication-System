from typing import Optional

import motor.motor_asyncio
from pymongo.errors import PyMongoError

from backend.config import MONGODB_URI, DB_NAME


_client: Optional[motor.motor_asyncio.AsyncIOMotorClient] = None
_db = None
_db_connected: bool = False


async def get_database():
  global _client, _db, _db_connected
  if _db is not None and _db_connected:
    return _db

  try:
    _client = motor.motor_asyncio.AsyncIOMotorClient(MONGODB_URI)
    _db = _client[DB_NAME]
    await _db.command("ping")
    _db_connected = True
    return _db
  except PyMongoError:
    _db_connected = False
    return None


def is_db_connected() -> bool:
  return _db_connected


async def get_feedback_count() -> int:
  db = await get_database()
  if db is None:
    return 0
  try:
    count = await db.feedback_data.count_documents({})
    return int(count)
  except PyMongoError:
    return 0




