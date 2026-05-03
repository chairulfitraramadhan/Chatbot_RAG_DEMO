import numpy as np
import faiss
from loader import load_sop_documents, chunk_text
from vector_store import get_embedding, save_index

def run_ingestion():
    """Fungsi utama untuk memproses dokumen ke Vector DB dengan laporan lengkap"""
    indexed_data, skipped_files = load_sop_documents()
    
    if not indexed_data:
        return {
            "status": "Gagal",
            "message": "Tidak ada teks yang berhasil dibaca dari folder SOP.",
            "indexed_files": 0,
            "skipped_files": skipped_files
        }

    all_chunks = []
    processed_files_count = len(indexed_data)
    
    for doc in indexed_data:
        chunks = chunk_text(doc['content'])
        for c in chunks:
            all_chunks.append({"text": c, "source": doc['source']})
    
    print(f"Memulain embedding untuk {len(all_chunks)} chunks...")
    embeddings = []
    valid_chunks = []
    
    for i, chunk in enumerate(all_chunks):
        vec = get_embedding(chunk['text'])
        if vec:
            embeddings.append(vec)
            valid_chunks.append(chunk)
    
    if not embeddings:
        return {"status": "Gagal", "message": "Gagal menghasilkan embedding dari Ollama."}

    # Simpan ke FAISS
    embeddings = np.array(embeddings).astype('float32')
    index = faiss.IndexFlatL2(len(embeddings[0]))
    index.add(embeddings)
    
    save_index(index, valid_chunks)
    
    return {
        "status": "Sukses",
        "indexed_chunks": len(valid_chunks),
        "indexed_files": processed_files_count,
        "skipped_files": skipped_files
    }
