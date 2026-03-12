"""
transcriber.py
──────────────
Core transcription logic using Whisper only.

Note: This transcriber is optimized for spoken speech (conversations,
lectures, interviews, voice recordings). Music and singing are not
supported — background instruments interfere with speech detection.
"""

import re
import logging
import whisper

logger = logging.getLogger(__name__)

# ── Model ─────────────────────────────────────────────────────────────────────
# Swap to "medium" or "large" for better dialect/multilingual accuracy.
MODEL_SIZE = "base"
_whisper_model = None


def get_whisper_model():
    """Load and cache the Whisper model (loaded once at startup)."""
    global _whisper_model
    if _whisper_model is None:
        logger.info("Loading Whisper model: %s", MODEL_SIZE)
        _whisper_model = whisper.load_model(MODEL_SIZE)
    return _whisper_model


# ── Standardization map ───────────────────────────────────────────────────────

STANDARDIZE_MAP = {

    # ── Filipino / Tagalog ────────────────────────────────────────────────────
    "pwemuntakayo":  "pumunta kayo",
    "haneapin":      "hanapin",
    "madounrood":    "ma-download",
    "itaip":         "i-type",
    "tuntuluan":     "tuturuan",
    "diba":          "di ba",
    "yun":           "yun",
    "nung":          "noong",
    "pra":           "para",
    "pag":           "kapag",
    "tas":           "tapos",
    "tsaka":         "at saka",
    "ganun":         "ganoon",
    "ganon":         "ganoon",
    "andito":        "nandito",
    "andyan":        "nandyan",

    # ── English (informal/spoken) ─────────────────────────────────────────────
    "gonna":         "going to",
    "wanna":         "want to",
    "gotta":         "got to",
    "kinda":         "kind of",
    "sorta":         "sort of",
    "dunno":         "don't know",
    "gimme":         "give me",
    "lemme":         "let me",
    "hafta":         "have to",
    "shoulda":       "should have",
    "coulda":        "could have",
    "woulda":        "would have",
    "ain't":         "isn't",
    "y'all":         "you all",
    "cuz":           "because",
    "cos":           "because",
    "tho":           "though",
    "thru":          "through",
    "ok":            "okay",
    "alright":       "all right",

    # ── Spanish (informal) ────────────────────────────────────────────────────
    "q":             "que",
    "xq":            "porque",
    "tb":            "también",
    "tmb":           "también",
    "pq":            "porque",

    # ── Add more entries below as needed ─────────────────────────────────────
}


def standardize_text(text: str, detected_language: str = "") -> str:
    """Standardize phonetic/informal transcription using regex word matching."""
    def replace_match(match):
        word = match.group(0)
        key = re.sub(r"^[^\w]+|[^\w]+$", "", word).lower()
        replacement = STANDARDIZE_MAP.get(key)
        if replacement is None:
            return word
        prefix = re.match(r"^([^\w]*)", word).group(1)
        suffix = re.search(r"([^\w]*)$", word).group(1)
        return prefix + replacement + suffix

    return re.sub(r"[^\s]+", replace_match, text)


# ── Main transcribe function ───────────────────────────────────────────────────

def transcribe_audio(file_path: str) -> tuple[str, str, str]:
    """
    Transcribe a spoken audio or video file.

    Best results with:
      - Clear speech with minimal background noise
      - Conversations, lectures, interviews, voice memos
      - Supported languages: 99 languages auto-detected by Whisper

    Not suitable for:
      - Music or singing (instruments interfere with speech detection)
      - Very noisy environments

    Args:
        file_path: Path to the media file.

    Returns:
        A tuple of (phonetic_text, standardized_text, detected_language).

    Raises:
        RuntimeError: If transcription fails.
    """
    try:
        model = get_whisper_model()

        logger.info("Transcribing: %s", file_path)
        result = model.transcribe(
            file_path,
            task="transcribe",
            condition_on_previous_text=False,
        )

        phonetic_text     = result["text"].strip()
        detected_language = result["language"]

        logger.info("Detected language: %s | Length: %d chars",
                    detected_language, len(phonetic_text))

        standardized = standardize_text(phonetic_text, detected_language)

        return phonetic_text, standardized, detected_language

    except Exception as exc:
        logger.exception("Transcription failed for file: %s", file_path)
        raise RuntimeError(f"Transcription error: {exc}") from exc