from unittest.mock import AsyncMock, patch

import httpx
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
    assert client.post("/api/v1/chat", json={"question": "", "language": "en"}).status_code == 422

def test_chat_demo_mode():
    response = client.post("/api/v1/chat", json={"question": "Explain TCP", "language": "en"})
    assert response.status_code == 200
    assert response.json()["mode"] == "demo"
    assert "TCP" in response.json()["answer"]

def test_chat_nepali_mode():
    response = client.post("/api/v1/chat", json={"question": "OSI तहहरू", "language": "ne"})
    assert response.status_code == 200
    assert "नमस्ते" in response.json()["answer"]

def test_chat_live_provider(monkeypatch):
    import app.main as main
    monkeypatch.setattr(main.settings, "ai_provider", "openai-compatible")
    monkeypatch.setattr(main.settings, "ai_api_key", "test-key")
    monkeypatch.setattr(main.settings, "ai_model", "test-model")
    fake_response = httpx.Response(200, request=httpx.Request("POST", "https://example.test"), json={"choices": [{"message": {"content": "TCP is a reliable transport protocol."}}]})
    class FakeClient:
        def __init__(self, *args, **kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *args): return None
        async def post(self, *args, **kwargs): return fake_response
    monkeypatch.setattr(main.httpx, "AsyncClient", FakeClient)
    response = client.post("/api/v1/chat", json={"question": "Explain TCP", "language": "en"})
    assert response.status_code == 200
    assert response.json()["mode"] == "live"
    assert "reliable" in response.json()["answer"]

def test_chat_provider_quota_error(monkeypatch):
    import app.main as main
    monkeypatch.setattr(main.settings, "ai_provider", "openai-compatible")
    monkeypatch.setattr(main.settings, "ai_api_key", "test-key")
    monkeypatch.setattr(main.settings, "ai_model", "test-model")
    fake_response = httpx.Response(429, request=httpx.Request("POST", "https://example.test"))
    class FakeClient:
        def __init__(self, *args, **kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *args): return None
        async def post(self, *args, **kwargs): return fake_response
    monkeypatch.setattr(main.httpx, "AsyncClient", FakeClient)
    response = client.post("/api/v1/chat", json={"question": "Explain TCP"})
    assert response.status_code == 502
    assert "quota" in response.json()["detail"].lower()


def test_study_tool_demo_mode():
    response = client.post("/api/v1/study/generate", json={"tool": "summary", "material": "TCP is a connection-oriented protocol that provides reliable data delivery.", "language": "en"})
    assert response.status_code == 200
    assert response.json()["mode"] == "demo"
    assert "demo mode" in response.json()["content"].lower()

def test_study_tool_rejects_short_material():
    response = client.post("/api/v1/study/generate", json={"tool": "quiz", "material": "too short"})
    assert response.status_code == 422

def test_study_tool_rejects_unknown_type():
    response = client.post("/api/v1/study/generate", json={"tool": "essay", "material": "This material is long enough to pass the minimum text validation."})
    assert response.status_code == 422
