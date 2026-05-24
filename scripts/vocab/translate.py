"""Translation helpers for the vocabulary build pipeline."""

from scripts.vocab.core import (
    clean_translation_or_review,
    display_zh,
    google_translate_batch,
    google_translate_one,
    is_suspicious_zh,
    load_manual_meanings,
    offline_translate_chunk,
    split_meaning,
    translate_entry,
    translate_meaning,
)
