from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from business_pipeline.exceptions import ConfigurationError


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class PipelineConfig:
    """Runtime configuration for the business pipeline."""

    profile: str
    project_name: str
    version: str
    raw_dir: Path
    clean_dir: Path
    exports_dir: Path
    figures_dir: Path
    logs_dir: Path
    reports_dir: Path
    required_files: list[str]
    log_level: str
    log_file: str


def _resolve_path(path_value: str) -> Path:
    path = Path(path_value)
    return path if path.is_absolute() else PROJECT_ROOT / path


def load_config(config_path: str | Path = "config.yaml") -> PipelineConfig:
    """Load and validate pipeline configuration."""

    path = Path(config_path)
    if not path.is_absolute():
        path = PROJECT_ROOT / path

    if not path.exists():
        raise ConfigurationError(f"Config file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        data: dict[str, Any] = yaml.safe_load(file) or {}

    try:
        paths = data["paths"]
        project = data["project"]
        datasets = data["datasets"]
        logging_cfg = data["logging"]
    except KeyError as exc:
        raise ConfigurationError(f"Missing config section: {exc}") from exc
    
    # env variables can be set to override config paths, allowing flexibility without changing the config file.
    # This is useful for different environments (dev, prod) or when running in containers.
    raw_dir = os.getenv("DATA_RAW_DIR", paths["raw_dir"])
    clean_dir = os.getenv("DATA_CLEAN_DIR", paths["clean_dir"])
    exports_dir = os.getenv("DATA_EXPORTS_DIR", paths["exports_dir"])
    figures_dir = os.getenv("FIGURES_DIR", paths["figures_dir"])
    logs_dir = os.getenv("LOGS_DIR", paths["logs_dir"])
    reports_dir = os.getenv("REPORTS_DIR", paths["reports_dir"])

    return PipelineConfig(
        profile=data.get("profile", "dev"),
        project_name=project["name"],
        version=project["version"],
        raw_dir=_resolve_path(raw_dir),
        clean_dir=_resolve_path(clean_dir),
        exports_dir=_resolve_path(exports_dir),
        figures_dir=_resolve_path(figures_dir),
        logs_dir=_resolve_path(logs_dir),
        reports_dir=_resolve_path(reports_dir),
        required_files=list(datasets["required"]),
        log_level=str(logging_cfg.get("level", "INFO")),
        log_file=str(logging_cfg.get("file", "pipeline.log")),
    )
