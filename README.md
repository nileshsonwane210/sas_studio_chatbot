# SAS Studio Chatbot (RAG) using FAISS + Ollama + FastAPI

This project builds a Retrieval-Augmented Generation (RAG) chatbot for SAS Studio documentation.

### Components:
- **FAISS** → Local vector DB to store embeddings.
- **Ollama** → Local LLM (DeepSeek-R1 8b) + embedding model.
- **FastAPI** → Backend API.
- **HTML/JS** → Chat UI.

---

## Setup

### 1. Install & run Ollama

# python .\ingest_chroma.py --url-file .\data\url_list.txt
# uvicorn api_chroma:app --reload --port 8000