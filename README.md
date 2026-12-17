# AI-Powered Technical Troubleshooting Agent
LangGraph workflow: analyse -> retrieve (Qdrant) -> diagnose (LLM) -> validate citations -> report.

## Run
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env                                 # add your LLM_API_KEY
    uvicorn app.main:app --env-file .env --port 8001
Open http://127.0.0.1:8001/docs. The first start downloads the embedding model.

## Use
    POST /analyze    {"error": "...", "code": "...", "logs": "..."}
    POST /documents  {"title": "...", "text": "..."}
    GET  /reports/{report_id}

Add your own `.md` files to `knowledge/`. Qdrant runs in memory unless QDRANT_URL is set.

## Validation
Every quoted piece of evidence must appear in the retrieved source. A failed answer is retried
once, then replaced by the documentation text. This checks the quotes, not whether the reasoning
is correct, so a person still has to verify it. Without an LLM key the app returns documentation only.

## Tests
    python -m pytest -q
