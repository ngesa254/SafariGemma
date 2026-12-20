"""
Core type definitions for SafariGemma.

All data structures are typed dataclasses or Pydantic models.
No untyped dictionaries in public APIs.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class CapabilityStatus(str, Enum):
    """The development/availability status of a language capability."""

    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    EXPERIMENTAL = "experimental"
    AVAILABLE = "available"
    BRIDGING = "bridging"  # Used for English as an intermediate language


class Script(str, Enum):
    """Writing scripts relevant to SafariGemma languages."""

    LATIN = "Latin"
    LATIN_EXTENDED = "Latin (extended)"
    ARABIC = "Arabic"
    ETHIOPIC = "Ethiopic"
    OTHER = "other"


class LanguageFamily(str, Enum):
    """High-level language family classification."""

    NIGER_CONGO = "Niger-Congo"
    NILO_SAHARAN = "Nilo-Saharan"
    AFRO_ASIATIC = "Afro-Asiatic"
    INDO_EUROPEAN = "Indo-European"
    OTHER = "other"


@dataclass(frozen=True)
class LanguageCode:
    """
    A language identifier with both ISO 639-1 and ISO 639-3 codes.

    ISO 639-3 is the primary identifier — it covers all languages.
    ISO 639-1 is optional (not all languages have a 2-letter code).
    """

    iso_639_3: str
    iso_639_1: Optional[str] = None  # noqa: UP007

    def __str__(self) -> str:
        return self.iso_639_3

    def __repr__(self) -> str:
        parts = [f"iso_639_3={self.iso_639_3!r}"]
        if self.iso_639_1:
            parts.append(f"iso_639_1={self.iso_639_1!r}")
        return f"LanguageCode({', '.join(parts)})"


@dataclass(frozen=True)
class Language:
    """
    A language as represented in the SafariGemma language registry.

    This corresponds to one entry in configs/languages.yaml.
    """

    code: LanguageCode
    name: str
    native_name: str
    script: Script
    family: LanguageFamily
    text_status: CapabilityStatus
    asr_status: CapabilityStatus
    tts_status: CapabilityStatus
    translation_status: CapabilityStatus

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Language":
        """
        Construct a Language from a languages.yaml entry.

        Raises:
            KeyError: If required fields are missing.
            ValueError: If enum values are invalid.
        """
        return cls(
            code=LanguageCode(
                iso_639_3=data["iso_639_3"],
                iso_639_1=data.get("iso_639_1"),
            ),
            name=data["name"],
            native_name=data["native_name"],
            script=Script(data.get("script", "Latin")),
            family=LanguageFamily(data.get("family", "other")),
            text_status=CapabilityStatus(data.get("text_status", "planned")),
            asr_status=CapabilityStatus(data.get("asr_status", "planned")),
            tts_status=CapabilityStatus(data.get("tts_status", "planned")),
            translation_status=CapabilityStatus(data.get("translation_status", "planned")),
        )


class ModelStatus(str, Enum):
    """The lifecycle status of a candidate model."""

    IDENTIFIED = "identified"      # Candidate found, not downloaded
    DOWNLOADING = "downloading"    # Download in progress
    DOWNLOADED = "downloaded"      # Weights on disk, not evaluated
    EVALUATED = "evaluated"        # Benchmarked, results available
    INTEGRATED = "integrated"      # Wired into SafariGemma pipeline
    DEPRECATED = "deprecated"      # Replaced by a better model


class ModelFormat(str, Enum):
    """Model serialization formats supported by SafariGemma."""

    SAFETENSORS = "safetensors"
    GGUF = "gguf"
    TFLITE = "tflite"
    LITERT = "litert"
    ONNX = "onnx"
    PT = "pt"


class Modality(str, Enum):
    """Input/output modalities."""

    TEXT = "text"
    SPEECH = "speech"
    AUDIO = "audio"


@dataclass(frozen=True)
class ModelManifest:
    """
    Metadata for a candidate or integrated model.

    Corresponds to one entry in configs/models.yaml.
    Model weights are NOT stored in git — download separately.
    """

    model_id: str
    source: str                     # e.g. "huggingface:McGill-NLP/AfriqueGemma-4B"
    foundation: str                 # e.g. "gemma-2-4b"
    parameters: str                 # e.g. "4B"
    languages: list[str]            # List of ISO 639-3 codes
    modalities: list[Modality]
    license: str                    # SPDX identifier or description
    status: ModelStatus
    quantization: Optional[str] = None  # noqa: UP007  e.g. "int8", "int4"
    format: Optional[ModelFormat] = None  # noqa: UP007
    runtime_compatibility: list[str] = field(default_factory=list)
    notes: Optional[str] = None  # noqa: UP007

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "ModelManifest":
        """Construct a ModelManifest from a models.yaml entry."""
        return cls(
            model_id=str(data["model_id"]),
            source=str(data["source"]),
            foundation=str(data.get("foundation", "")),
            parameters=str(data.get("parameters", "unknown")),
            languages=list(data.get("languages", [])),  # type: ignore[arg-type]
            modalities=[Modality(m) for m in data.get("modalities", [])],  # type: ignore[union-attr]
            license=str(data.get("license", "unknown")),
            status=ModelStatus(data.get("status", "identified")),
            quantization=str(data["quantization"]) if data.get("quantization") else None,
            format=ModelFormat(data["format"]) if data.get("format") else None,
            runtime_compatibility=list(data.get("runtime_compatibility", [])),  # type: ignore[arg-type]
            notes=str(data["notes"]) if data.get("notes") else None,
        )


@dataclass(frozen=True)
class LanguagePack:
    """
    A downloadable language pack: model weights + vocab + config for one language pair.
    """

    pack_id: str
    source_lang: LanguageCode
    target_lang: LanguageCode
    model_id: str
    version: str
    size_bytes: int
    sha256: str
    download_url: str
    license: str
    status: str = "available"


@dataclass
class TranslationRequest:
    """A translation request."""

    text: str
    source_lang: str    # ISO 639-3
    target_lang: str    # ISO 639-3
    max_length: int = 512
    beam_size: int = 4


@dataclass
class TranslationResult:
    """The result of a translation request."""

    source_text: str
    translated_text: str
    source_lang: str
    target_lang: str
    model_id: str
    confidence: Optional[float] = None  # noqa: UP007
    is_mock: bool = False  # Always True for mock/stub results


@dataclass
class ASRRequest:
    """An automatic speech recognition request."""

    audio_bytes: bytes
    sample_rate: int
    language: str           # ISO 639-3
    audio_format: str = "wav"


@dataclass
class ASRResult:
    """The result of an ASR request."""

    transcript: str
    language: str
    confidence: Optional[float] = None  # noqa: UP007
    word_timestamps: list[tuple[str, float, float]] = field(default_factory=list)


@dataclass
class TTSRequest:
    """A text-to-speech synthesis request."""

    text: str
    language: str           # ISO 639-3
    speaker_id: Optional[str] = None  # noqa: UP007
    speed: float = 1.0


@dataclass
class TTSResult:
    """The result of a TTS request."""

    audio_bytes: bytes
    sample_rate: int
    language: str
    duration_seconds: float
