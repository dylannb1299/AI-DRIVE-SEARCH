import os
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.llms import Ollama
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain.document_loaders import PyPDFLoader, TextLoader

MODEL = os.getenv("OLLAMA_MODEL")
VECTOR_PATH = os.getenv("VECTOR_PATH")
STORAGE_PATH = os.getenv("STORAGE_PATH")

embeddings = OllamaEmbeddings(model=MODEL)

def load_file(filepath):
    ext = filepath.split(".")[-1]

    if ext == "pdf":
        loader = PyPDFLoader(filepath)
    elif ext == "txt":
        loader = TextLoader(filepath)
    else:
        raise Exception("Unsupported file type")

    documents = loader.load()

    # tambahkan metadata filename
    for doc in documents:
        doc.metadata["source"] = os.path.basename(filepath)

    return documents


def index_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(documents)

    if os.path.exists(VECTOR_PATH):
        vectorstore = FAISS.load_local(VECTOR_PATH, embeddings)
        vectorstore.add_documents(chunks)
    else:
        vectorstore = FAISS.from_documents(chunks, embeddings)

    vectorstore.save_local(VECTOR_PATH)


def search(query):
    vectorstore = FAISS.load_local(VECTOR_PATH, embeddings)
    docs = vectorstore.similarity_search(query, k=4)

    context = ""
    sources = []

    for d in docs:
        context += d.page_content + "\n\n"
        sources.append({
            "file": d.metadata.get("source"),
            "page": d.metadata.get("page", "N/A")
        })

    llm = Ollama(model=MODEL)

    prompt = f"""
    Answer the question based only on the context below.
    If unsure, say you don't know.

    Context:
    {context}

    Question:
    {query}
    """

    answer = llm.invoke(prompt)

    return {
        "answer": answer,
        "sources": sources
    }