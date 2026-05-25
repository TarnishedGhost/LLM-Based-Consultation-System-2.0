from pathlib import Path
from app.retrieval import TfIdfIndex, tokenize

def test_tokenize_ukrainian():
    assert "розклад" in tokenize("Де подивитися розклад занять?")

def test_search_returns_schedule_fragment():
    index = TfIdfIndex.from_json(Path(__file__).resolve().parent.parent / "data" / "kpi_faq.json")
    results = index.search("де подивитися розклад занять", top_k=3)
    assert results
    titles = [fragment.title for _, fragment in results]
    assert "Розклад занять" in titles
