from backend.routes.recognize import router as recognize_router
from backend.routes.feedback import router as feedback_router
from backend.routes.text_to_sign import router as text_to_sign_router
from backend.routes.speech import router as speech_router
from backend.routes.vocab import router as vocab_router

__all__ = [
    'recognize_router',
    'feedback_router',
    'text_to_sign_router',
    'speech_router',
    'vocab_router',
]
