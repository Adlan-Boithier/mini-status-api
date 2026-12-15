from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_application():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "A small service that shows the health of the service. It is a simple FastAPI application that responds to GET requests at the root."}

def test_unknown_path():
    response = client.get("/unknown")
    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}

