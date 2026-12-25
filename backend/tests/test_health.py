from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_api_info():
    assert client.get("/api/v1").json()["message"] == "SikshaSathi AI API is ready"

def test_chat_rejects_empty_question():
    assert client.post("/api/v1/chat", json={"question":"", "language":"en"}).status_code == 422

def test_chat_demo_mode():
    response = client.post("/api/v1/chat", json={"question":"Explain TCP", "language":"en"})
    assert response.status_code == 200
    assert response.json()["mode"] == "demo"
    assert "TCP" in response.json()["answer"]

def test_chat_nepali_mode():
    response = client.post("/api/v1/chat", json={"question":"OSI तहहरू", "language":"ne"})
    assert response.status_code == 200
    assert "नमस्ते" in response.json()["answer"]
