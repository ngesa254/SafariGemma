"""
Configuration loader for SafariGemma.

Loads YAML config files from the configs/ directory.
Supports environment variable overrides for paths.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

# Default config directory is relative to the installed package
_DEFAULT_CONFIGS_DIR = Path(__file__).parent.parent.parent / "configs"


def get_configs_dir() -> Path:
    """Return the configs directory, respecting SAFARIGEMMA_CONFIGS_DIR env override."""
    env_dir = os.environ.get("SAFARIGEMMA_CONFIGS_DIR")
    if env_dir:
        return Path(env_dir)
    return _DEFAULT_CONFIGS_DIR


def load_yaml(filename: str) -> dict[str, Any]:
    """
    Load a YAML config file by name from the configs directory.

    Args:
        filename: Filename relative to the configs directory, e.g. "languages.yaml".

    Returns:
        Parsed YAML as a dictionary.

    Raises:
        FileNotFoundError: If the config file does not exist.
        yaml.YAMLError: If the file cannot be parsed.
    """
    config_path = get_configs_dir() / filename
    if not config_path.exists():
        raise FileNotFoundError(
            f"Config file not found: {config_path}\n"
            f"Set SAFARIGEMMA_CONFIGS_DIR to point to your configs directory."
        )
    with config_path.open("r", encoding="utf-8") as f:
        data: dict[str, Any] = yaml.safe_load(f)
    return data


def load_languages_config() -> dict[str, Any]:
    """Load the language registry from configs/languages.yaml."""
    return load_yaml("languages.yaml")


def load_models_config() -> dict[str, Any]:
    """Load the model registry from configs/models.yaml."""
    return load_yaml("models.yaml")


def load_inference_config() -> dict[str, Any]:
    """Load inference runtime config from configs/inference.yaml."""
    return load_yaml("inference.yaml")


def load_evaluation_config() -> dict[str, Any]:
    """Load evaluation config from configs/evaluation.yaml."""
    return load_yaml("evaluation.yaml")


def load_medina_config() -> dict[str, Any]:
    """Load Medina app config from configs/medina.yaml."""
    return load_yaml("medina.yaml")


def get_model_dir() -> Path:
    """Return the directory where model weights are stored locally."""
    env_dir = os.environ.get("SAFARIGEMMA_MODEL_DIR")
    if env_dir:
        return Path(env_dir)
    return Path.home() / ".safarigemma" / "models"


def get_language_pack_dir() -> Path:
    """Return the directory where language packs are stored locally."""
    env_dir = os.environ.get("SAFARIGEMMA_LANGUAGE_PACK_DIR")
    if env_dir:
        return Path(env_dir)
    return Path.home() / ".safarigemma" / "language_packs"
