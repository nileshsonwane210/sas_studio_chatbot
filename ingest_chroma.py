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

def load_urls_from_file(path: str) -> list[str]:
    """
    Read URLs from a text file.
    Ignores empty lines and lines starting with '#'.
    """
    urls = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            urls.append(line)
    return urls


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", type=str, help="Path to a PDF file to ingest")
    parser.add_argument(
    "--url-file",
    type=str,
    help="Path to text file containing list of URLs to ingest"
    )
    parser.add_argument("--url", type=str, help="Webpage URL to ingest")
    parser.add_argument("--collection", type=str, default="sas_studio", help="Chroma collection name")
    parser.add_argument("--emb-model", type=str, default="embeddinggemma", help="Ollama embedding model name")
    parser.add_argument("--test-folder", type=str, help="Path to Playwright/Pytest automation project folder"
)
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
            metadatas.append({"source": args.pdf, "chunk": i, "type": "pdf"})
            ids.append(str(uuid.uuid4()))
    urls_to_process = []

    if args.url:
        urls_to_process.append(args.url)

    if args.url_file:
        print(f"Loading URLs from file: {args.url_file}")
        urls_to_process.extend(load_urls_from_file(args.url_file))

    for url in urls_to_process:
        try:
            print(f"Loading URL: {url}")
            text = load_webpage_text(url)
            chunks = chunk_text(text)

            for i, c in enumerate(chunks):
                all_texts.append(c)
                metadatas.append({
                    "source": url,
                    "chunk": i,
                    "type": "webpage"
                })
                ids.append(str(uuid.uuid4()))

            print(f"Added {len(chunks)} chunks")

        except Exception as e:
            safe_error = str(e).encode("ascii", "ignore").decode()
            print(f"[WARN] Failed to process URL {url}: {safe_error}")

    # -------- Test Automation Script Ingestion --------
    from embed_utils_chroma import load_python_scripts, chunk_code
    
    if args.test_folder:
        print(f"\nIngesting Python automation scripts from: {args.test_folder}")

        scripts = load_python_scripts(args.test_folder)

        for path, code_text in scripts:
            print(f"  Loading script: {path}")

            code_chunks = chunk_code(code_text)

            for i, chunk in enumerate(code_chunks):
                all_texts.append(chunk)

                metadatas.append({
                    "source": path,
                    "chunk": i,
                    "type": "test_script",
                    "framework": "playwright",
                    "language": "python"
                })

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


# python .\ingest_chroma.py --url-file .\data\url_list.txt