import pytest

from business_pipeline.config import PipelineConfig
from business_pipeline.exceptions import MissingFileError
from business_pipeline.pipeline import validate_input_files


def test_validate_input_files_missing(tmp_path):
    config = PipelineConfig(
        profile="test",
        project_name="test",
        version="0.1.0",
        raw_dir=tmp_path / "raw",
        clean_dir=tmp_path / "clean",
        exports_dir=tmp_path / "exports",
        figures_dir=tmp_path / "figures",
        logs_dir=tmp_path / "logs",
        reports_dir=tmp_path / "reports",
        required_files=["orders.csv"],
        log_level="INFO",
        log_file="pipeline.log",
    )

    config.raw_dir.mkdir()

    with pytest.raises(MissingFileError): # raise MissingFileError if required files are missing
        validate_input_files(config) 
