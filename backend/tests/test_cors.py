import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.mark.parametrize("origin", ["http://localhost:5173", "http://127.0.0.1:5173"])
@pytest.mark.parametrize("method,path", [("GET", "/analyses?limit=10&offset=0"), ("POST", "/analyses")])
def test_authenticated_analysis_preflight(origin, method, path):
    response = TestClient(app).options(path, headers={
        "Origin": origin,
        "Access-Control-Request-Method": method,
        "Access-Control-Request-Headers": "authorization",
    })
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin
    assert method in response.headers["access-control-allow-methods"]
    assert "authorization" in response.headers["access-control-allow-headers"].lower()
