import ollama
from config import settings
import re

class IntentRouter:
    GREETING_PATTERN = re.compile(
        r"^\s*(halo|hallo|hai|hi|hello|selamat pagi|selamat siang|selamat sore|selamat malam|pagi|siang|sore|malam)\s*[!.]?\s*$",
        re.IGNORECASE,
    )

    @staticmethod
    def is_greeting(question):
        """Deteksi sapaan singkat agar tidak diproses sebagai query SOP."""
        if not question:
            return False
        return bool(IntentRouter.GREETING_PATTERN.match(question.strip()))

    @staticmethod
    def route(question):
        """
        Klasifikasi ke: GREETING, RAG, TAG, atau ANALYSIS.
        """
        if IntentRouter.is_greeting(question):
            return "GREETING"

        prompt = f"""Tugas: Klasifikasikan pertanyaan user ke dalam salah satu kategori: 'RAG', 'TAG', atau 'ANALYSIS'.

Aturan:
- RAG: Pertanyaan tentang dokumen SOP, prosedur, aturan.
- TAG: Pertanyaan tentang nilai sensor, alamat tag (seperti DB1.X1), value database, atau deskripsi alat.
- ANALYSIS: Pertanyaan yang menggabungkan data nilai (tag) dengan aturan (SOP).

Pertanyaan: "{question}"

Balas hanya dengan satu kata: RAG, TAG, atau ANALYSIS."""

        try:
            response = ollama.chat(model=settings.LLM_MODEL, messages=[
                {'role': 'user', 'content': prompt}
            ])
            intent = response['message']['content'].strip().upper()
            
            if "ANALYSIS" in intent: return "ANALYSIS"
            if "TAG" in intent: return "TAG"
            return "RAG"
        except:
            return "RAG"

    @staticmethod
    def extract_tag_name(question):
        """Mengekstrak format tag seperti DB1.X1 menggunakan Regex"""
        # Mencari pola huruf+angka+titik+huruf+angka (contoh: DB1.X1)
        match = re.search(r'[A-Z0-9]+\.[A-Z0-9]+', question.upper())
        if match:
            return match.group(0)
        return None

    @staticmethod
    def extract_value(question):
        """Mengekstrak angka dari pertanyaan"""
        match = re.search(r'\b\d+\b', question)
        if match:
            return int(match.group(0))
        return None
