"""
Translation engine for SafariGemma.

Status: STUB — raises ModelNotFoundError until a real model is integrated.

Planned backends:
- AfriqueGemma-4B (Phase 3)
- NLLB-200-distilled-600M (baseline)
- LiteRT-quantized model (Phase 4, on-device)
"""

from __future__ import annotations

from safarigemma.core.exceptions import ModelNotFoundError
from safarigemma.core.types import TranslationRequest, TranslationResult

# Language pairs that will be supported (not yet functional)
PLANNED_PAIRS: set[tuple[str, str]] = {
    ("eng", "kin"),
    ("kin", "eng"),
    ("eng", "swh"),
    ("swh", "eng"),
    ("eng", "zul"),
    ("zul", "eng"),
    ("eng", "luo"),
    ("luo", "eng"),
    ("eng", "aka"),
    ("aka", "eng"),
}


class TranslationEngine:
    """
    SafariGemma translation engine.

    This class is a stub. When a model is loaded, it will perform real inference.
    Until then, all translate() calls raise ModelNotFoundError.

    Never call this class expecting real translations — it will always tell you
    clearly that no model is loaded.
    """

    def __init__(self) -> None:
        self._model_loaded: bool = False
        self._model_id: str = ""

    @property
    def model_id(self) -> str:
        return self._model_id

    def translate(self, request: TranslationRequest) -> TranslationResult:
        """
        Translate text from source to target language.

        Raises:
            ModelNotFoundError: Always — no model is loaded yet.
                Download a language pack with: safari languages download <pack_id>
        """
        pair = (request.source_lang, request.target_lang)
        if pair not in PLANNED_PAIRS:
            raise ModelNotFoundError(
                f"Language pair '{request.source_lang}' → '{request.target_lang}' is not in "
                f"the SafariGemma roadmap. See configs/languages.yaml for supported pairs.",
                source_lang=request.source_lang,
                target_lang=request.target_lang,
            )

        raise ModelNotFoundError(
            f"No translation model is loaded for "
            f"'{request.source_lang}' → '{request.target_lang}'. "
            f"Translation for this pair is planned but not yet implemented. "
            f"Check ROADMAP.md for the current phase and timeline. "
            f"To install a language pack when available: safari languages download <pack_id>",
            source_lang=request.source_lang,
            target_lang=request.target_lang,
        )

    def supports_pair(self, source_lang: str, target_lang: str) -> bool:
        """
        Return True if this engine can translate the given pair.

        Note: Returns False for all pairs until a model is loaded.
        'Planned' pairs are in PLANNED_PAIRS but are not yet functional.
        """
        return False
