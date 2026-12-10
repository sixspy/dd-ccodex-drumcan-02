import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DRUMCAN_DB", str(tmp_path / "drumcan.sqlite"))
    from drumcan.main import create_app

    return TestClient(create_app())


@pytest.fixture()
def token(client):
    response = client.post("/api/session/login", json={"username": "can01", "password": "can01"})
    assert response.status_code == 200
    return response.json()["token"]


@pytest.fixture()
def auth(token):
    return {"Authorization": f"Bearer {token}"}
