def test_liveness_reports_ok(client):
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_reports_database_ok_when_reachable(client):
    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_readiness_returns_503_when_database_unreachable():
    from fastapi.testclient import TestClient

    from app.config import Settings
    from app.main import create_app

    dead_db = Settings(database_url="postgresql+psycopg://nobody:nothing@localhost:1/none")
    with TestClient(create_app(dead_db), raise_server_exceptions=False) as client:
        response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "unavailable", "database": "unreachable"}
