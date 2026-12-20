"""
Audio preprocessing utilities.

These are real (non-stub) utility functions that do not require model weights.
They handle audio format conversion, resampling, and normalization.

The `soundfile` and `librosa` dependencies are optional (install with: uv sync --extra speech).
"""

from __future__ import annotations

import io
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

TARGET_SAMPLE_RATE = 16000  # 16kHz is standard for most speech models


def pcm_to_wav_bytes(pcm_data: bytes, sample_rate: int, channels: int = 1) -> bytes:
    """
    Wrap raw PCM bytes in a WAV header.

    Args:
        pcm_data: Raw 16-bit PCM samples (little-endian).
        sample_rate: Sample rate in Hz.
        channels: Number of audio channels (1 = mono).

    Returns:
        WAV-formatted bytes.
    """
    import struct

    num_samples = len(pcm_data) // 2  # 16-bit = 2 bytes per sample
    byte_rate = sample_rate * channels * 2
    block_align = channels * 2
    data_size = len(pcm_data)
    chunk_size = 36 + data_size

    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        chunk_size,
        b"WAVE",
        b"fmt ",
        16,            # PCM chunk size
        1,             # PCM format
        channels,
        sample_rate,
        byte_rate,
        block_align,
        16,            # bits per sample
        b"data",
        data_size,
    )
    return header + pcm_data


def normalize_audio_level(audio_bytes: bytes, target_db: float = -20.0) -> bytes:
    """
    Normalize audio amplitude to a target level in dBFS.

    Status: STUB — requires soundfile/numpy (optional extras).
    Raises ImportError with helpful message if not installed.
    """
    try:
        import numpy as np
        import soundfile as sf
    except ImportError as e:
        raise ImportError(
            "Audio normalization requires the 'speech' extra. "
            "Install with: uv sync --extra speech"
        ) from e

    buf = io.BytesIO(audio_bytes)
    data, sr = sf.read(buf, dtype="float32")

    rms = float(np.sqrt(np.mean(data**2)))
    if rms == 0.0:
        return audio_bytes

    target_linear = 10 ** (target_db / 20.0)
    gain = target_linear / rms
    data = np.clip(data * gain, -1.0, 1.0)

    out_buf = io.BytesIO()
    sf.write(out_buf, data, sr, format="WAV")
    return out_buf.getvalue()


def resample_audio(audio_bytes: bytes, target_rate: int = TARGET_SAMPLE_RATE) -> bytes:
    """
    Resample audio to a target sample rate.

    Status: Requires the 'speech' extra (librosa + soundfile).
    """
    try:
        import librosa
        import numpy as np
        import soundfile as sf
    except ImportError as e:
        raise ImportError(
            "Audio resampling requires the 'speech' extra. "
            "Install with: uv sync --extra speech"
        ) from e

    buf = io.BytesIO(audio_bytes)
    data, orig_sr = sf.read(buf, dtype="float32")

    if orig_sr == target_rate:
        return audio_bytes

    resampled = librosa.resample(data, orig_sr=orig_sr, target_sr=target_rate)

    out_buf = io.BytesIO()
    sf.write(out_buf, resampled, target_rate, format="WAV")
    return out_buf.getvalue()
