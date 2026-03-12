"""
models.py
─────────
Transcript model — same as before with one new optional field:
  detected_language — stores the ISO 639-1 language code Whisper detected
                      (e.g. "en", "tl", "es", "zh").

Run after adding the new field:
    python manage.py makemigrations
    python manage.py migrate
"""

from django.db import models


class Transcript(models.Model):
    file              = models.FileField(upload_to="uploads/")
    transcript_text   = models.TextField(blank=True)        # phonetic / raw
    standardized_text = models.TextField(blank=True)        # cleaned by Claude
    detected_language = models.CharField(max_length=10, blank=True)  # ← new
    created_at        = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        lang = self.detected_language or "unknown"
        return f"Transcript [{lang}] — {self.created_at:%Y-%m-%d %H:%M}"