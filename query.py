import numpy as np
import ollama
from vector_store import get_embedding, load_index
from config import settings
from tag_query import tag_tool
from intent_router import IntentRouter
import os

def get_rag_context(question):
    index, metadata = load_index()
    if not index: return "", []
    q_vec = np.array([get_embedding(question)]).astype('float32')
    D, I = index.search(q_vec, k=8)
    context = ""
    sources = set()
    for idx in I[0]:
        if idx != -1 and idx < len(metadata):
            context += metadata[idx]['text'] + "\n---\n"
            sources.add(metadata[idx]['source'])
    return context, list(sources)

def run_query(question):
    mode = IntentRouter.route(question)
    tag_name = IntentRouter.extract_tag_name(question)
    
    response_data = {
        "answer": "",
        "mode": mode.lower(),
        "sources": [],
        "data_sources": [],
        "tag_results": []
    }

    # --- MODE GREETING ---
    if mode == "GREETING":
        response_data["answer"] = (
            "Halo! Saya siap membantu pertanyaan seputar SOP pabrik sawit. "
            "Silakan tanyakan prosedur atau langkah kerja yang Anda butuhkan."
        )
        return response_data

    # --- MODE TAG ---
    if mode == "TAG":
        results = []
        if tag_name:
            results = tag_tool.search_by_tag_name(tag_name)
        
        # Jika belum ketemu berdasarkan nama, cari berdasarkan comment (like)
        if not results:
            results = tag_tool.search_by_comment(question)
        
        # Jika masih belum ketemu, cari berdasarkan value (angka)
        if not results and IntentRouter.extract_value(question):
            results = tag_tool.search_by_value(IntentRouter.extract_value(question))

        if not results:
            response_data["answer"] = "Data tag tidak ditemukan dalam database."
        else:
            response_data["tag_results"] = results
            response_data["data_sources"] = ["database: tag"]
            
            # Buat jawaban natural menggunakan LLM
            prompt = f"Gunakan data teknis dari database berikut untuk menjawab pertanyaan: '{question}'. Data: {str(results)}. Jelaskan artinya secara natural dan singkat."
            res = ollama.chat(model=settings.LLM_MODEL, messages=[{'role': 'user', 'content': prompt}])
            response_data["answer"] = res['message']['content']

    # --- MODE ANALYSIS ---
    elif mode == "ANALYSIS":
        context, sources = get_rag_context(question)
        
        # Ambil data tag pendukung
        tag_data = []
        if tag_name:
            tag_data = tag_tool.search_by_tag_name(tag_name)
        else:
            tag_data = tag_tool.search_by_comment(question)
            
        response_data["sources"] = sources
        response_data["data_sources"] = ["database: tag"] if tag_data else []
        response_data["tag_results"] = tag_data

        prompt = f"""Tugas: Analisis kondisi teknis berdasarkan aturan SOP.
        DATA TAG DARI DATABASE: {str(tag_data)}
        KONTEKS SOP DOKUMEN: {context}
        PERTANYAAN: {question}
        
        Jawablah apakah kondisi data tag tersebut normal atau menyimpang berdasarkan SOP. Gunakan bahasa profesional."""
        
        res = ollama.chat(model=settings.LLM_MODEL, messages=[{'role': 'user', 'content': prompt}])
        response_data["answer"] = res['message']['content']

    # --- MODE RAG (Default) ---
    else:
        context, sources = get_rag_context(question)
        response_data["sources"] = sources
        if not context:
            response_data["answer"] = "Konteks SOP tidak ditemukan. Mohon Ingest dokumen."
        else:
            prompt = f"Jawab pertanyaan berikut hanya berdasarkan SOP: '{question}'. Konteks: {context}"
            res = ollama.chat(model=settings.LLM_MODEL, messages=[{'role': 'user', 'content': prompt}])
            response_data["answer"] = res['message']['content']

    return response_data
