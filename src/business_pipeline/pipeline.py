from __future__ import annotations

import logging
import time
from pathlib import Path

from business_pipeline.config import PipelineConfig, load_config
from business_pipeline.exceptions import MissingFileError, PipelineError
from business_pipeline.exports import run_exports
from business_pipeline.kpi import run_kpi
from business_pipeline.kpi_plots import run_kpi_plots
from business_pipeline.logging_config import setup_logging
from business_pipeline.reporting import generate_business_report
from business_pipeline.utils.cleaning import run_cleaning_pipeline
from business_pipeline.validation import run_validation


def validate_input_files(config: PipelineConfig) -> None:
    missing_files: list[Path] = []

    for filename in config.required_files:
        file_path = config.raw_dir / filename
        if not file_path.exists():
            missing_files.append(file_path)

    if missing_files:
        missing = "\n".join(str(path) for path in missing_files)
        raise MissingFileError(f"Missing required input files:\n{missing}")


def main(
    stage: str = "all",
    config_path: str | Path = "config.yaml",
    verbose: int = 0,
) -> None:
    start = time.perf_counter()

    config = load_config(config_path)
    logger = setup_logging(
        logs_dir=config.logs_dir,
        log_file=config.log_file,
        level=config.log_level,
        verbose=verbose,
    )

    try:
        logger.info("Starting ETL pipeline...")
        validate_input_files(config)
        logger.info("Input files validated")

        if stage in {"all", "validate"}:
            logger.info("Stage: validation")
            run_validation(config.raw_dir, config.exports_dir)

        if stage in {"all", "clean"}:
            logger.info("Stage: cleaning")
            run_cleaning_pipeline(config.raw_dir, config.clean_dir)

        if stage in {"all", "kpi"}:
            logger.info("Stage: KPI")
            run_kpi(config.clean_dir, config.exports_dir, config.raw_dir)
            run_exports(config.clean_dir, config.exports_dir)

        if stage in {"all", "plot"}:
            logger.info("Stage: plots")
            run_kpi_plots(config.exports_dir, config.figures_dir)

        if stage in {"all", "report"}:
            logger.info("Stage: business report")
            generate_business_report(
                config.raw_dir,
                config.clean_dir,
                config.exports_dir,
                config.reports_dir,
            )

        elapsed = time.perf_counter() - start
        logger.info("Pipeline completed successfully in %.2fs", elapsed)

    except PipelineError:
        logger.exception("Pipeline failed")
        raise
    except Exception as exc:
        logger.exception("Unexpected pipeline error: %s", exc)
        raise
