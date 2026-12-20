"""FastAPI service for AccessDesk: question -> intent -> answer -> routed team.

The same UI in `docs/` also runs on static hosting (GitHub Pages) with the
browser router; this API is for integrations (chat widgets, forms, voice).
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.router import RouteResult, route_question

DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"

app = FastAPI(
    title="AccessDesk",
    description="AccessDesk: assignment briefs made clear, and access questions answered in plain language.",
    version="0.2.0",
)


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500, examples=["Is there step-free access to ML1?"])
    plain_language: bool = False


class AskResponse(BaseModel):
    question: str
    intent: str
    label: str
    confidence: float
    answer: str
    route_to: str
    matched_keywords: list[str]


def _to_response(question: str, result: RouteResult, plain: bool) -> AskResponse:
    return AskResponse(
        question=question,
        intent=result.intent,
        label=result.label,
        confidence=result.confidence,
        answer=result.plain if plain else result.answer,
        route_to=result.route_to,
        matched_keywords=list(result.matched_keywords),
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/ask", response_model=AskResponse)
def ask(body: AskRequest) -> AskResponse:
    return _to_response(body.question, route_question(body.question), body.plain_language)


app.mount("/", StaticFiles(directory=DOCS_DIR, html=True), name="site")
