"""
Text normalization for SafariGemma.

Each language has specific normalization needs. Rules here are stubs —
real normalization requires linguistic expertise and native speaker review.

Status: Stub — English lowercasing/whitespace only. African language rules are planned.
"""

from __future__ import annotations

import re
import unicodedata


def normalize_whitespace(text: str) -> str:
    """Collapse multiple spaces, strip leading/trailing whitespace."""
    return re.sub(r"\s+", " ", text).strip()


def normalize_unicode(text: str, form: str = "NFC") -> str:
    """
    Normalize Unicode to a canonical form.

    NFC is recommended for most Latin-script African languages.
    """
    return unicodedata.normalize(form, text)


def normalize_english(text: str) -> str:
    """
    Basic English text normalization.

    - Unicode NFC normalization
    - Whitespace normalization
    - Lowercase (optional — not applied by default to preserve proper nouns)
    """
    text = normalize_unicode(text)
    text = normalize_whitespace(text)
    return text


def normalize_kinyarwanda(text: str) -> str:
    """
    Kinyarwanda text normalization.

    Status: STUB — real normalization requires:
    - Handling of tone marks (Kinyarwanda is tonal)
    - Vowel length normalization
    - Clitic handling
    - Native speaker review

    For now, applies only Unicode and whitespace normalization.
    """
    # TODO(Phase 2): Implement proper Kinyarwanda text normalization
    # Reference: Masakhane Kinyarwanda resources
    text = normalize_unicode(text)
    text = normalize_whitespace(text)
    return text


def normalize_kiswahili(text: str) -> str:
    """
    Kiswahili (Swahili) text normalization.

    Status: STUB — real normalization requires linguistic expertise.
    """
    # TODO(Phase 2): Implement proper Kiswahili normalization
    text = normalize_unicode(text)
    text = normalize_whitespace(text)
    return text


def normalize_text(text: str, language_code: str) -> str:
    """
    Dispatch text normalization by language.

    Args:
        text: Input text string.
        language_code: ISO 639-3 code (e.g. "eng", "kin", "swh").

    Returns:
        Normalized text. For African languages, this is a minimal stub until
        language-specific rules are implemented.
    """
    normalizers = {
        "eng": normalize_english,
        "kin": normalize_kinyarwanda,
        "swh": normalize_kiswahili,
    }
    normalizer = normalizers.get(language_code, normalize_whitespace)
    return normalizer(text)
