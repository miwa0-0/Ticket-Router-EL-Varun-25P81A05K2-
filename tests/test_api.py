import pytest
from fastapi.testclient import TestClient

from app.main import app

@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use an isolated temporary SQLite database
    db_path = tmp_path / "test_ticketrouter.db"
    monkeypatch.setenv("TICKETROUTER_DB", str(db_path))

    from app.database import init_db
    init_db()

    # Mock the ML predictor
    class MockPredictor:
        def predict(self, text):
            return {
                "predicted_queue": "Technical Support",
                "confidence": 0.92,
                "top_predictions": [
                    {"queue": "Technical Support", "confidence": 0.92},
                    {"queue": "IT Support", "confidence": 0.08},
                ],
                "model_version": "test-model-v1",
                "inference_latency_ms": 5.0,
            }

    # Replace the real predictor BEFORE FastAPI startup
    monkeypatch.setattr(
        "app.main.TicketPredictor",
        lambda: MockPredictor()
    )

    with TestClient(app) as test_client:
        yield test_client
