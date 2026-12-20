"""
Protocol (interface) definitions for SafariGemma engines.

All engine implementations must satisfy these protocols.
Using typing.Protocol for structural subtyping — no inheritance required.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from safarigemma.core.types import (
    ASRRequest,
    ASRResult,
    Language,
    LanguageCode,
    LanguagePack,
    ModelManifest,
    TranslationRequest,
    TranslationResult,
    TTSRequest,
    TTSResult,
)


@runtime_checkable
class TranslationEngine(Protocol):
    """Protocol for translation engines (text-to-text)."""

    def translate(self, request: TranslationRequest) -> TranslationResult:
        """
        Translate text from source to target language.

        Raises:
            ModelNotFoundError: If no model is loaded for this language pair.
            LanguageNotSupportedError: If the language pair is not supported.
            InferenceError: If inference fails at runtime.
        """
        ...

    def supports_pair(self, source_lang: str, target_lang: str) -> bool:
        """Return True if this engine can translate the given language pair."""
        ...

    @property
    def model_id(self) -> str:
        """The model ID powering this engine."""
        ...


@runtime_checkable
class SpeechRecognitionEngine(Protocol):
    """Protocol for automatic speech recognition (ASR) engines."""

    def transcribe(self, request: ASRRequest) -> ASRResult:
        """
        Transcribe audio to text.

        Raises:
            ModelNotFoundError: If no ASR model is loaded for this language.
            InvalidAudioError: If the audio is malformed.
            InferenceError: If inference fails.
        """
        ...

    def supports_language(self, language_code: str) -> bool:
        """Return True if this engine supports the given language."""
        ...

    @property
    def model_id(self) -> str:
        """The model ID powering this engine."""
        ...


@runtime_checkable
class SpeechSynthesisEngine(Protocol):
    """Protocol for text-to-speech (TTS) engines."""

    def synthesize(self, request: TTSRequest) -> TTSResult:
        """
        Convert text to speech audio.

        Raises:
            ModelNotFoundError: If no TTS model is loaded for this language.
            LanguageNotSupportedError: If the language is not supported.
            InferenceError: If synthesis fails.
        """
        ...

    def supports_language(self, language_code: str) -> bool:
        """Return True if this engine supports the given language."""
        ...

    @property
    def model_id(self) -> str:
        """The model ID powering this engine."""
        ...


@runtime_checkable
class LanguageIdentificationEngine(Protocol):
    """Protocol for language identification (LangID)."""

    def identify(self, text: str) -> list[tuple[str, float]]:
        """
        Identify the language(s) in a text string.

        Returns:
            List of (iso_639_3_code, confidence) tuples, sorted by descending confidence.

        Raises:
            InferenceError: If identification fails.
        """
        ...

    def top_language(self, text: str) -> tuple[str, float]:
        """Return the most likely language and its confidence score."""
        ...


@runtime_checkable
class ModelRegistry(Protocol):
    """Protocol for the model registry — tracks candidate and downloaded models."""

    def list_models(self) -> list[ModelManifest]:
        """Return all models in the registry."""
        ...

    def get_model(self, model_id: str) -> ModelManifest:
        """
        Return a model by ID.

        Raises:
            ModelNotFoundError: If the model_id is not in the registry.
        """
        ...

    def is_downloaded(self, model_id: str) -> bool:
        """Return True if the model weights are present on disk."""
        ...


@runtime_checkable
class LanguagePackManager(Protocol):
    """Protocol for the language pack manager — downloads and manages language packs."""

    def list_packs(self) -> list[LanguagePack]:
        """Return all available language packs."""
        ...

    def is_installed(self, pack_id: str) -> bool:
        """Return True if the language pack is downloaded and verified."""
        ...

    def install(self, pack_id: str) -> None:
        """
        Download and verify a language pack.

        Raises:
            LanguagePackNotInstalledError: If the pack is not in the registry.
            SafariGemmaError: If download or verification fails.
        """
        ...

    def list_languages(self) -> list[Language]:
        """Return all languages in the language registry."""
        ...

    def get_language(self, iso_639_3: str) -> Language:
        """
        Return a Language by ISO 639-3 code.

        Raises:
            LanguageNotSupportedError: If the code is not in the registry.
        """
        ...

    def resolve_code(self, code: str) -> LanguageCode:
        """
        Resolve an ISO 639-1 or ISO 639-3 code to a LanguageCode.

        Raises:
            LanguageNotSupportedError: If the code is not recognized.
        """
        ...
