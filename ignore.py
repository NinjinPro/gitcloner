"""Ignore file parser for .gitignore / .clonerignore patterns."""

import fnmatch
from pathlib import Path
from typing import List, Tuple


class IgnoreParser:
    """Parse an ignore file and test if a path should be ignored."""

    def __init__(self, ignore_file: Path) -> None:
        self.ignore_file = ignore_file
        self.patterns: List[Tuple[str, bool, bool]] = []  # (pattern, negated, is_dir_only)
        self._load_patterns()

    def _load_patterns(self) -> None:
        """Read and parse the ignore file, skipping empty lines and comments."""
        with self.ignore_file.open('r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                negated = False
                if line.startswith('!'):
                    negated = True
                    line = line[1:].lstrip()

                # trailing slash means pattern matches only directories
                is_dir_only = line.endswith('/')
                if is_dir_only:
                    line = line[:-1]  # keep pattern without trailing slash

                self.patterns.append((line, negated, is_dir_only))

    def is_ignored(self, rel_path: str, is_dir: bool = False) -> bool:
        """
        Determine if a path (relative to the input directory) should be ignored.
        Patterns are evaluated in order; the last matching pattern decides.
        """
        ignored = False
        for pattern, negated, is_dir_only in self.patterns:
            # Skip directory-only patterns if current entry is a file
            if is_dir_only and not is_dir:
                continue

            if self._matches(rel_path, pattern, is_dir):
                ignored = not negated  # negation flips the current decision

        return ignored

    def _matches(self, rel_path: str, pattern: str, is_dir: bool) -> bool:
        """
        Check if `rel_path` matches the given ignore pattern.
        Supports:
          - '*' and '?' in path segments (via fnmatch)
          - '**' as a recursive wildcard (matches any number of directories)
          - leading '/' to anchor to the root of the ignored directory
          - trailing '/' is handled before calling this method
        """
        # Special case: pattern '**' matches everything
        if pattern == '**':
            return True

        # Convert to a glob‑style match using fnmatch, but we need to handle '**'
        # We'll split the pattern and the path into segments and match recursively.
        # We'll handle '**' manually.

        pat_parts = pattern.split('/')
        path_parts = rel_path.split('/')

        # If pattern does not contain '/', it matches any segment (like gitignore).
        if '/' not in pattern:
            # pattern without slash: matches any file/directory with that name
            # (including subdirectories)
            return any(fnmatch.fnmatch(part, pattern) for part in path_parts)

        # If pattern starts with '/', it must match from the root.
        if pattern.startswith('/'):
            # Remove leading slash and match exactly from start
            return self._match_segments(path_parts, pat_parts)

        # Otherwise, pattern can match anywhere in the path.
        # Try to match the pattern against a suffix of the path.
        for i in range(len(path_parts) + 1):
            if self._match_segments(path_parts[i:], pat_parts):
                return True
        return False

    def _match_segments(self, path_segments: List[str], pattern_segments: List[str]) -> bool:
        """
        Recursively match path segments against pattern segments, supporting '**'.
        """
        # If pattern is exhausted, path must also be exhausted.
        if not pattern_segments:
            return len(path_segments) == 0

        # If path is exhausted, pattern must be exhausted or only '**' left.
        if not path_segments:
            # remaining pattern must be all '**' to match zero segments
            return all(p == '**' for p in pattern_segments)

        pat = pattern_segments[0]

        if pat == '**':
            # '**' can match zero or more segments.
            # Try all possible numbers of segments to consume.
            for i in range(len(path_segments) + 1):
                if self._match_segments(path_segments[i:], pattern_segments[1:]):
                    return True
            return False
        else:
            # Regular segment match using fnmatch
            if fnmatch.fnmatch(path_segments[0], pat):
                return self._match_segments(path_segments[1:], pattern_segments[1:])
            return False