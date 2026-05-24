from pathlib import Path

from business_pipeline.config import load_config


def test_load_config():
    config = load_config(Path("config.yaml"))

    assert config.project_name
    assert config.raw_dir.name == "raw"
    assert "orders.csv" in config.required_files
