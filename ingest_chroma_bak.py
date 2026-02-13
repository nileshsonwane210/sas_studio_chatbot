"""
ingest_chroma.py

Usage:
    python ingest_chroma.py --pdf path/to/file.pdf --url https://... --collection sas_studio

This will:
 - extract and chunk text
 - create embeddings with Ollama
 - upsert chunks + metadata + embeddings to Chroma
 - persist Chroma to disk (CHROMA_PERSIST_DIR in embed_utils_chroma.py)
"""

import argparse
import uuid
from embed_utils_chroma import load_pdf_text, load_webpage_text, chunk_text, get_ollama_embeddings, upsert_to_chroma

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", type=str, help="Path to a PDF file to ingest")
    parser.add_argument("--url", type=str, help="Webpage URL to ingest")
    parser.add_argument("--collection", type=str, default="sas_studio", help="Chroma collection name")
    parser.add_argument("--emb-model", type=str, default="embeddinggemma", help="Ollama embedding model name")
    args = parser.parse_args()

    all_texts = []
    metadatas = []
    ids = []

    if args.pdf:
        print(f"Loading PDF: {args.pdf}")
        text = load_pdf_text(args.pdf)
        chunks = chunk_text(text)
        for i, c in enumerate(chunks):
            all_texts.append(c)
            metadatas.append({"source": args.pdf, "chunk": i})
            ids.append(str(uuid.uuid4()))

    if args.url:
        print(f"Loading URL: {args.url}")
        text = load_webpage_text(args.url)
        chunks = chunk_text(text)
        for i, c in enumerate(chunks):
            all_texts.append(c)
            metadatas.append({"source": args.url, "chunk": i})
            ids.append(str(uuid.uuid4()))

    if not all_texts:
        print("No input documents provided. Exiting.")
        return

    print(f"Creating embeddings for {len(all_texts)} chunks (this may take a while)...")
    embeddings = get_ollama_embeddings(all_texts, model_name=args.emb_model)
    print("Upserting into Chroma...")
    upsert_to_chroma(args.collection, all_texts, metadatas, ids, embeddings=embeddings)
    print("Done. Chroma persisted to disk.")


if __name__ == "__main__":
    main()
