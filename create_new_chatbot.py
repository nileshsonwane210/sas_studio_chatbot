import os
import shutil
import argparse
import subprocess


# -----------------------------
# Helper Functions
# -----------------------------

def safe_copy_project(template_path, new_project_path):
    """
    Copy full chatbot template folder into new project folder.
    """
    if os.path.exists(new_project_path):
        raise Exception(f"Target folder already exists: {new_project_path}")

    print(f"Copying template project...")
    shutil.copytree(template_path, new_project_path)
    print("Project copied successfully.")
    os.chdir(new_project_path)
    print(f"Changed working directory to: {os.getcwd()}")


def reset_data_folder(project_path, user_data_path):
    """
    Empty the data folder in new chatbot and copy user-provided data.
    """
    data_dir = os.path.join(project_path, "data")

    print("Resetting data directory...")

    # Remove old data folder completely
    if os.path.exists(data_dir):
        shutil.rmtree(data_dir)

    # Create fresh data folder
    os.makedirs(data_dir)

    print(f"Copying user data from: {user_data_path}")
    shutil.copytree(user_data_path, data_dir, dirs_exist_ok=True)

    print("Data folder replaced successfully.")


def update_api_collection_names(project_path, product_key):
    """
    Update collection names in api_chroma.py
    """
    api_file = os.path.join(project_path, "api_chroma.py")

    with open(api_file, "r", encoding="utf-8") as f:
        text = f.read()

    # Replace hardcoded collection names
    text = text.replace('DOC_COLLECTION = "sas_studio"',
                        f'DOC_COLLECTION = "{product_key}"')

    text = text.replace('TEST_COLLECTION = "sas_studio_tests"',
                        f'TEST_COLLECTION = "{product_key}_tests"')

    with open(api_file, "w", encoding="utf-8") as f:
        f.write(text)

    print("Updated Chroma collection names.")


def update_ui_title(project_path, product_name):
    """
    Update chatbot title in frontend/index.html
    """
    index_file = os.path.join(project_path, "frontend", "index.html")

    if not os.path.exists(index_file):
        print("index.html not found, skipping UI title update.")
        return

    with open(index_file, "r", encoding="utf-8") as f:
        html = f.read()

    print("DEBUG header snippet present?:",
      "SAS Studio - AI Assistant Chatbot" in html)
    print("\nDEBUG sample html:")
    print(html[:500])
    html = html.replace("SAS Studio Chatbot", f"{product_name} Chatbot")
    html = html.replace("SAS Studio - AI Assistant Chatbot", f"{product_name} - AI Assistant Chatbot")
    print("\nDEBUG sample html after update:")
    print(html[:500])
    with open(index_file, "w", encoding="utf-8") as f:
        f.write(html)
    
    print("Updated UI title.")


def run_ingestion(project_path, product_key):
    """
    Run ingestion automatically for PDFs and URLs inside new data folder.
    """
    data_dir = os.path.join(project_path, "data")

    pdf_files = [f for f in os.listdir(data_dir) if f.endswith(".pdf")]
    url_file = os.path.join(data_dir, "url_list.txt")

    collection_docs = product_key

    print("\nRunning ingestion pipeline...")

    # Ingest PDFs
    for pdf in pdf_files:
        pdf_path = os.path.join(data_dir, pdf)
        print(f"Ingesting PDF: {pdf_path}")

        subprocess.run([
            "python", "ingest_chroma.py",
            "--pdf", pdf_path,
            "--collection", collection_docs
        ], cwd=project_path)

    # Ingest URLs if file exists
    if os.path.exists(url_file):
        print(f"Ingesting URLs from: {url_file}")

        subprocess.run([
            "python", "ingest_chroma.py",
            "--url-file", url_file,
            "--collection", collection_docs
        ], cwd=project_path)

    print("\nIngestion complete. Chroma DB persisted.")

def run_test_ingestion(project_path, product_key):
    """
    Ingest automation test scripts into TEST_COLLECTION
    using existing --test-folder option.
    """
    print("\nChecking for test automation folder to ingest...")
    test_folder = os.path.join(project_path, "data", "web-report-studio-pune")
    print("DEBUG project_path:", project_path)
    print("DEBUG test_folder:", test_folder)
    print("DEBUG exists?:", os.path.exists(test_folder))

    if not os.path.exists(test_folder):
        print("\nNo test automation folder found {test_folder}. Skipping test ingestion.")
        return

    test_collection = f"{product_key}_tests"

    print("\n===============================")
    print("Ingesting Test Automation Project")
    print("===============================")

    print(f"Test Folder: {test_folder}")
    print(f"Target Collection: {test_collection}")

    subprocess.run([
        "python", "ingest_chroma.py",
        "--collection", test_collection,
        "--test-folder", test_folder
    ], cwd=project_path)

    print("Test automation ingestion complete.")


# -----------------------------
# Main Script
# -----------------------------

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--product-name", required=True,
                        help="Display name of product chatbot")

    parser.add_argument("--product-key", required=True,
                        help="Short key for collections (example: webreport)")

    parser.add_argument("--user-data", required=True,
                        help="Path where user PDFs + url_list.txt exist")

    args = parser.parse_args()

    template_path = r"C:\workspace\sas_studio_chatbot_bak0129" #os.getcwd()

    new_project_path = os.path.join(
        r"C:\workspace",
        f"{args.product_key}_chatbot"
    )

    print("\n===============================")
    print("CHATBOT FACTORY PIPELINE START")
    print("===============================")

    print(f"Template: {template_path}")
    print(f"New chatbot: {new_project_path}")

    # Step 1: Copy full template
    safe_copy_project(template_path, new_project_path)

    # Step 2: Install dependencies
    install_requirements(new_project_path)

    # Step 3: Replace data folder
    reset_data_folder(new_project_path, args.user_data)

    # Step 4: Update collection names
    update_api_collection_names(new_project_path, args.product_key)

    # Step 5: Update UI title
    update_ui_title(new_project_path, args.product_name)

    # Step 6: Run ingestion
    run_ingestion(new_project_path, args.product_key)

    # Step 6: Ingest automation scripts
    run_test_ingestion(new_project_path, args.product_key)

    print("\n===============================")
    print("NEW CHATBOT READY!")
    print("===============================")

    print(f"Folder created: {new_project_path}")
    print("To start chatbot:")
    print(f"cd {new_project_path}")
    print("uvicorn api_chroma:app --reload --port 8000")

def install_requirements(project_path):
    """
    Create a local .venv using conda (Python 3.11),
    install NumPy via conda, and remaining deps via pip.
    """

    venv_path = os.path.join(project_path, ".venv")
    req_file = os.path.join(project_path, "requirements.txt")

    conda_home = os.environ.get(
        "CONDA_HOME", r"C:\ProgramData\miniconda3"
    )
    conda_activate = os.path.join(conda_home, "Scripts", "activate.bat")

    if not os.path.exists(conda_activate):
        raise RuntimeError("Conda activate.bat not found")

    print("\nCreating .venv with Python 3.11 using conda...")

    subprocess.run(
        f'conda create -y -p "{venv_path}" python=3.11',
        shell=True,
        check=True
    )

    print("Activating .venv and installing NumPy via conda...")

    subprocess.run(
        f'''
        call "{conda_activate}" "{venv_path}" ^
        && python --version ^
        && conda install -y numpy=1.26
        ''',
        shell=True,
        check=True
    )

    print("Installing remaining Python requirements via pip...")

    subprocess.run(
        f'''
        call "{conda_activate}" "{venv_path}" ^
        && python -m pip install --upgrade pip ^
        && pip install -r "{req_file}" --no-deps
        ''',
        shell=True,
        check=True,
        cwd=project_path
    )

    print("\nRequirements installed successfully inside .venv")


if __name__ == "__main__":
    main()
