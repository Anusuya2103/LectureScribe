# PROJECT_AUDIT.md

## Audit status

This audit was performed against the repository at `main` before implementation. Findings were not accepted as working features unless verified by code or execution.

## Current architecture

- A FastAPI backend exposes upload, transcription, summarization, processing, export, and advanced-feature endpoints.
- The backend uses a monolithic `app/main.py` with route functions plus service classes in `app/services`.
- SQLAlchemy/SQLite stores lecture metadata and processing entities.
- OpenAI Whisper is used for transcription, optional pyannote for diarization, Hugging Face transformers for summarization/questions, and file-based export services.
- A Flutter application provides the browser/mobile/desktop UI and Provider-based state.
- A separate `space/app.py` is a Gradio prototype with imports that do not match the current backend implementation.

## Technology stack

| Area | Technology | Observed use |
|---|---|---|
| Backend | Python, FastAPI, Uvicorn | API server |
| Data | SQLite, SQLAlchemy | Metadata, jobs, questions |
| AI/ML | Whisper, PyTorch, Transformers, pyannote | Speech and text processing |
| Translation/RAG | Google Translation/RAG dependencies | Partial/placeholder implementations |
| Exports | python-docx, FPDF/reportlab | PDF and DOCX export |
| Frontend | Flutter, Dart, Provider | Cross-platform UI |
| Networking | HTTP package/file_picker | API and file selection |
| Deployment | Render blueprint | Backend deployment |

## Feature inventory

- Implemented in source: upload, transcription, full pipeline, PDF/DOCX export, SQLite storage, basic UI.
- Partially implemented: summarization, diarization, question generation, topic segmentation, action extraction, analytics, flashcards and MCQs.
- Placeholder: RAG chat explicitly returns a fixed placeholder answer.
- Not mounted: `backend/app/routes/advanced_features.py` appears to contain alternate advanced routes but is not registered by `main.py`.
- Deployment/UI: Flutter web is not included in a production build; backend static mounting references Flutter source rather than a built web artifact.

## Problems and severity

| Severity | Finding | Evidence |
|---|---|---|
| Critical | Unbounded and extension-agnostic upload processing | Upload reads the entire file and checks MIME only; it can exceed configured limits and is not streamed safely. |
| Critical | Unsafe external path use and file download filename handling | API callers can submit arbitrary server paths and export downloads accept raw filenames. |
| Critical | High startup/model side effects | Pipeline/libraries may import heavy ML dependencies and services can fail without complete optional packages. |
| High | Placeholder RAG chat and misleading chat UI | `/api/chat` returns hard-coded text instead of transcript-grounded output. |
| High | CORS allows every origin with credentials | This is insecure for a deployed service. |
| High | Missing or incorrect dependency declarations | Imports `whisper`, `deep_translator`, `gradio`, and export/runtime libraries are absent or inconsistent in requirements. |
| High | Placeholder MCQ and heuristic-only advanced features | Generic distractors and fixed analytics do not represent genuine model features. |
| High | Database relationships and constraints are incomplete | Child tables store foreign-key integer values without declared ForeignKey/relationships/cascade constraints. |
| High | Monolithic API implementation | Most endpoints are in `main.py`; duplicated cache/process/export logic reduces maintainability. |
| Medium | Dependency duplication and bloated deployment requirements | Duplicate `torch`/`transformers` entries and unused Google/RAG packages increase install size. |
| Medium | Error leakage and logs expose exceptions | Internal exception strings are returned to clients and Hugging Face token prefix is printed. |
| Medium | Debug and root scripts contain machine-specific paths | `test_diarization.py` uses an absolute Windows path and `test_api.py` assumes a missing `sample.mp3`. |
| Medium | Broken/incomplete Flutter test | Default counter test does not match the actual application. |
| Medium | API contract mismatch | Provider/UI has methods that call endpoint/response shapes not consistently represented in main routes/models. |
| Medium | Frontend is not responsive or professionally structured | Fixed UI and mixed navigation/results architecture need polishing. |
| Medium | No environment example or deployment secret documentation | There is no `.env.example`; README includes inaccurate setup details. |
| Medium | SQLite database hard-coded relative path | Execution directory changes database location and is unsuitable for deployment. |
| Low | Inaccurate README and corrupted appended text | README contains inaccurate structure/license claims and UTF-16-like repeated text. |
| Low | Obsolete/untracked duplicate implementation | `space/app.py` and alternate route/service modules are not integrated or verified. |

## Implementation plan

1. Add environment and CORS configuration; remove secret diagnostics and wildcard CORS from production behavior.
2. Add strict request validation, upload size limits, MIME/extension checks, safe paths and safe download filenames.
3. Replace placeholder chat with an extractive, transcript-grounded answer.
4. Improve database schema with foreign keys and indexes while preserving existing SQLite data compatibility.
5. Add an API health response and a consistent JSON error handler.
6. Repair the Flutter test and make API URL configurable with `--dart-define`.
7. Improve frontend theme/layout/accessibility and add loading/error/empty states.
8. Remove verified obsolete root scripts and broken alternate prototype files.
9. Pin core dependencies without installing optional ML packages implicitly; document optional model setup.
10. Add backend unit/integration tests for health, validation, upload, chat and repository operations.
11. Replace README and add report/demo documentation matched to actual execution.

## Completed changes

- Added secure environment configuration and `.env.example`.
- Removed secret diagnostics and restricted CORS.
- Added extension, MIME and size validation to uploads.
- Added safe export filename/download validation.
- Replaced placeholder chat with an extractive transcript-grounded response.
- Added Pydantic constraints and language validation.
- Added SQLAlchemy foreign keys for child lecture records.
- Modernized SQLite declarative base usage.
- Replaced the broken counter widget test.
- Added Flutter API build-time configuration and removed missing asset configuration.
- Added backend API tests and a live backend startup check.
- Removed obsolete machine-specific test scripts and broken Gradio prototype.
- Replaced the inaccurate README.

## Remaining limitations

- Full Whisper/Transformers model inference was not executed without a real lecture audio fixture.
- Real pyannote credentials and gated model assets were not available.
- Browser debug launch did not complete within the session; static/widget verification was used instead.
- A genuine demo recording was not produced because no recording/narration tool was available in the browser session.
