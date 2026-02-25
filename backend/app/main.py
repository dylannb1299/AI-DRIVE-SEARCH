from fastapi import FastAPI, UploadFile, File
import os
import shutil
from models import SearchQuery
from rag import load_file, index_documents, search

app = FastAPI()

STORAGE_PATH = os.getenv("STORAGE_PATH")
os.makedirs(STORAGE_PATH, exist_ok=True)

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    filepath = f"{STORAGE_PATH}/{file.filename}"

    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    docs = load_file(filepath)
    index_documents(docs)

    return {"message": "File indexed successfully"}

@app.post("/search")
def search_api(data: SearchQuery):
    result = search(data.query)
    return result