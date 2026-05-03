import os
import numpy as np
import faiss
import ollama
import pickle
from config import settings

def get_embedding(text):
    """Mendapatkan embedding dari Ollama nomic-embed-text"""
    try:
        response = ollama.embeddings(model=settings.EMBED_MODEL, prompt=text)
        return response['embedding']
    except Exception as e:
        print(f"Embedding error: {e}")
        return None

def save_index(index, metadata):
    """Menyimpan database FAISS ke disk"""
    if not os.path.exists(settings.VECTOR_DB_DIR):
        os.makedirs(settings.VECTOR_DB_DIR)
    
    faiss.write_index(index, settings.INDEX_FILE)
    with open(settings.META_FILE, 'wb') as f:
        pickle.dump(metadata, f)

def load_index():
    """Memuat database FAISS dari disk"""
    if not os.path.exists(settings.INDEX_FILE):
        return None, None
    
    index = faiss.read_index(settings.INDEX_FILE)
    with open(settings.META_FILE, 'rb') as f:
        metadata = pickle.load(f)
    return index, metadata
