"""
embed_utils_chroma.py

Updated for NEW Chroma client API (PersistentClient).

Utilities for:
 - extracting text from PDF / webpage
 - chunking text
 - creating embeddings via Ollama (langchain-ollama)
 - upserting documents into a disk-based Chroma DB
 - querying Chroma by embedding
"""

import os
from typing import List, Dict

from PyPDF2 import PdfReader
import requests
from bs4 import BeautifulSoup

from langchain_text_splitters import CharacterTextSplitter
from langchain_ollama import OllamaEmbeddings  # pip install langchain-ollama

import chromadb

# ----------------------------
# Chroma client (disk-based)
# ----------------------------

# Directory where Chroma will store its persistent DB files
CHROMA_PERSIST_DIR = os.path.join(os.path.dirname(__file__), "chromadb_data")
os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)

# NEW API: use PersistentClient instead of Client(Settings(...))
_chroma_client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)


# ----------------------------
# Text extraction helpers
# ----------------------------

def load_pdf_text(path: str) -> str:
    """Extract text from a PDF file (best-effort)."""
    reader = PdfReader(path)
    pages = []
    for p in reader.pages:
        try:
            pages.append(p.extract_text() or "")
        except Exception:
            pages.append("")
    return "\n".join(pages)


# def load_webpage_text(url: str, timeout: int = 20) -> str:
#     """Fetch webpage and extract main text (simple approach)."""
#     resp = requests.get(url, timeout=timeout)
#     resp.raise_for_status()
#     soup = BeautifulSoup(resp.text, "html.parser")
#     for tag in soup(["script", "style", "noscript"]):
#         tag.decompose()
#     lines = [line.strip() for line in soup.get_text("\n").splitlines() if line.strip()]
#     return "\n".join(lines)
def load_webpage_text(url: str) -> str:
    """
    Load webpage text and enrich it with semantic UI hints
    extracted from HTML attributes like alt, title, aria-label.
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }
    response = requests.get(url, headers=headers, timeout=40)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove noisy tags
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    ui_hints = []

    # -------- Extract UI-related semantic hints --------

    # Images/icons
    for img in soup.find_all("img"):
        alt = img.get("alt")
        title = img.get("title")

        label = alt or title
        if label:
            ui_hints.append(f"UI Icon: {label}")

    # Buttons and clickable elements
    for el in soup.find_all(["button", "a"]):
        aria = el.get("aria-label")
        title = el.get("title")

        label = aria or title
        if label:
            ui_hints.append(f"UI Action: {label}")

    # Deduplicate hints
    ui_hints = list(dict.fromkeys(ui_hints))

    # -------- Extract visible page text --------
    page_text = soup.get_text(separator=" ", strip=True)

    # -------- Combine UI hints + page text --------
    if ui_hints:
        ui_text = "\n".join(ui_hints)
        enriched_text = f"""
The following UI elements are present on this page:
{ui_text}

Main content:
{page_text}
"""
    else:
        enriched_text = page_text

    return enriched_text


# ----------------------------
# Chunking
# ----------------------------

def chunk_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> List[str]:
    """Split long text into overlapping chunks."""
    splitter = CharacterTextSplitter(
        separator="\n",
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    return splitter.split_text(text)


# ----------------------------
# Embeddings (Ollama)
# ----------------------------

def get_ollama_embedder(model_name: str = "embeddinggemma") -> OllamaEmbeddings:
    """Return an OllamaEmbeddings instance."""
    return OllamaEmbeddings(
        model=model_name,
        base_url="http://localhost:11434",
    )


# def get_ollama_embeddings(texts: List[str], model_name: str = "embeddinggemma") -> List[List[float]]:
#     """Compute embeddings for a list of texts."""
#     emb = get_ollama_embedder(model_name=model_name)
#     return emb.embed_documents(texts)

def get_ollama_embeddings(
    texts: List[str],
    model_name: str = "embeddinggemma",
    batch_size: int = 128
):
    emb = get_ollama_embedder(model_name=model_name)
    all_embeddings = []

    total = len(texts)
    num_batches = (total + batch_size - 1) // batch_size

    for batch_idx, i in enumerate(range(0, total, batch_size), start=1):
        batch = texts[i:i+batch_size]
        all_embeddings.extend(emb.embed_documents(batch))

        print(f"Embedded batch {batch_idx}/{num_batches} "
              f"({min(i+batch_size, total)}/{total} texts)")

    return all_embeddings


# ----------------------------
# Chroma helpers
# ----------------------------

def get_or_create_collection(collection_name: str):
    """Return existing Chroma collection or create it."""
    try:
        return _chroma_client.get_collection(name=collection_name)
    except Exception:
        return _chroma_client.create_collection(name=collection_name)


def collection_exists(collection_name: str) -> bool:
    """Return True if collection exists, False otherwise."""
    try:
        _ = _chroma_client.get_collection(name=collection_name)
        return True
    except Exception:
        return False


def upsert_to_chroma(
    collection_name: str,
    texts: List[str],
    metadatas: List[Dict],
    ids: List[str],
    embeddings: List[List[float]],
):
    """
    Upsert documents and embeddings into Chroma (disk-based).
    PersistentClient automatically persists the data.
    """
    coll = get_or_create_collection(collection_name)
    coll.add(
        documents=texts,
        metadatas=metadatas,
        ids=ids,
        embeddings=embeddings,
    )
    # For PersistentClient, no explicit persist() call is needed.
    return coll


def query_chroma_by_embedding(
    collection_name: str,
    query_embedding: List[float],
    n_results: int = 4,
    where=None
):
    """
    Query Chroma collection using an embedding vector.

    Supports optional metadata filtering using `where`.

    Example:
        where={"type": "pdf"}
        where={"$or": [{"type": "pdf"}, {"type": "webpage"}]}
    """

    coll = get_or_create_collection(collection_name)
    print("DEBUG where:", where)
    print("DEBUG where type:", type(where))
    print("DEBUG n_results:", n_results)
    print("DEBUG n_results type:", type(n_results))
    return coll.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where=where,  # ✅ NEW
        include=["documents", "metadatas", "distances"]
    )

import os

# -----------------------------
# CONFIGURATION (EDIT THESE)
# -----------------------------

# Include only code inside these folders (relative names)
INCLUDE_DIRS = {
    "src",          # your main framework code
    "tests",        # test scripts
    "pages",        # page objects
    "utils",        # helper utilities
    "testcases",
    "commonframework"
    "common",
    "base_class_constants",
    "common_page",
    "common_util",
    "update_report"
}

# Exclude unwanted folders completely
EXCLUDE_DIRS = {
    ".venv",
    "venv",
    "site-packages",
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    "dist",
    "build",
    "reports",
    "logs",
}

# Exclude file patterns
EXCLUDE_FILES = {
    "__init__.py",   # optional: usually low value for RAG
}

# Maximum file size (to avoid huge vendor scripts)
MAX_FILE_SIZE_KB = 300


# -----------------------------
# MAIN FUNCTION
# -----------------------------

def load_python_scripts(folder_path: str):
    """
    Loads Python files recursively with include/exclude filtering.
    Returns list of (file_path, file_text).
    """

    scripts = []

    for root, _, files in os.walk(folder_path):

        # Normalize path
        norm_root = root.replace("\\", "/")

        # -----------------------------
        # EXCLUDE RULE (Skip folders)
        # -----------------------------
        if any(excl in norm_root for excl in EXCLUDE_DIRS):
            continue

        # -----------------------------
        # INCLUDE RULE (Optional)
        # Only pick files under src/tests/pages/etc
        # -----------------------------
        if not any(inc in norm_root for inc in INCLUDE_DIRS):
            continue

        for file in files:

            # Only Python files
            if not file.endswith(".py"):
                continue

            # Skip excluded files
            if file in EXCLUDE_FILES:
                continue

            full_path = os.path.join(root, file)

            # Skip very large files
            size_kb = os.path.getsize(full_path) / 1024
            if size_kb > MAX_FILE_SIZE_KB:
                print(f"⏩ Skipping large file: {full_path} ({size_kb:.1f} KB)")
                continue

            try:
                with open(full_path, "r", encoding="utf-8") as f:
                    text = f.read()

                print(f"[OK] Loaded: {full_path}")
                scripts.append((full_path, text))

            except Exception as e:
                print(f"[ERROR] Failed to read {full_path}: {e}")

    return scripts


def chunk_code(text: str, chunk_size=2000):
    """
    Chunk Python code by fixed size.
    Keeps functions intact better than word splitting.
    """
    chunks = []
    for i in range(0, len(text), chunk_size):
        chunks.append(text[i:i+chunk_size])
    return chunks