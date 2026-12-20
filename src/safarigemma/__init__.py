"""
SafariGemma — Safari Njema
Offline-first multilingual AI for African languages.

Intelligence without language or connectivity barriers.

Founder: Ngesa N. Marvin
Status: Early research. No models released.
License: Apache 2.0 (source code only — model weights have separate licenses)
"""

from __future__ import annotations

__version__ = "0.1.0.dev0"
__author__ = "Ngesa N. Marvin"
__email__ = "marvinngesa@gmail.com"
__license__ = "Apache-2.0"
__description__ = "Offline-first multilingual AI for African languages."

# Supported language codes (ISO 639-3)
SUPPORTED_LANGUAGES: list[str] = [
    "eng",  # English — bridging language
    "kin",  # Kinyarwanda — primary focus (Phase 1)
    "swh",  # Kiswahili — Phase 2
    "zul",  # isiZulu — Phase 3
    "luo",  # Dholuo — Phase 3
    "aka",  # Akan (Asante Twi / Akuapem Twi / Fante) — Phase 4
]

__all__ = [
    "__version__",
    "__author__",
    "__email__",
    "__license__",
    "__description__",
    "SUPPORTED_LANGUAGES",
]
