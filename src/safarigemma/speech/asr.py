"""
Automatic Speech Recognition (ASR) engine.

Backed by TinyASR — tiny (~34 MiB) INT4 Zapformer/Zipformer packs that run
offline on CPU (and WASM/mobile via the upstream Rust engine). This is Medina's
on-device ASR: no network, no GPU.

Integrated packs (Apache-2.0, community-trained for East African speech):
- kin (Kinyarwanda): almugabo/TinyASR-Kinyarwanda-v1 — a fine-tune of Telegram's
  ro-sq pack, so the ENGINE language slot is "sq" even though output is Kinyarwanda.
- swh (Kiswahili):  lapkeilabs/tinyasr-sw — Swahili + Kenyan-English code-switch.

Earlier candidates (MMS-ASR, omniASR, Whisper) are superseded: see
docs/ECOSYSTEM.md. MMS is CC BY-NC (non-commercial); the TinyASR packs beat
Whisper-v3 on East African speech at ~90x smaller.

Runtime dependency: the `tinyasr` pip package (independent binding to the TinyASR
engine; wheels for Linux x86-64 and macOS arm64, Python 3.12+). Install with:

    pip install --only-binary=:all: tinyasr
"""

from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from safarigemma.core.exceptions import (
    InferenceError,
    InvalidAudioError,
    ModelLoadError,
    ModelNotFoundError,
)
from safarigemma.core.types import ASRRequest, ASRResult

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typing import Any


@dataclass(frozen=True)
class TinyASRPack:
    """A TinyASR language pack as wired into SafariGemma.

    Attributes:
        model_id: Hugging Face repo id (for provenance / registry).
        dir_name: Directory (under the packs root) holding the .tzf.gz + VAD.
        tzf_file: The INT4 runtime model filename.
        vad_file: The Silero VAD filename.
        engine_language: The language slot passed to the TinyASR engine. For
            fine-tuned packs this is the BASE pack's slot, not the ISO code —
            e.g. the Kinyarwanda pack was fine-tuned from ro-sq, so it is "sq".
    """

    model_id: str
    dir_name: str
    tzf_file: str
    vad_file: str
    engine_language: str


# ISO 639-3 -> pack. Add isiZulu/Dholuo/Akan here once packs are trained
# (replicate the recipe in tinyasr-train/train/README.md; see docs/ECOSYSTEM.md).
PACKS: dict[str, TinyASRPack] = {
    "kin": TinyASRPack(
        model_id="almugabo/TinyASR-Kinyarwanda-v1",
        dir_name="TinyASR-Kinyarwanda-v1",
        tzf_file="TinyASR-Kinyarwanda-v1.tzf.gz",
        vad_file="silero_vad.onnx.gz",
        engine_language="sq",  # fine-tuned from the ro-sq pack — not a typo
    ),
    "swh": TinyASRPack(
        model_id="lapkeilabs/tinyasr-sw",
        dir_name="tinyasr-sw",
        tzf_file="sw.tzf.gz",
        vad_file="silero_vad.onnx.gz",
        engine_language="sw",
    ),
}

# Languages for which ASR is planned but no pack is integrated yet.
PLANNED_ASR_LANGUAGES: set[str] = {"zul", "luo", "aka"}


def get_packs_dir() -> Path:
    """Return the directory that holds the cloned TinyASR pack directories.

    Honors SAFARIGEMMA_TINYASR_DIR; defaults to the repo root (where the
    TinyASR-Kinyarwanda-v1/ and tinyasr-sw/ clones live).
    """
    env_dir = os.environ.get("SAFARIGEMMA_TINYASR_DIR")
    if env_dir:
        return Path(env_dir)
    # src/safarigemma/speech/asr.py -> parents[3] == repo root
    return Path(__file__).resolve().parents[3]


def _load_tinyasr_module() -> Any:
    """Import the `tinyasr` pip package, with a clear error on the common traps.

    The cloned Rust engine directory is also named `tinyasr/`, so a bare
    `import tinyasr` from the repo root can resolve to that directory (a
    namespace package with no `Model`). We detect that and explain the fix.
    """
    try:
        import tinyasr as _tinyasr  # noqa: PLC0415 - intentional lazy import
    except ImportError as exc:  # pragma: no cover - environment dependent
        raise ModelLoadError(
            "tinyasr",
            "the 'tinyasr' Python package is not installed. Install it with: "
            "pip install --only-binary=:all: tinyasr",
        ) from exc

    if not hasattr(_tinyasr, "Model"):
        raise ModelLoadError(
            "tinyasr",
            "imported 'tinyasr' has no Model class. This usually means the "
            "cloned Rust engine directory shadows the pip package. Install the "
            "package (pip install --only-binary=:all: tinyasr) and run from a "
            "directory where it is not shadowed by the local 'tinyasr/' folder.",
        )
    return _tinyasr


class ASREngine:
    """SafariGemma ASR engine backed by TinyASR.

    Models are lazily loaded on first use per language and cached. Loading a
    pack takes ~0.3 s; reuse the engine across requests.
    """

    def __init__(self, threads: int = 4) -> None:
        self._threads = threads
        self._models: dict[str, Any] = {}
        self._model_id: str = ""

    @property
    def model_id(self) -> str:
        """Model id of the most recently used pack (empty before first use)."""
        return self._model_id

    def supports_language(self, language_code: str) -> bool:
        """Return True if an integrated pack exists on disk for this language."""
        pack = PACKS.get(language_code)
        if pack is None:
            return False
        return self._tzf_path(pack).exists() and self._vad_path(pack).exists()

    def transcribe(self, request: ASRRequest) -> ASRResult:
        """Transcribe audio to text with the integrated pack for request.language.

        Raises:
            ModelNotFoundError: No pack is integrated for the language.
            ModelLoadError: The tinyasr package or the pack files are unavailable.
            InvalidAudioError: The audio payload is empty.
            InferenceError: Transcription fails at runtime.
        """
        pack = PACKS.get(request.language)
        if pack is None:
            planned = request.language in PLANNED_ASR_LANGUAGES
            hint = (
                " It is planned — train a pack per tinyasr-train/train/README.md."
                if planned
                else ""
            )
            raise ModelNotFoundError(
                f"No ASR pack is integrated for language '{request.language}'.{hint} "
                f"Integrated: {sorted(PACKS)}. See docs/ECOSYSTEM.md."
            )

        if not request.audio_bytes:
            raise InvalidAudioError("ASRRequest.audio_bytes is empty.")

        model = self._get_model(pack)
        self._model_id = pack.model_id

        suffix = f".{request.audio_format}" if request.audio_format else ".wav"
        tmp_path: str | None = None  # noqa: UP007
        try:
            with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
                tmp.write(request.audio_bytes)
                tmp_path = tmp.name
            result = model.transcribe(tmp_path, language=pack.engine_language)
        except Exception as exc:  # noqa: BLE001 - surface as our error type
            raise InferenceError(
                f"TinyASR transcription failed for '{request.language}' ({pack.model_id}): {exc}"
            ) from exc
        finally:
            if tmp_path is not None:
                Path(tmp_path).unlink(missing_ok=True)

        return self._to_result(result, request.language)

    # -- internals -----------------------------------------------------------

    def _tzf_path(self, pack: TinyASRPack) -> Path:
        return get_packs_dir() / pack.dir_name / pack.tzf_file

    def _vad_path(self, pack: TinyASRPack) -> Path:
        return get_packs_dir() / pack.dir_name / pack.vad_file

    def _get_model(self, pack: TinyASRPack) -> Any:
        cached = self._models.get(pack.model_id)
        if cached is not None:
            return cached

        tzf = self._tzf_path(pack)
        vad = self._vad_path(pack)
        if not tzf.exists():
            raise ModelLoadError(
                pack.model_id,
                f"pack file not found: {tzf}. Clone the HF repo into "
                f"{get_packs_dir()} or set SAFARIGEMMA_TINYASR_DIR.",
            )
        if not vad.exists():
            raise ModelLoadError(pack.model_id, f"VAD file not found: {vad}.")

        tinyasr = _load_tinyasr_module()
        try:
            model = tinyasr.Model(str(tzf), vad=str(vad), offline=True, threads=self._threads)
        except Exception as exc:  # noqa: BLE001
            raise ModelLoadError(pack.model_id, str(exc)) from exc

        self._models[pack.model_id] = model
        return model

    @staticmethod
    def _to_result(result: Any, language: str) -> ASRResult:
        """Map a tinyasr result object to an ASRResult."""
        transcript = getattr(result, "text", "") or ""
        timestamps: list[tuple[str, float, float]] = []
        for word in getattr(result, "words", []) or []:
            try:
                timestamps.append((word.text, float(word.start), float(word.end)))
            except AttributeError:
                continue
        return ASRResult(
            transcript=transcript,
            language=language,
            word_timestamps=timestamps,
        )
