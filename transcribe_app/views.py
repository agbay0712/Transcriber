"""
views.py
────────
Fits your existing Transcript model and URL structure.

URLs (unchanged):
    path("",        views.upload_file, name="upload"),
    path("result/", views.result_view, name="result"),   ← new, optional
"""

import logging
import os

from django.shortcuts import render, redirect
from django.contrib import messages

from .models import Transcript
from .transcribe import transcribe_audio

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {
    ".mp3", ".mp4", ".wav", ".m4a",
    ".mov", ".aac", ".ogg", ".flac", ".webm",
}

MAX_UPLOAD_BYTES = 25 * 1024 * 1024  # 25 MB


def _validate_file(uploaded_file) -> str | None:
    """Return an error string if the file is invalid, otherwise None."""
    if not uploaded_file:
        return "No file was uploaded."

    ext = os.path.splitext(uploaded_file.name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return (
            f"Unsupported file type '{ext}'. "
            f"Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    if uploaded_file.size > MAX_UPLOAD_BYTES:
        size_mb = uploaded_file.size / (1024 * 1024)
        return f"File too large ({size_mb:.1f} MB). Maximum is 25 MB."

    return None


def upload_file(request):
    """
    GET  – render the upload form.
    POST – validate, transcribe, save to DB, redirect to result.
    """
    if request.method == "GET":
        return render(request, "transcriber/upload.html")

    # ── Validate ──────────────────────────────────────────────────────────────
    uploaded_file = request.FILES.get("file")
    error = _validate_file(uploaded_file)
    if error:
        messages.error(request, error)
        return render(request, "transcriber/upload.html", status=400)

    # ── Save file & transcribe ────────────────────────────────────────────────
    try:
        # Save to DB so Whisper can read from transcript.file.path (same as before)
        transcript = Transcript.objects.create(file=uploaded_file)

        phonetic_text, standardized_text, detected_language = transcribe_audio(
            transcript.file.path
        )

        # Persist results to the model
        transcript.transcript_text   = phonetic_text
        transcript.standardized_text = standardized_text
        transcript.detected_language = detected_language  # add field to model if desired
        transcript.save()

    except Exception as exc:
        logger.exception("Transcription failed: %s", exc)
        messages.error(request, "Transcription failed. Please try a different file.")
        return render(request, "transcriber/upload.html", status=500)

    # ── Post/Redirect/Get — store result in session then redirect ─────────────
    request.session["phonetic_text"]     = phonetic_text
    request.session["standardized_text"] = standardized_text
    request.session["detected_language"] = detected_language

    return redirect("result")


def result_view(request):
    """
    Display the transcription result stored in the session.
    Redirects to upload if session is empty (e.g. direct URL access).
    """
    phonetic_text     = request.session.pop("phonetic_text",     None)
    standardized_text = request.session.pop("standardized_text", None)
    detected_language = request.session.pop("detected_language", None)

    if phonetic_text is None:
        return redirect("upload")

    return render(
        request,
        "transcriber/result.html",
        {
            "phonetic_text":     phonetic_text,
            "standardized_text": standardized_text,
            "detected_language": detected_language,
        },
    )