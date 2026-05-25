from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from .models import AskRequest, AskResponse, SourceFragment, HealthResponse
from .retrieval import TfIdfIndex
from .generator import generate_answer
from .storage import save_dialog, count_dialogs, init_db

BASE_DIR = Path(__file__).resolve().parent.parent
INDEX = TfIdfIndex.from_json(BASE_DIR / "data" / "kpi_faq.json")

app = FastAPI(title="LLM Consultant", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
init_db()

@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE_DIR / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", documents=len(INDEX.fragments))

@app.post("/ask", response_model=AskResponse)
def ask(payload: AskRequest):
    results = INDEX.search(payload.question, payload.top_k)
    answer, mode = generate_answer(payload.question, results, payload.use_llm)
    save_dialog(payload.question, answer, mode)
    sources = [SourceFragment(title=f.title, score=round(score, 4), text=f.text, url=f.url) for score, f in results]
    return AskResponse(answer=answer, sources=sources, mode=mode)

@app.get("/stats")
def stats():
    return {"dialogs": count_dialogs(), "documents": len(INDEX.fragments)}
