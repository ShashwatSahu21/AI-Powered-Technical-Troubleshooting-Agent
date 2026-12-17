"""Minimal client for any OpenAI-compatible chat API (OpenAI, Groq, Gemini, Ollama)."""
import json
import os
import re

import httpx

SECRET = re.compile(
    r"(?i)(bearer\s+|(?:api[_-]?key|token|password|secret)[\"']?\s*[:=]\s*[\"']?)[^\s\"',&]+")


def redact(text: str) -> str:
    text = re.sub(r"(?i)bearer\s+[\w.\-]+", "Bearer [REDACTED]", text or "")
    text = SECRET.sub(lambda m: m.group(1) + "[REDACTED]", text)
    return re.sub(r"(://[^:/\s]+:)[^@\s]+@", r"\1[REDACTED]@", text)


def enabled() -> bool:
    return bool(os.getenv("LLM_API_KEY"))


def complete_json(system: str, user: str) -> dict:
    """Return the model's reply parsed as a JSON object. Raises on any failure."""
    base = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    response = httpx.post(
        f"{base}/chat/completions",
        headers={"Authorization": f"Bearer {os.environ['LLM_API_KEY']}"},
        json={"model": os.getenv("LLM_MODEL", "gpt-4o-mini"), "temperature": 0.1,
              "messages": [{"role": "system", "content": system},
                           {"role": "user", "content": redact(user)}]},
        timeout=60)
    response.raise_for_status()
    text = response.json()["choices"][0]["message"]["content"]
    data = json.loads(text[text.index("{"): text.rindex("}") + 1])
    if not isinstance(data, dict):
        raise ValueError("model did not return a JSON object")
    return data
