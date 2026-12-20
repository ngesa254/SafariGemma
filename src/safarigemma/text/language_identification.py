"""
Language identification for SafariGemma.

Status: STUB — no model loaded. Raises ModelNotFoundError when called.

Real implementation will use a lightweight LangID model (e.g. fastText's lid.176.ftz
or a Masakhane-community model) that runs entirely offline.
"""

from __future__ import annotations

from safarigemma.core.exceptions import ModelNotFoundError


class LanguageIdentifier:
    """
    Identifies the language of an input text.

    Currently a stub — raises ModelNotFoundError until a real model is integrated.
    """

    def identify(self, text: str) -> list[tuple[str, float]]:
        """
        Identify language(s) in text.

        Args:
            text: Input string.

        Returns:
            List of (iso_639_3_code, confidence) sorted by descending confidence.

        Raises:
            ModelNotFoundError: Always, until a real LangID model is integrated.
        """
        raise ModelNotFoundError(
            "No language identification model is loaded. "
            "Language identification is planned for Phase 2. "
            "Check ROADMAP.md for the current timeline."
        )

    def top_language(self, text: str) -> tuple[str, float]:
        """
        Return the most likely language and confidence.

        Raises:
            ModelNotFoundError: Always, until a real LangID model is integrated.
        """
        results = self.identify(text)
        return results[0]
