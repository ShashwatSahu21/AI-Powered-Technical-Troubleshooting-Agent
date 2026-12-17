<div align="center">

# AI-Powered Technical Troubleshooting Agent

**A FastAPI-based diagnostic assistant for analysing application errors, identifying likely failure categories, and retrieving relevant troubleshooting guidance.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Pydantic](https://img.shields.io/badge/Validation-Pydantic-E92063)](https://docs.pydantic.dev/)
[![Tests](https://img.shields.io/badge/Tests-Pytest-0A9EDC?logo=pytest&logoColor=white)](https://docs.pytest.org/)

</div>

---

## Overview

The **AI-Powered Technical Troubleshooting Agent** is a lightweight technical-support backend that helps structure the investigation of common software and application issues.

A developer or support engineer can submit a sanitised error message, log excerpt, or short issue description. The service analyses the supplied text, matches it against a set of diagnostic patterns, retrieves relevant guidance from a small troubleshooting knowledge base, and returns a structured diagnostic report.

The goal is to make first-level investigation more consistent and actionable: instead of receiving an unstructured explanation, the user gets a probable issue category, a possible cause, suggested debugging steps, related documentation, and an explicit reminder to verify the diagnosis against real system evidence.

> **Important implementation note:** This repository is an MVP. Its current diagnostic engine uses deterministic pattern-matching rules and lexical document retrieval. It does **not** currently call an LLM, execute code, inspect live production systems, or independently confirm root causes. The word “AI-Powered” describes the intended assistant use case, not an implemented LLM integration.

## Problem It Addresses

Technical support investigations often begin with scattered error messages and repetitive checks. Common examples include:

- Authentication failures such as HTTP 401 and 403.
- Missing API routes or resources (HTTP 404).
- Rate limiting (HTTP 429).
- Server-side failures (HTTP 5xx).
- Database connectivity problems.
- Missing environment variables or configuration.
- Python import and dependency errors.
- Network and application timeouts.

This project provides a small, reusable API for organising the first diagnostic pass and returning consistent troubleshooting guidance.

## Key Features

- **Structured issue analysis:** accepts a technical issue as text and returns a categorised diagnostic result.
- **Common error-pattern coverage:** recognises authentication, authorisation, routing, rate-limit, server, database, configuration, dependency, and timeout patterns.
- **Probable-cause guidance:** maps recognised patterns to a concise explanation of what may have failed.
- **Actionable debugging steps:** returns a practical checklist for further investigation.
- **Knowledge retrieval:** ranks relevant troubleshooting documents using lightweight lexical term matching.
- **Extensible knowledge base:** supports adding troubleshooting documents through an API endpoint.
- **Human-verification guardrail:** labels each diagnosis as a hypothesis requiring manual validation.
- **Interactive API documentation:** exposes endpoints through FastAPI's Swagger UI.

## How It Works

```text
             User / Support Engineer
                       |
                       v
             POST /analyze
          Sanitised issue or log text
                       |
                       v
              FastAPI + Pydantic
             Request validation
                       |
                       v
             Diagnostic Rule Engine
        Pattern matching against known errors
                       |
             +---------+---------+
             |                   |
             v                   v
       Probable category     Knowledge retrieval
       and likely cause      Lexical relevance match
             |                   |
             +---------+---------+
                       |
                       v
              Structured JSON Report
       Evidence • Cause • Steps • Documents
                       |
                       v
             Manual verification required
```

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Language | Python | Core application and diagnostic logic |
| API framework | FastAPI | REST endpoints and service layer |
| Data validation | Pydantic | Validates incoming requests and document payloads |
| ASGI server | Uvicorn | Runs the FastAPI application locally |
| Diagnostic engine | Python regular expressions | Matches common technical error patterns |
| Knowledge retrieval | Python lexical term matching | Scores and returns relevant troubleshooting documents |
| Testing | Pytest | Automated API behaviour tests |
| API test client | HTTPX | Sends requests to the application during tests |

## API Reference

The service runs locally at `http://127.0.0.1:8000` by default.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Checks whether the service is running |
| `POST` | `/analyze` | Analyses an issue and returns a structured diagnosis |
| `GET` | `/knowledge` | Lists documents currently in the in-memory knowledge base |
| `POST` | `/knowledge` | Adds troubleshooting documents to the knowledge base |

### Example: Analyse an Issue

**Request**

```http
POST /analyze
Content-Type: application/json
```

```json
{
  "issue": "POST /api/orders returned HTTP 401 Unauthorized; token expired"
}
```

**Illustrative response shape**

```json
{
  "category": "HTTP 401",
  "probable_cause": "Authentication failed. The request may be missing a valid credential or the token may have expired.",
  "debugging_steps": [
    "Confirm the Authorization header is present.",
    "Check token expiry, issuer, audience and required scopes.",
    "Refresh credentials securely and retry; never paste secrets into logs."
  ],
  "evidence": "POST /api/orders returned HTTP 401 Unauthorized; token expired",
  "documentation": [
    {
      "title": "HTTP authentication troubleshooting",
      "text": "For 401 responses, inspect Authorization headers, token expiry, issuer, audience and OAuth scopes. Do not expose secrets in logs.",
      "relevance": 0.5
    }
  ],
  "validation": {
    "status": "needs_manual_verification",
    "note": "Treat this diagnosis as a hypothesis. Reproduce the issue and verify each step against system evidence before applying a change."
  }
}
```

The exact retrieved-document scores and result set depend on the supplied issue and current knowledge-base contents.

### Example: Add Knowledge Documents

```http
POST /knowledge
Content-Type: application/json
```

```json
{
  "documents": [
    {
      "title": "Internal API authentication guide",
      "text": "For 401 responses, verify token expiry, issuer, audience, Authorization headers and required scopes."
    }
  ]
}
```

Documents added through this endpoint are held in application memory and are not persisted across server restarts.

## Getting Started

### Prerequisites

- Python 3.10 or later
- pip
- Git

### 1. Clone the repository

```bash
git clone https://github.com/ShashwatSahu21/AI-Powered-Technical-Troubleshooting-Agent.git
cd AI-Powered-Technical-Troubleshooting-Agent
```

### 2. Create and activate a virtual environment

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the API server

```bash
uvicorn app.main:app --reload
```

The service will be available at:

- API base: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### 5. Run the tests

```bash
pytest -q tests_test_api.py
```

## Project Structure

```text
AI-Powered-Technical-Troubleshooting-Agent/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application and API routes
│   └── diagnostics.py       # Diagnostic rules and knowledge retrieval
├── tests_test_api.py        # API tests
├── requirements.txt         # Python dependencies
├── .gitignore
└── README.md
```

## Design Considerations

- **Evidence first:** the submitted issue text is included in the result so an engineer can review the evidence used.
- **Hypotheses, not certainty:** a matched rule indicates a possible cause, not a confirmed root cause.
- **Safe handling of data:** submit sanitised logs only. Remove passwords, API keys, access tokens, personal data, and customer secrets before analysis.
- **Human oversight:** validate suggested steps in the relevant environment before changing configuration or production systems.

## Current Scope and Limitations

| Capability | Current status |
|---|---|
| Common error-pattern analysis | Implemented |
| Structured diagnostic response | Implemented |
| Lexical troubleshooting-document retrieval | Implemented |
| Add/list knowledge documents through API | Implemented; in-memory only |
| Automated API tests | Included |
| LLM-based reasoning | Not implemented |
| Embedding-based semantic search / vector database | Not implemented |
| Live log ingestion or code execution | Not implemented |
| Automatic remediation | Not implemented |
| Persistent knowledge-base storage | Not implemented |

## Potential Enhancements

- Add an LLM reasoning layer that receives the issue, matched evidence, and retrieved documentation as context.
- Introduce embedding-based semantic retrieval and a persistent vector store.
- Add structured parsers for application logs and stack traces.
- Persist knowledge documents and investigation history.
- Add authentication, role-based access control, audit logs, and rate limiting.
- Add an evaluation dataset to measure diagnostic accuracy and retrieval relevance.
- Integrate with ticketing and incident-management workflows.

## Security

- Do not submit production secrets, credentials, access tokens, or unredacted customer information.
- The current knowledge endpoints are intended for local development and are not protected by authentication.
- Review and validate every suggested diagnostic action before applying it to a live system.

## License

Add a license file before distributing or reusing this project under an open-source license.

---

<div align="center">

Built as a technical-support and diagnostic-workflow portfolio project.

</div>
