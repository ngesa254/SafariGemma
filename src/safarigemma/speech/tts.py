"""
Text-to-Speech (TTS) engine stub.

Status: STUB — raises ModelNotFoundError until a real model is integrated.

Planned backends:
- MMS-TTS-kin (facebook/mms-tts-kin) — Kinyarwanda
  LICENSE: CC BY-NC 4.0 — NON-COMMERCIAL ONLY. Must not be used in commercial products.

TTS is planned for Phase 5. See ROADMAP.md.
"""

from __future__ import annotations

from safarigemma.core.exceptions import ModelNotFoundError
from safarigemma.core.types import TTSRequest, TTSResult

# Non-commercial model IDs — must be clearly labeled and never used in commercial contexts
NON_COMMERCIAL_MODELS: set[str] = {
    "facebook/mms-tts-kin",  # CC BY-NC 4.0
}


class TTSEngine:
    """
    SafariGemma TTS engine.

    Stub implementation. synthesize() raises ModelNotFoundError until Phase 5.

    IMPORTANT LICENSE NOTE: The planned MMS-TTS-kin model is CC BY-NC 4.0.
    It must never be integrated into commercial applications.
    """

    def __init__(self) -> None:
        self._model_id: str = ""

    @property
    def model_id(self) -> str:
        return self._model_id

    def synthesize(self, request: TTSRequest) -> TTSResult:
        """
        Synthesize speech from text.

        Raises:
            ModelNotFoundError: Always — TTS is not yet implemented.
                Planned for Phase 5. See ROADMAP.md.
        """
        raise ModelNotFoundError(
            f"No TTS model is loaded for language '{request.language}'. "
            f"Text-to-speech synthesis is planned for Phase 5. "
            f"See ROADMAP.md for the current timeline. "
            f"Note: MMS-TTS-kin is CC BY-NC 4.0 — non-commercial use only."
        )

    def supports_language(self, language_code: str) -> bool:
        """Return True if TTS is available (not just planned) for this language."""
        return False  # No TTS models integrated yet
