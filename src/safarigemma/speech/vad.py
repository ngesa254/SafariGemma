"""
Voice Activity Detection (VAD) stub.

VAD determines when a user is speaking vs. silent, enabling push-to-talk
and automatic segmentation of audio streams.

Status: STUB — not yet implemented. Planned for Phase 5 alongside ASR.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class VADResult:
    """Result of voice activity detection on an audio buffer."""

    is_speech: bool
    confidence: float
    speech_start_ms: float | None = None
    speech_end_ms: float | None = None


class VoiceActivityDetector:
    """
    Voice activity detector.

    Stub implementation. Planned for Phase 5.
    A real implementation will use a lightweight VAD model (e.g. Silero VAD)
    that runs entirely on-device.
    """

    def detect(self, audio_bytes: bytes, sample_rate: int) -> VADResult:
        """
        Detect voice activity in an audio buffer.

        Status: STUB — not yet implemented.

        Raises:
            NotImplementedError: Always, until Phase 5.
        """
        raise NotImplementedError(
            "Voice Activity Detection is not yet implemented. "
            "Planned for Phase 5. See ROADMAP.md."
        )
