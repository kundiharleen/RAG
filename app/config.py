
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_EMBEDDING_MODEL = os.getenv(
    "GEMINI_EMBEDDING_MODEL",
    "gemini-embedding-001"
)

GEMINI_EMBEDDING_DIMENSIONS = int(
    os.getenv("GEMINI_EMBEDDING_DIMENSIONS", "768")
)

# EMBEDDING_MODEL = os.getenv(
#     "EMBEDDING_MODEL",
#     "text-embedding-3-small"
# )

# LLM_MODEL = os.getenv(
#     "LLM_MODEL",
#     "gpt-4.1-mini"
# )

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing")
