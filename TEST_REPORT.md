# TEST_REPORT.md

## Executed test suite

### Backend

Command: `cd backend && python -m pytest -q tests`

Result: **6 passed**, 4 deprecation warnings, 0 failures.

| Test case | Result |
|---|---|
| `/health` returns healthy status | Pass |
| `/` returns API metadata | Pass |
| Upload rejects text file/extension | Pass |
| Upload accepts small WAV payload | Pass |
| Chat rejects missing processed transcript | Pass |
| Invalid transcription language returns 422 | Pass |

Additional command: `python -m compileall -q backend` — passed.

Live runtime: FastAPI started on `127.0.0.1:8000`, `/health` returned HTTP 200, and `/openapi.json` registered 23 routes.

### Frontend

Commands:
- `flutter analyze` — no issues found
- `flutter test` — 1 test passed

| Test case | Result |
|---|---|
| LectureScribe app smoke render | Pass |
| Initial file picker label | Pass |

A widget test was replaced because the original counter test had no relation to LectureScribe.

## Known limitations

- No real lecture audio fixture was available for Whisper inference.
- Full transcription/summarization/diarization model execution was not claimed.
- No pyannote credentials or gated model assets were available.
- Browser automation could not complete Chrome debug launch within the session.
