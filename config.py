import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    LLM_MODEL = "llama3:latest"
    EMBED_MODEL = "nomic-embed-text"
    
    # SOP Folder (Read Only)
    SOP_FOLDER = r"D:\PEI\chatbot-demo\PalmOilMill-Secret"
    
    # Vector DB Path
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    VECTOR_DB_DIR = os.path.join(BASE_DIR, "vector_db")
    INDEX_FILE = os.path.join(VECTOR_DB_DIR, "index.faiss")
    META_FILE = os.path.join(VECTOR_DB_DIR, "meta.pkl")

    # Real-Time Database Config
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASS = os.getenv("DB_PASS", "")
    DB_NAME = os.getenv("DB_NAME", "chatbot-demo")

settings = Config()
