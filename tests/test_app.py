from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from app.app import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_db_ok():
    mock_conn = MagicMock()
    with patch("app.app.psycopg2.connect", return_value=mock_conn):
        with patch.dict("os.environ", {"DATABASE_URL": "postgresql://u:p@db:5432/d"}):
            response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["db"] == "ok"
    assert "message" in data
    mock_conn.close.assert_called_once()


def test_root_db_unavailable_on_connection_error():
    with patch("app.app.psycopg2.connect", side_effect=Exception("connection refused")):
        with patch.dict("os.environ", {"DATABASE_URL": "postgresql://u:p@db:5432/d"}):
            response = client.get("/")
    assert response.status_code == 200
    assert response.json()["db"] == "unavailable"


def test_root_db_unavailable_when_env_missing():
    with patch.dict("os.environ", {}, clear=True):
        response = client.get("/")
    assert response.status_code == 200
    assert response.json()["db"] == "unavailable"
