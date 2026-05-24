class PipelineError(Exception):
    """Base exception for pipeline errors."""


class MissingFileError(PipelineError):
    """Raised when an expected input file is missing."""


class DataValidationError(PipelineError):
    """Raised when data validation fails."""


class ConfigurationError(PipelineError):
    """Raised when configuration is invalid."""
