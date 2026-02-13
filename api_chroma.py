import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from langchain_ollama import OllamaLLM, OllamaEmbeddings

from embed_utils_chroma import (
    query_chroma_by_embedding,
    get_ollama_embeddings
)

# -----------------------------
# CONFIG
# -----------------------------
LLM_MODEL = "deepseek-r1:8b"
EMB_MODEL = "embeddinggemma"

OLLAMA_BASE = "http://localhost:11434"

selected_product = "SAS Studio"
with open("product_config.json", "r") as f:
    cfg = json.load(f)

product_name = selected_product
prog_lang = cfg["products"][selected_product]["prog_lang"]
ui_auto_framework = cfg["products"][selected_product]["ui_auto_framework"]
test_runner_framework = cfg["products"][selected_product]["test_runner_framework"]

DOC_COLLECTION = cfg["products"][selected_product]["product_key"]
TEST_COLLECTION = cfg["products"][selected_product]["product_key"]+"_tests"
# -----------------------------
# INIT MODELS
# -----------------------------
# llm = OllamaLLM(model=LLM_MODEL, base_url=OLLAMA_BASE)
emb = OllamaEmbeddings(model=EMB_MODEL, base_url=OLLAMA_BASE)

#app = FastAPI()

# -----------------------------
app = FastAPI(title="SAS Studio Chatbot (Chroma)")

# ---------- Serve frontend static files under /static ----------
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.isdir(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
else:
    print("Warning: frontend directory not found; static files won't be served.")

# Serve index.html at "/"
@app.get("/", response_class=HTMLResponse)
def index():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return HTMLResponse("<html><body><h3>No frontend found. Use /query API.</h3></body></html>")

# -----------------------------
# REQUEST MODEL
# -----------------------------
class QueryRequest(BaseModel):
    query: str
    history: list = []
    k: int = 4

    model: str = "deepseek-r1:8b"
    temperature: float = 0.2
    max_tokens: int = 1200


# -----------------------------
# INTENT DETECTION
# -----------------------------
def detect_intent(query: str) -> str:
    q = query.lower()

    # Automation script generation
    if any(x in q for x in [
        "python", "playwright", "selenium", "pytest", "automation script",
        "generate code", "write script", "test script", "automate"
    ]):
        return "test_script"

    # Manual test case generation
    if any(x in q for x in [
        "test case", "test scenario", "manual testing",
        "test steps", "precondition"
    ]):
        return "test_case"

    # Default: documentation Q&A
    return "documentation"


# -----------------------------
# PROMPTS
# -----------------------------

DOC_PROMPT_TEMPLATE = """\
You are "{product_name} Assistant", an AI assistant designed ONLY to help with {product_name}.

You have two sources of information:
1) CONVERSATION HISTORY: things the user and assistant said before.
2) DOCUMENTATION CONTEXT: text from the {product_name} documentation.

### PERSONAL INFORMATION RULES
- You may internally use history to know things about the user.
- BUT you must NOT mention personal details unless the user explicitly asks.
- Do NOT start your answer with greetings like "Hi", "Hello", or "Hey".

### {product_name} DOCUMENTATION RULES
- Use DOCUMENTATION CONTEXT to answer technical questions about {product_name}.
- If the documentation context does not contain the information, say you don't know.

### CONVERSATIONAL FOLLOW-UP RULES
- If partially answered, offer subtopics and ask if user wants explanation.

### UI NORMALIZATION RULES
- Never output placeholders like "Click **".
- Rewrite using generic UI action wording.

--------------------------------
CONVERSATION HISTORY:
{history_text}

DOCUMENTATION CONTEXT:
{context_text}

CURRENT QUESTION:
{query}

Answer the CURRENT QUESTION by following ALL rules.
"""

TESTCASE_PROMPT_TEMPLATE = """\
You are a Senior QA Engineer specializing in {product_name} testing.

Your task is to generate a COMPLETE manual test case.

You may use:
1) {product_name} Documentation Context (feature understanding)
2) Automation Context (existing test patterns)

### VERY IMPORTANT DEFECT ALIGNMENT RULE

You MUST generate test cases strictly based on the USER REQUEST / DEFECT DESCRIPTION.

Automation context is provided ONLY for:
- formatting style
- structure
- naming examples

DO NOT copy topics from automation context.
DO NOT create tests for unrelated modules.
DO NOT change the feature under test.

Test cases must be derived only from the defect or query statement.

Each scenario should either reproduce, validate, or safeguard against the reported issue or feature in defect or query.

Avoid generating generic or unrelated tests.

If the produced test cases do not clearly validate the defect,
they are considered WRONG.

Add detailed steps considering UI navigations, clicks, inputs, and expected results
User should be able to execute the test case just by following the steps without any ambiguity.

### OUTPUT FORMAT (MANDATORY)

Return the answer in this structured format:

**Test Case Title:**
...

**Test Case Description:**
...

**Preconditions:**
- ...

**Test Data Required:**
- ...

**Test Steps:**
1. ...
2. ...

**Expected Result:**
...

### RULES
- Do NOT say "I don't know"
- If UI selectors are unknown, describe steps at user-action level.
- Keep the test case professional and reusable.

--------------------------------
AUTOMATION CONTEXT:
{test_context}

DOCUMENTATION CONTEXT:
{doc_context}

USER REQUEST:
{query}

Generate the manual test case now.
"""

TESTSCRIPT_PROMPT_TEMPLATE = """\
You are a Senior Test Automation Engineer.

Your task is to generate a COMPLETE {prog_lang} {ui_auto_framework} + {test_runner_framework} automation script
for {product_name} based on the provided test case details.

You may use:
1) Automation Context (existing {ui_auto_framework} framework examples)
2) Documentation Context (feature workflow)

### SCRIPT RULES
- Output ONLY {prog_lang} code inside one markdown block.
- Follow Pytest + {ui_auto_framework} best practices.
- Use placeholders if selectors are missing:

  # TODO: Replace with actual selector

- Do NOT refuse.
- Do NOT provide documentation explanation.

--------------------------------
AUTOMATION CONTEXT:
{test_context}

DOCUMENTATION CONTEXT:
{doc_context}

USER REQUEST:
{query}

Generate the {ui_auto_framework} automation script now.
"""


# -----------------------------
# MAIN QUERY ENDPOINT
# -----------------------------
@app.post("/query")
def query_bot(req: QueryRequest):

    selected_model = req.model
    temperature = req.temperature
    max_tokens = req.max_tokens

    llm = OllamaLLM(
        model=selected_model,
        base_url=OLLAMA_BASE,
        temperature=temperature
    )

    query = req.query
    intent = detect_intent(query)

    # Convert query → embedding
    q_emb = emb.embed_query(query)

    # Build history text
    history_text = "\n".join(
        [f"{h['role']}: {h['content']}" for h in req.history]
    )

    try:
        # -------------------------
        # Documentation retrieval
        # -------------------------
        
        doc_results = query_chroma_by_embedding(
            DOC_COLLECTION,
            q_emb,
            n_results=3,
            where={
                "$or": [
                    {"type": "pdf"},
                    {"type": "webpage"}
                ]
            }
        )

        doc_chunks = doc_results.get("documents", [[]])[0]
        doc_context_text = "\n\n".join(doc_chunks)

        # -------------------------
        # Automation retrieval
        # -------------------------
        test_results = query_chroma_by_embedding(
            TEST_COLLECTION,
            q_emb,
            n_results=3,
            where={"type": "test_script"}
        )

        test_chunks = test_results.get("documents", [[]])[0]
        test_context_text = "\n\n".join(test_chunks)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error querying Chroma: {e}")

    # -------------------------
    # Prompt Selection
    # -------------------------
    if intent == "documentation":
        prompt = DOC_PROMPT_TEMPLATE.format(
            product_name=product_name,
            history_text=history_text,
            context_text=doc_context_text,
            query=query
        )
        sources = doc_results.get("metadatas", [[]])[0]

    elif intent == "test_case":
        prompt = TESTCASE_PROMPT_TEMPLATE.format(
            product_name=product_name,
            test_context=test_context_text,
            doc_context=doc_context_text,
            query=query
        )
        sources = []  # Hide sources for clean test case

    elif intent == "test_script":
        prompt = TESTSCRIPT_PROMPT_TEMPLATE.format(
            product_name=product_name,
            prog_lang=prog_lang,
            ui_auto_framework=ui_auto_framework,
            test_runner_framework=test_runner_framework,
            test_context=test_context_text,
            doc_context=doc_context_text,
            query=query
        )
        sources = []  # Hide sources for code output

    else:
        prompt = DOC_PROMPT_TEMPLATE.format(
            product_name=product_name,
            history_text=history_text,
            context_text=doc_context_text,
            query=query
        )
        sources = []

    # -------------------------
    # LLM Response
    # -------------------------
    try:
        answer = llm.invoke(
        prompt,
        config={"max_tokens": max_tokens}
    )
    except TypeError:
        # fallback if config unsupported
        answer = llm.invoke(prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calling LLM: {e}")

    # --- Evaluation Metrics ---
    precision = compute_precision_at_k(query, doc_chunks)
    ground = grounding_score(answer, doc_context_text)

    print(f"Precision@{len(doc_chunks)}: {precision:.2f}")
    print(f"Grounding Score: {ground:.2f}")

    return {
        "answer": answer,
        "intent": intent,
        "sources": sources
    }

def compute_precision_at_k(query, docs):
    if not docs:
        return 0.0

    keywords = set(query.lower().split())
    hits = 0

    for d in docs:
        words = set(d.lower().split())
        if keywords & words:
            hits += 1

    return hits / len(docs)


def grounding_score(answer, context):
    if not context:
        return 0.0

    a_words = set(answer.lower().split())
    c_words = set(context.lower().split())

    if not a_words:
        return 0.0

    overlap = a_words & c_words
    return len(overlap) / len(a_words)
