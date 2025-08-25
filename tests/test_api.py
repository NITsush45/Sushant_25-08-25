from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_trigger_report():
    response = client.post("/trigger_report")
    assert response.status_code == 200
    assert "report_id" in response.json()

def test_get_report():
    # First trigger a report
    response = client.post("/trigger_report")
    report_id = response.json()["report_id"]
    
    # Then try to get it
    response = client.get(f"/get_report/{report_id}")
    assert response.status_code in [200, 202]  # 200 if complete, 202 if running