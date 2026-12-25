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


def test_study_quiz_returns_validated_questions(monkeypatch):
    import app.main as main
    monkeypatch.setattr(main.settings, "ai_provider", "openai-compatible")
    monkeypatch.setattr(main.settings, "ai_api_key", "test-key")
    monkeypatch.setattr(main.settings, "ai_model", "test-model")
    quiz = {"quiz": [{"question": f"Question {i+1}?", "options": ["A", "B", "C", "D"], "answer": i % 4, "explanation": "Because the source says so."} for i in range(5)]}
    fake_response = httpx.Response(200, request=httpx.Request("POST", "https://example.test"), json={"choices": [{"message": {"content": __import__("json").dumps(quiz)}}]})
    class FakeClient:
        def __init__(self, *args, **kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *args): return None
        async def post(self, *args, **kwargs): return fake_response
    monkeypatch.setattr(main.httpx, "AsyncClient", FakeClient)
    response = client.post("/api/v1/study/generate", json={"tool": "quiz", "material": "This is enough study material to generate questions about a subject.", "count": 5})
    assert response.status_code == 200
    assert len(response.json()["quiz"]) == 5
    assert response.json()["quiz"][0]["answer"] == 0


def test_study_flashcards_returns_structured_cards(monkeypatch):
    import app.main as main
    monkeypatch.setattr(main.settings, "ai_provider", "openai-compatible")
    monkeypatch.setattr(main.settings, "ai_api_key", "test-key")
    monkeypatch.setattr(main.settings, "ai_model", "test-model")
    cards = {"flashcards": [{"front": f"Term {i+1}", "back": f"Definition {i+1}"} for i in range(5)]}
    fake_response = httpx.Response(200, request=httpx.Request("POST", "https://example.test"), json={"choices": [{"message": {"content": __import__("json").dumps(cards)}}]})
    class FakeClient:
        def __init__(self, *args, **kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *args): return None
        async def post(self, *args, **kwargs): return fake_response
    monkeypatch.setattr(main.httpx, "AsyncClient", FakeClient)
    response = client.post("/api/v1/study/generate", json={"tool": "flashcards", "material": "This is enough study material to generate revision flashcards.", "count": 5})
    assert response.status_code == 200
    assert len(response.json()["flashcards"]) == 5
    assert response.json()["flashcards"][0]["front"] == "Term 1"


def test_pdf_library_upload_is_owner_scoped_and_uses_private_dropbox_storage(monkeypatch):
    import app.main as main
    monkeypatch.setattr(main.settings, "dropbox_app_key", "test-app-key")
    monkeypatch.setattr(main.settings, "dropbox_app_secret", "test-app-secret")
    monkeypatch.setattr(main.settings, "dropbox_refresh_token", "test-refresh-token")
    monkeypatch.setattr(main.settings, "dropbox_root_folder", "/sikshasathi-project/student-pdfs")
    main.app.dependency_overrides[main.current_user] = lambda: {"id": "student-123", "email": "student@example.test"}

    class FakeResponse:
        status_code = 200
        def __init__(self, data=None): self.data = data or {}
        def raise_for_status(self): return None
        def json(self): return self.data

    class FakeClient:
        def __init__(self, *args, **kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *args): return None
        async def post(self, url, **kwargs):
            if "oauth2/token" in url:
                return FakeResponse({"access_token": "temporary-test-token"})
            if "files/upload" in url:
                assert kwargs["headers"]["Authorization"] == "Bearer temporary-test-token"
                assert kwargs["content"].startswith(b"%PDF")
                import json
                upload_arg = json.loads(kwargs["headers"]["Dropbox-API-Arg"])
                assert upload_arg["path"].startswith("/sikshasathi-project/student-pdfs/student-123/")
                return FakeResponse({"path_lower": upload_arg["path"], "size": len(kwargs["content"])})
            return FakeResponse({"metadata": {"name": "student-123"}})

    monkeypatch.setattr(main.httpx, "AsyncClient", FakeClient)
    try:
        response = client.post("/api/v1/library/pdfs", files={"file": ("my notes.pdf", b"%PDF-1.4 test", "application/pdf")})
        assert response.status_code == 200
        assert response.json()["stored"] is True
        assert response.json()["provider"] == "dropbox"
        assert response.json()["storage_path"].startswith("/sikshasathi-project/student-pdfs/student-123/")
    finally:
        main.app.dependency_overrides.pop(main.current_user, None)

def test_cors_allows_authenticated_delete_preflight():
    response = client.options("/api/v1/history/conversations/test-id", headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "DELETE"})
    assert response.status_code == 200
    assert "DELETE" in response.headers.get("access-control-allow-methods", "")


def test_pdf_delete_rejects_another_students_path():
    import app.main as main
    main.app.dependency_overrides[main.current_user] = lambda: {"id": "student-123", "email": "student@example.test"}
    try:
        response = client.delete("/api/v1/library/pdfs", params={"path": "another-student/private.pdf"})
        assert response.status_code == 403
    finally:
        main.app.dependency_overrides.pop(main.current_user, None)


def test_pdf_inspection_rejects_non_pdf_payload():
    response = client.post("/api/v1/documents/inspect", files={"file": ("notes.pdf", b"not a PDF document", "application/pdf")})
    assert response.status_code == 415


def test_study_quiz_accepts_up_to_50_questions(monkeypatch):
    import app.main as main
    monkeypatch.setattr(main.settings, "ai_provider", "openai-compatible")
    monkeypatch.setattr(main.settings, "ai_api_key", "test-key")
    monkeypatch.setattr(main.settings, "ai_model", "test-model")
    quiz = {"quiz": [{"question": f"Question {i+1}?", "options": ["A", "B", "C", "D"], "answer": i % 4, "explanation": "Source-based explanation."} for i in range(50)]}
    fake_response = httpx.Response(200, request=httpx.Request("POST", "https://example.test"), json={"choices": [{"message": {"content": __import__("json").dumps(quiz)}}]})
    class FakeClient:
        def __init__(self, *args, **kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *args): return None
        async def post(self, *args, **kwargs): return fake_response
    monkeypatch.setattr(main.httpx, "AsyncClient", FakeClient)
    response = client.post("/api/v1/study/generate", json={"tool": "quiz", "material": "This is enough study material to generate a full set of questions about a subject.", "count": 50})
    assert response.status_code == 200
    assert len(response.json()["quiz"]) == 50


def test_study_quiz_rejects_more_than_50_questions():
    response = client.post("/api/v1/study/generate", json={"tool": "quiz", "material": "This is enough study material to generate a set of questions about a subject.", "count": 51})
    assert response.status_code == 422


def test_study_flashcards_keep_their_15_card_limit():
    response = client.post("/api/v1/study/generate", json={"tool": "flashcards", "material": "This is enough study material to generate revision flashcards.", "count": 30})
    assert response.status_code == 422


def test_chat_rate_limit_returns_429():
    import app.main as main
    main.limiter.reset()
    try:
        responses = [
            client.post("/api/v1/chat", json={"question": "Explain TCP", "language": "en"})
            for _ in range(11)
        ]
        assert all(response.status_code == 200 for response in responses[:10])
        assert responses[10].status_code == 429
        assert "retry-after" in responses[10].headers
    finally:
        main.limiter.reset()



def _make_neon_test_request(token):
    from starlette.requests import Request
    return Request({
        "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
        "method": "GET", "scheme": "http", "path": "/protected",
        "raw_path": b"/protected", "query_string": b"",
        "headers": [(b"authorization", f"Bearer {token}".encode())],
        "client": ("127.0.0.1", 12345), "server": ("testserver", 80),
    })


def _signed_neon_test_token(private_key, issuer, audience):
    import time
    import jwt
    return jwt.encode(
        {"sub": "student-123", "email": "student@example.test",
         "iss": issuer, "aud": audience, "iat": int(time.time()),
         "exp": int(time.time()) + 300},
        private_key, algorithm="EdDSA",
    )


def test_neon_auth_accepts_valid_issuer_and_audience(monkeypatch):
    import app.main as main
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    private_key = Ed25519PrivateKey.generate()
    issuer = "https://example.neon.tech"
    monkeypatch.setattr(main.settings, "neon_auth_jwks_url", issuer + "/neondb/auth/.well-known/jwks.json")
    monkeypatch.setattr(main.settings, "neon_auth_issuer", issuer)
    monkeypatch.setattr(main.settings, "neon_auth_audience", "")
    class SigningKey:
        key = private_key.public_key()
    class FakeJwks:
        def get_signing_key_from_jwt(self, token): return SigningKey()
    monkeypatch.setattr(main, "jwks_client", lambda: FakeJwks())
    token = _signed_neon_test_token(private_key, issuer, issuer)
    user = main.current_user(_make_neon_test_request(token))
    assert user["id"] == "student-123"
    assert user["email"] == "student@example.test"


import pytest


@pytest.mark.parametrize("claim,value", [("iss", "https://attacker.example"), ("aud", "https://attacker.example")])
def test_neon_auth_rejects_wrong_issuer_or_audience(monkeypatch, claim, value):
    import app.main as main
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    private_key = Ed25519PrivateKey.generate()
    issuer = "https://example.neon.tech"
    monkeypatch.setattr(main.settings, "neon_auth_jwks_url", issuer + "/neondb/auth/.well-known/jwks.json")
    monkeypatch.setattr(main.settings, "neon_auth_issuer", issuer)
    monkeypatch.setattr(main.settings, "neon_auth_audience", "")
    class SigningKey:
        key = private_key.public_key()
    class FakeJwks:
        def get_signing_key_from_jwt(self, token): return SigningKey()
    monkeypatch.setattr(main, "jwks_client", lambda: FakeJwks())
    claims = {"iss": issuer, "aud": issuer}
    claims[claim] = value
    token = _signed_neon_test_token(private_key, claims["iss"], claims["aud"])
    with pytest.raises(main.HTTPException) as exc:
        main.current_user(_make_neon_test_request(token))
    assert exc.value.status_code == 401
