"""
Automatic Speech Recognition (ASR) engine stub.

Status: STUB — raises ModelNotFoundError until a real model is integrated.

Planned backends:
- MMS-ASR (Meta, CC BY-NC 4.0 — non-commercial only)
- omniASR-LLM-300M (facebook/omniASR-LLM-300M)
- Whisper-based fine-tuned on Common Voice Kinyarwanda
"""

from __future__ import annotations

from safarigemma.core.exceptions import ModelNotFoundError
from safarigemma.core.types import ASRRequest, ASRResult

# Languages for which ASR is planned (not yet functional)
PLANNED_ASR_LANGUAGES: set[str] = {"kin", "swh", "zul", "luo", "aka"}


class ASREngine:
    """
    SafariGemma ASR engine.

    Stub implementation. transcribe() raises ModelNotFoundError until Phase 5.
    """

    def __init__(self) -> None:
        self._model_id: str = ""

    @property
    def model_id(self) -> str:
        return self._model_id

    def transcribe(self, request: ASRRequest) -> ASRResult:
        """
        Transcribe audio to text.

        Raises:
            ModelNotFoundError: Always — ASR is not yet implemented.
                Planned for Phase 5. See ROADMAP.md.
        """
        raise ModelNotFoundError(
            f"No ASR model is loaded for language '{request.language}'. "
            f"Speech recognition is planned for Phase 5. "
            f"See ROADMAP.md for the current timeline."
        )

    def supports_language(self, language_code: str) -> bool:
        """Return True if ASR is available (not just planned) for this language."""
        return False  # No ASR models integrated yet
