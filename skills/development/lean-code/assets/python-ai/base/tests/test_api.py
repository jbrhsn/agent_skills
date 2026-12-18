from fastapi.testclient import TestClient


def test_health_reports_ok(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_chat_returns_model_reply(client: TestClient) -> None:
    response = client.post("/chat", json={"message": "hi"})
    assert response.status_code == 200
    assert response.json() == {"reply": "echo: hi"}


def test_chat_rejects_empty_message(client: TestClient) -> None:
    assert client.post("/chat", json={"message": ""}).status_code == 422
