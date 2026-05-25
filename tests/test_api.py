from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_ask_local():
    response = client.post("/ask", json={"question":"практика", "top_k":2, "use_llm":False})
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "local"
    assert body["sources"]
