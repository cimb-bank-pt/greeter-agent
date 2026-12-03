from fastapi.testclient import TestClient

from app import fast_api_app

client = TestClient(fast_api_app.app)


def test_health_reports_revision(monkeypatch):
    monkeypatch.setenv("K_REVISION", "aix-agent-greeter-r1a2b3c4d")
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["revision"] == "aix-agent-greeter-r1a2b3c4d"
    assert body["version"] == "1.2.1"


def test_chat_success(monkeypatch):
    async def fake_greet(session_id, message, user_id):
        return "Bonjour !"

    monkeypatch.setattr(fast_api_app, "greet", fake_greet)
    body = client.post("/v1/chat", json={"session_id": "abc", "message": "Salut"}).json()
    assert body == {"session_id": "abc", "response": "Bonjour !", "status": "success"}


def test_chat_rejects_bad_session_id():
    response = client.post("/v1/chat", json={"session_id": "../x", "message": "hi"})
    assert response.status_code == 422


def test_chat_error_hides_details(monkeypatch):
    async def boom(session_id, message, user_id):
        raise RuntimeError("secret internal detail")

    monkeypatch.setattr(fast_api_app, "greet", boom)
    response = client.post("/v1/chat", json={"session_id": "abc", "message": "hi"})
    assert response.status_code == 502
    assert "secret" not in response.text
    assert response.json()["status"] == "error"


def test_chat_empty_reply_is_error(monkeypatch):
    async def silent(session_id, message, user_id):
        return ""

    monkeypatch.setattr(fast_api_app, "greet", silent)
    response = client.post("/v1/chat", json={"session_id": "abc", "message": "hi"})
    assert response.status_code == 502
    assert response.json()["status"] == "error"
