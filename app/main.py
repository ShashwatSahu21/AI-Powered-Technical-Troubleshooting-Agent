import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, model_validator

from . import agent, llm
from .store import Store

REPORTS = Path(__file__).resolve().parents[1] / "reports"


@asynccontextmanager
async def lifespan(app: FastAPI):
    REPORTS.mkdir(exist_ok=True)
    app.state.store = Store()
    app.state.graph = agent.build(app.state.store)
    yield


app = FastAPI(title="AI-Powered Technical Troubleshooting Agent", lifespan=lifespan)


class Issue(BaseModel):
    error: str = Field("", max_length=5000)
    code: str = Field("", max_length=8000)
    logs: str = Field("", max_length=15000)

    @model_validator(mode="after")
    def not_empty(self):
        if not (self.error.strip() or self.code.strip() or self.logs.strip()):
            raise ValueError("provide error, code or logs")
        return self


class Document(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    text: str = Field(min_length=10, max_length=20000)


def markdown(issue: str, r: dict) -> str:
    lines = ["# Troubleshooting Report", f"Category: {r['category']}  |  Mode: {r['mode']}",
             f"Citations verified: {r['validation']['citations_verified']}", "",
             "## Issue", *("    " + line for line in issue.splitlines()), "",
             "## Probable root cause", r["root_cause"], "", "## Debugging steps"]
    lines += [f"{n}. {s}" for n, s in enumerate(r["steps"], 1)]
    titles = {s["id"]: s["title"] for s in r["sources"]}
    lines += ["", "## Evidence"] + [f"- {titles.get(c['source'])}: \"{c['quote']}\""
                                    for c in r["citations"]]
    return "\n".join(lines + ["", "Verify against your system before applying changes."])


@app.get("/health")
def health():
    return {"status": "ok", "llm_enabled": llm.enabled(), "embedder": app.state.store.embed.kind}


@app.post("/analyze")
def analyze(i: Issue):
    text = llm.redact("\n".join(f"{k.upper()}:\n{v}" for k, v in i.model_dump().items() if v.strip()))
    result = agent.troubleshoot(app.state.graph, text)
    result["report_id"] = uuid.uuid4().hex
    (REPORTS / f"{result['report_id']}.md").write_text(markdown(text, result), encoding="utf-8")
    return result


@app.get("/reports/{report_id}")
def get_report(report_id: uuid.UUID):
    path = REPORTS / f"{report_id.hex}.md"
    if not path.exists():
        raise HTTPException(404, "Not found")
    return FileResponse(path, media_type="text/markdown")


@app.post("/documents", status_code=201)
def add_document(d: Document):
    return {"chunks_added": app.state.store.add(d.title, d.text)}
