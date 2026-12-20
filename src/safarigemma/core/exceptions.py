"""
Custom exceptions for SafariGemma.

All exceptions inherit from SafariGemmaError for easy catch-all handling.
"""

from __future__ import annotations


class SafariGemmaError(Exception):
    """Base exception for all SafariGemma errors."""


class ModelNotFoundError(SafariGemmaError):
    """
    Raised when no model is available for the requested language pair or task.

    This is the expected exception when a user attempts translation or speech
    recognition before downloading a language pack.
    """

    def __init__(self, message: str, source_lang: str = "", target_lang: str = "") -> None:
        self.source_lang = source_lang
        self.target_lang = target_lang
        super().__init__(message)


class LanguageNotSupportedError(SafariGemmaError):
    """
    Raised when a language code is not in the SafariGemma language registry,
    or when a capability for that language is planned but not yet implemented.
    """

    def __init__(self, language_code: str, capability: str = "translation") -> None:
        self.language_code = language_code
        self.capability = capability
        super().__init__(
            f"Language '{language_code}' is not yet supported for {capability}. "
            f"Check 'safari languages list' for current status."
        )


class LanguagePackNotInstalledError(SafariGemmaError):
    """
    Raised when a language pack is registered but not downloaded to disk.
    """

    def __init__(self, pack_id: str) -> None:
        self.pack_id = pack_id
        super().__init__(
            f"Language pack '{pack_id}' is not installed. "
            f"Download it with: safari languages download {pack_id}"
        )


class ModelLoadError(SafariGemmaError):
    """Raised when a model fails to load from disk."""

    def __init__(self, model_id: str, reason: str) -> None:
        self.model_id = model_id
        super().__init__(f"Failed to load model '{model_id}': {reason}")


class InferenceError(SafariGemmaError):
    """Raised when model inference fails at runtime."""


class InvalidAudioError(SafariGemmaError):
    """Raised when audio input is malformed or in an unsupported format."""


class ConfigurationError(SafariGemmaError):
    """Raised when a configuration file is missing or malformed."""


class ManifestValidationError(SafariGemmaError):
    """Raised when a YAML manifest fails validation."""

    def __init__(self, filename: str, errors: list[str]) -> None:
        self.filename = filename
        self.errors = errors
        formatted = "\n  - ".join(errors)
        super().__init__(f"Manifest '{filename}' has validation errors:\n  - {formatted}")
