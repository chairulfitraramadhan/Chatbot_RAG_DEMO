import os
import pandas as pd
from pypdf import PdfReader
from docx import Document as DocxDocument
from config import settings

def read_pdf(path):
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted: text += extracted + "\n"
    return text

def read_docx(path):
    doc = DocxDocument(path)
    return "\n".join([p.text for p in doc.paragraphs])

def read_excel(path):
    df = pd.read_excel(path)
    return df.to_string(index=False)

def load_sop_documents():
    """Membaca semua file SOP secara rekursif dari folder rahasia"""
    indexed_data = []
    skipped_files = []
    
    print(f"Scanning folder: {settings.SOP_FOLDER}")
    
    if not os.path.exists(settings.SOP_FOLDER):
        print(f"ERROR: Folder {settings.SOP_FOLDER} tidak ditemukan!")
        return [], []

    for root, dirs, files in os.walk(settings.SOP_FOLDER):
        for file in files:
            file_path = os.path.join(root, file)
            ext = os.path.splitext(file)[1].lower()
            
            try:
                content = ""
                # Penanganan format modern
                if ext == ".pdf": 
                    content = read_pdf(file_path)
                elif ext == ".docx": 
                    content = read_docx(file_path)
                elif ext in [".xlsx", ".xls"]: 
                    content = read_excel(file_path)
                elif ext == ".txt":
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                
                # Penanganan format legacy .doc (Binary)
                elif ext == ".doc":
                    skipped_files.append({
                        "file": file,
                        "reason": "Format .doc (Legacy) tidak didukung. Mohon konversi ke .docx di MS Word."
                    })
                    continue
                else:
                    skipped_files.append({
                        "file": file,
                        "reason": f"Format {ext} tidak didukung oleh sistem POC."
                    })
                    continue

                if content.strip():
                    indexed_data.append({"content": content, "source": file})
                else:
                    skipped_files.append({"file": file, "reason": "File kosong atau tidak ada teks yang bisa diekstrak."})
                    
            except Exception as e:
                skipped_files.append({"file": file, "reason": f"Error Error: {str(e)}"})
                
    return indexed_data, skipped_files

def chunk_text(text, size=1000, overlap=150):
    chunks = []
    for i in range(0, len(text), size - overlap):
        chunks.append(text[i:i + size])
    return chunks
