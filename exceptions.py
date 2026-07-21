"""Custom exceptions for gitcloner."""

class ClonerError(Exception):
    """Base exception for cloner errors."""
    pass

class InputDirectoryNotFoundError(ClonerError):
    """Raised when the input directory does not exist."""
    pass

class OutputFileNotFoundError(ClonerError):
    """Raised when the output file does not exist."""
    pass

class IgnoreFileNotFoundError(ClonerError):
    """Raised when no .gitignore or .clonerignore file is found."""
    pass

class FileReadError(ClonerError):
    """Raised when a file cannot be read (e.g., encoding issues)."""
    pass