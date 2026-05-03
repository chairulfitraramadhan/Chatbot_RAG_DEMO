# PKS SOP Chatbot - RAG Demo (Python Version)

Sistem RAG sederhana dan modular untuk menjawab pertanyaan berdasarkan dokumen SOP Pabrik Kelapa Sawit (PKS).

## Persiapan
1. Pastikan **Ollama** terinstall dan running.
2. Download model:
   ```bash
   ollama pull llama3
   ollama pull nomic-embed-text
   ```

## Cara Menjalankan
1. Masuk ke folder backend:
   ```bash
   cd backend
   ```
2. Install dependensi:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi:
   ```bash
   python main.py
   ```

## Pengujian API

### 1. Ingestion (Index Dokumen)
Panggil ini sekali saat pertama kali atau jika ada file SOP baru.
- **URL**: `POST http://localhost:8000/ingest`
- **Method**: `POST`

### 2. Query (Tanya Jawab)
- **URL**: `POST http://localhost:8000/query`
- **Method**: `POST`
- **Body (JSON)**:
  ```json
  {
    "question": "Apa prosedur untuk sterilisasi buah?"
  }
  ```

## Aturan Sistem
- **Keamanan**: Hanya membaca file dari folder `PalmOilMill-Secret`.
- **Integritas**: Hanya menjawab jika informasi ada di dokumen. Jika tidak ada, memberikan respon standar.
- **Referensi**: Menyertakan nama file sumber di setiap jawaban.
