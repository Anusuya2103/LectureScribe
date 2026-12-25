from io import BytesIO
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["version"] == "1.1.0"


def test_upload_rejects_wrong_extension():
    response = client.post(
        "/api/upload",
        files={"file": ("notes.txt", BytesIO(b"not audio"), "text/plain")},
    )
    assert response.status_code == 400


def test_upload_accepts_small_wav():
    response = client.post(
        "/api/upload",
        files={"file": ("test.wav", BytesIO(b"RIFF"), "audio/wav")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["file_id"]
    assert body["size"] == 4


def test_chat_requires_processed_transcript():
    response = client.post(
        "/api/chat",
        params={"transcript_id": "missing", "question": "What is calculus?"},
    )
    assert response.status_code == 404


def test_invalid_language_is_rejected():
    response = client.post(
        "/api/transcribe",
        json={"file_path": "missing.wav", "language": "fr"},
    )
    assert response.status_code == 422
