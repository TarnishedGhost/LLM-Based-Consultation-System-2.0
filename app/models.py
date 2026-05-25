from pydantic import BaseModel, Field
from typing import List, Dict, Any

class AskRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=1000)
    top_k: int = Field(default=4, ge=1, le=8)
    use_llm: bool = True

class SourceFragment(BaseModel):
    title: str
    score: float
    text: str
    url: str | None = None

class AskResponse(BaseModel):
    answer: str
    sources: List[SourceFragment]
    mode: str

class HealthResponse(BaseModel):
    status: str
    documents: int
