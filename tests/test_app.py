import os

os.environ["EMBEDDER"] = "hash"
os.environ.pop("LLM_API_KEY", None)
os.environ.pop("QDRANT_URL", None)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import llm  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_analyze_and_report(client):
    body = client.post("/analyze", json={"error": "ModuleNotFoundError: No module named 'x'"}).json()
    assert body["category"] == "dependency" and body["mode"] == "extractive"
    assert body["validation"]["citations_verified"]
    assert "Debugging steps" in client.get(f"/reports/{body['report_id']}").text
    assert client.post("/analyze", json={}).status_code == 422


def test_added_document_is_retrieved(client):
    client.post("/documents", json={"title": "zorb", "text": "Zorb error: restart the zorb daemon."})
    body = client.post("/analyze", json={"logs": "zorb error zorb daemon"}).json()
    assert body["sources"][0]["title"] == "zorb"


def test_invented_quote_is_rejected(client, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "x")
    monkeypatch.setattr(llm, "complete_json", lambda s, u: {
        "root_cause": "made up", "steps": [], "citations": [{"source": "S1", "quote": "not in any doc"}]})
    body = client.post("/analyze", json={"error": "401 unauthorized"}).json()
    assert body["mode"] == "extractive_fallback" and body["attempts"] == 2
    assert body["root_cause"] != "made up"


def test_valid_llm_answer(client, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "x")
    monkeypatch.setattr(llm, "complete_json", lambda s, u: {
        "root_cause": "expired token", "steps": ["refresh"],
        "citations": [{"source": "S1", "quote": "Refresh the token and retry."}]})
    body = client.post("/analyze", json={"error": "401 unauthorized token expired"}).json()
    assert body["mode"] == "llm" and body["validation"]["citations_verified"]
