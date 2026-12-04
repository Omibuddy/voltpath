"""Model choices and fallback order. Keys are read from .env."""
import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()


def available() -> dict:
    """Models whose provider key is set, in fallback order."""
    models = {}
    if os.getenv("GOOGLE_API_KEY"):
        models["main"] = init_chat_model("google_genai:gemini-3.5-flash-lite", max_retries=1)
    if os.getenv("NVIDIA_API_KEY"):
        from langchain_nvidia_ai_endpoints import ChatNVIDIA

        models["nvidia"] = ChatNVIDIA(model="minimaxai/minimax-m3.1-flash")
    if os.getenv("GROQ_API_KEY"):
        models["groq"] = init_chat_model("groq:openai/gpt-oss-120b", max_retries=1)
    if os.getenv("GOOGLE_API_KEY"):
        # 20 requests a day on the free tier: keep for the demo.
        models["strong"] = init_chat_model("google_genai:gemini-3.6-flash", max_retries=1)
    return models
