
import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)

CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "data/chroma_db")
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "data/uploads")
