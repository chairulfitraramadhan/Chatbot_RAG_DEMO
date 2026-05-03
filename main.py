from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from ingest import run_ingestion
from query import run_query
import uvicorn
import os

app = FastAPI(title="SOP Chatbot AI - Professional Demo")

# Izinkan CORS agar frontend bisa memanggil API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class QuestionRequest(BaseModel):
    question: str

# 1. Health & Info
@app.get("/health")
def health():
    return {"status": "ready", "engine": "FastAPI + FAISS + Ollama"}

@app.get("/db-check")
def db_check():
    """Mengecek status koneksi ke database MySQL"""
    from tag_query import tag_tool
    try:
        conn = tag_tool.get_conn()
        conn.close()
        return {
            "status": "Connected", 
            "database": settings.DB_NAME, 
            "host": settings.DB_HOST,
            "message": "Koneksi MySQL Berhasil!"
        }
    except Exception as e:
        return {
            "status": "Disconnected", 
            "error": str(e),
            "tip": "Pastikan XAMPP/MySQL running dan data dummy sudah di-setup."
        }

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    """Mencegah error 404 favicon di browser"""
    return JSONResponse(status_code=204, content={})

@app.get("/.well-known/appspecific/com.chrome.devtools.json", include_in_schema=False)
def devtools_check():
    """Mencegah error 404 devtools di browser"""
    return JSONResponse(status_code=204, content={})

# 2. Ingest API
@app.post("/ingest")
def ingest():
    return run_ingestion()

# 3. Query API
@app.post("/query")
def query_post(request: QuestionRequest):
    return run_query(request.question)

@app.get("/query")
def query_get():
    return JSONResponse(
        status_code=405,
        content={"error": "Method Not Allowed", "message": "Gunakan POST untuk bertanya (via frontend atau PowerShell)."}
    )

# 4. Serve Frontend (Jika folder frontend ada di root project)
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")

@app.get("/", response_class=HTMLResponse)
def root():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>SOP Chatbot Server is Running</h1><p>Frontend folder not found.</p>"

# Serve CSS/JS sebagai static files jika ditaruh di folder frontend
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
