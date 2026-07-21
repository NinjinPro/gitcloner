"""Core cloning logic with ignore support."""

import sys
from pathlib import Path
from typing import List, Union, Optional

from .exceptions import (
    ClonerError,
    InputDirectoryNotFoundError,
    OutputFileNotFoundError,
    IgnoreFileNotFoundError,
    FileReadError,
)
from .ignore import IgnoreParser


class Cloner:
    """Clone all non‑ignored text files from a directory into a single output file."""

    def __init__(self, input_dir: Union[str, Path], output_file: Union[str, Path]) -> None:
        self.input_dir = Path(input_dir)
        self.output_file = Path(output_file)
        self.ignore_parser: Optional[IgnoreParser] = None
        self._validate()
        self._load_ignore_parser()

    def _validate(self) -> None:
        """Ensure input directory and output file exist."""
        if not self.input_dir.is_dir():
            raise InputDirectoryNotFoundError(
                f"Input directory does not exist: {self.input_dir}"
            )
        if not self.output_file.exists():
            raise OutputFileNotFoundError(
                f"Output file does not exist: {self.output_file}"
            )

    def _load_ignore_parser(self) -> None:
        """Look for .clonerignore or .gitignore; raise if neither exists."""
        for name in ['.clonerignore', '.gitignore']:
            ignore_path = self.input_dir / name
            if ignore_path.exists():
                self.ignore_parser = IgnoreParser(ignore_path)
                return
        raise IgnoreFileNotFoundError(
            f"No .clonerignore or .gitignore found in '{self.input_dir}'. "
            "Create one to proceed."
        )

    def clone(self) -> None:
        """
        Recursively read all non‑ignored files in the input directory and write
        their contents (as text) into the output file, overwriting it.
        """
        files = self._collect_files()
        if not files:
            print("Warning: No files found after applying ignore rules.", file=sys.stderr)
            return

        try:
            with self.output_file.open('w', encoding='utf-8') as out_f:
                for file_path in files:
                    try:
                        content = self._read_file(file_path)
                        rel = file_path.relative_to(self.input_dir)
                        out_f.write(f"--- {rel} ---\n")
                        out_f.write(content)
                        out_f.write("\n\n")
                    except FileReadError as e:
                        print(f"Skipping {file_path}: {e}", file=sys.stderr)
        except OSError as e:
            raise ClonerError(f"Failed to write to output file: {e}") from e

    def _collect_files(self) -> List[Path]:
        """Recursively walk the input directory, skipping ignored entries."""
        result: List[Path] = []

        def walk(current: Path, rel: str) -> None:
            for entry in current.iterdir():
                # Skip the ignore file itself
                if entry == self.ignore_parser.ignore_file:
                    continue

                entry_rel = f"{rel}/{entry.name}" if rel else entry.name
                is_dir = entry.is_dir()

                if self.ignore_parser.is_ignored(entry_rel, is_dir):
                    continue

                if is_dir:
                    walk(entry, entry_rel)
                else:
                    result.append(entry)

        walk(self.input_dir, "")
        return result

    def _read_file(self, file_path: Path) -> str:
        """Read a file as text (UTF-8). Fallback to 'replace' on decode errors."""
        try:
            return file_path.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            try:
                return file_path.read_text(encoding='utf-8', errors='replace')
            except Exception as e:
                raise FileReadError(f"Cannot read file as text: {e}") from e
        except OSError as e:
            raise FileReadError(f"OS error while reading: {e}") from e