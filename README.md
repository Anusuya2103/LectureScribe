# LectureScribe

LectureScribe is a cross-platform audio processing application that converts classroom lectures into transcripts and structured study outputs. The repository combines a Flutter frontend with a Python FastAPI backend, SQLite persistence, Whisper transcription, optional speaker diarization, text summarization, question generation, analytics, and document export.

## Problem statement

Recording a lecture does not automatically produce searchable notes. LectureScribe is intended to reduce the manual work of transcription and first-pass documentation, while retaining direct links to the uploaded lecture file.

## Key implemented features

- Audio upload with extension, MIME type, and 500 MB size validation
- English, Tamil, and automatic-language transcription through Whisper
- Full and transcription-only processing workflows
- PDF and DOCX export with timestamp options
- Summary export and bilingual export routes
- Action extraction, topic segmentation, flashcards, MCQs, and analytics
- SQLite metadata persistence and processing status records
- Extractive transcript chat grounded in processed lecture text
- Responsive Flutter UI with provider-based state management

## Architecture

```mermaid
flowchart LR
    U[Flutter client] -->|HTTP multipart/JSON| A[FastAPI API]
    A -->|audio metadata| D[(SQLite)]
    A -->|transcription| W[Whisper]
    A -->|summarization/questions| H[Transformers]
    A -->|speaker separation| P[pyannote]
    A -->|PDF/DOCX| E[Export service]
    E --> F[/exports/]
```

## Technology

| Technology | Role |
|---|---|
| FastAPI | Typed HTTP API and OpenAPI documentation |
| SQLite/SQLAlchemy | Lecture metadata and processing records |
| OpenAI Whisper | Local audio transcription |
| Transformers/PyTorch | Summarization and question generation |
| pyannote.audio | Optional speaker diarization |
| python-docx/FPDF/reportlab | Document exports |
| Flutter/Provider | Cross-platform web and native client |

## Application workflow

1. Select an MP3, WAV, M4A, AAC, OGG, FLAC, or AIFF file.
2. Upload the file through `/api/upload`.
3. Choose English, Tamil, or automatic language detection.
4. Run transcription or the full processing pipeline.
5. Inspect transcript, summary, questions, and advanced results in Flutter.
6. Export PDF, clean PDF, DOCX, summary, or translation output.

## API examples

```bash
curl -X GET http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/api/upload \
  -F "file=@lecture.wav"
```

Interactive documentation is available at `http://127.0.0.1:8000/docs`.

Important endpoints include `/api/transcribe`, `/api/process`, `/api/summarize`, `/api/diarize`, `/api/questions`, `/api/actions`, `/api/topics`, `/api/flashcards`, `/api/mcq`, `/api/analytics`, `/api/chat`, and the `/api/export/*` routes.

## Installation

### Backend

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate
python -m pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend

```bash
cd frontend
flutter pub get
flutter run -d chrome
```

For a deployed API:

```bash
flutter run -d chrome --dart-define=API_BASE_URL=https://your-api.example
```

## Configuration

Copy `backend/.env.example` to `backend/.env`. At minimum configure `CORS_ORIGINS` and `DATABASE_URL`. `HUGGINGFACE_TOKEN` is optional and only needed for gated or protected diarization assets.

## Database

SQLAlchemy creates SQLite tables on startup. The default database is `backend/classroom_minutes.db`; set `DATABASE_URL` for another SQLite or SQLAlchemy-supported database. Existing lecture records are preserved because startup uses `create_all` rather than destructive migrations.

## Tests

```bash
cd backend
.venv/Scripts/python -m pytest -q tests
```

```bash
cd frontend
flutter test
flutter analyze
```

## AI/ML methodology

- Whisper performs speech-to-text transcription; model size is selectable through the pipeline.
- The summarizer and question generator load Transformers models lazily to avoid model download at API startup.
- Tamil processing can translate text to English for text processing and return Tamil-oriented output where implemented.
- Advanced features include genuine heuristics and model-backed components, but chat is intentionally extractive rather than an external generative-RAG claim.

No model accuracy or benchmark numbers are claimed without a real evaluated dataset.

## Performance and limitations

- First transcription or model operation requires model download/load time and sufficient RAM/VRAM.
- Large lectures are CPU/GPU dependent; processing time is not independently benchmarked in this repository.
- Speaker diarization requires compatible pyannote assets and, where gated, a valid Hugging Face token.
- The extractive chat is accurate only for text explicitly present in the transcript.
- An end-to-end long-audio model benchmark is not included in the current test suite.

## Screenshots and demo

The repository does not include fabricated screenshots or a pre-recorded demo. Add genuine captures to `docs/screenshots/` after running the application locally.

## License and contributions

No license file was present originally, so ownership and redistribution terms cannot be inferred. Add a LICENSE only after confirming the intended rights. Contributions should preserve existing features, add tests, and avoid committing credentials or model artifacts.
