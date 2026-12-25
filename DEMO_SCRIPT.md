# LectureScribe Demo Recording Plan

## Status

A real MP4 was not recorded because browser debug launch and recording/narration tools were not available to complete the session.

## Scene 1 — Introduction

Show the LectureScribe web interface. Narrate: LectureScribe converts uploaded classroom audio into transcripts and structured study outputs through a FastAPI backend.

## Scene 2 — Upload

Select a genuine WAV or MP3 lecture file. Explain that the backend validates extension, MIME type and file size before saving it.

## Scene 3 — Language selection

Choose English, Tamil or Auto Detect. Explain that Whisper performs transcription and the pipeline can route Tamil audio to the Tamil model.

## Scene 4 — Processing

Start Full Process. Show loading status and wait for the result. Explain that model loading is lazy and requires local model assets/download availability.

## Scene 5 — Transcript and summary

Show timestamped transcript, summary and structured results. Do not report model metrics unless they are measured from the exact sample.

## Scene 6 — Advanced workflows

Demonstrate available action extraction, topics, flashcards, MCQs and analytics. Explain that extractive chat searches transcript sentences rather than presenting generated claims.

## Scene 7 — Export

Create PDF/DOCX/clean export and open the downloaded file.

## Scene 8 — API and error handling

Open `/docs` or `/health`. Demonstrate an unsupported file or missing transcript error.

## Scene 9 — Technical summary

Summarize Flutter, FastAPI, SQLite, Whisper, Transformers and export services. End with current limitations such as model download size and optional credentials.
