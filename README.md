# GITCLONER

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS%20%7C%20Termux-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

## Description

**GITCLONER** is a **zero‑dependency** Python command‑line tool that recursively reads every text file from a given directory (respecting `.gitignore` or `.clonerignore` rules) and concatenates their contents into a single output file.  
It is designed for **quick data aggregation**, **repository snapshotting**, or **preparing text corpora** – while automatically excluding files that should be ignored.

---

## Problem Statement

### Target Audience
Developers, data scientists, and technical writers who need to **bundle** the contents of many text files from a project directory into one **single file** for further processing (e.g., feeding to an LLM, creating a backup, or sharing a flat view of source code).

### Problem Solved
Manually copying and pasting contents from many files is **error‑prone**, **time‑consuming**, and **not reproducible**. Existing solutions often require external dependencies or are platform‑specific. Moreover, they rarely honour `.gitignore` rules, leading to unwanted files (logs, binaries, caches) being included.

### Solution
GITCLONER provides a **simple, portable, and configurable** way to clone all text data from a directory into one file, **automatically skipping** entries that match standard ignore patterns. It uses only Python’s standard library, works on all major OSes, and integrates seamlessly with existing `.gitignore` files.

### Unique Selling Points
- **Zero external dependencies** – runs with any Python 3.8+ installation.
- **Cross‑platform** – works on Windows, Linux, macOS, and even Termux (Android).
- **Respects ignore files** – uses `.gitignore` or `.clonerignore` (with full pattern support: `*`, `**`, `!`, trailing `/`, and anchors).
- **Clean error handling** – fails fast with meaningful messages; gracefully skips unreadable files.
- **Modern Python** – built with `pathlib`, type hints, context managers, and an OOP design.

---

## Technology Stack

| Layer 	   		 | Technology
|--------------------|------------
| **Language** 		 | Python 3.8+ 
| **Core Libraries** | `pathlib`, `fnmatch`, `argparse`, `sys`, `io` (all built‑in)
| **Paradigm** 		 | Object‑Oriented Programming
| **Testing** 		 | (Optional) `pytest` (not required for usage)

---

## Project Structure
gitcloner/
├── __init__.py 				-->		# Package marker
├── main.py						-->		# CLI entry point
├── cloner.py					-->		# Cloner class (core logic)
├── ignore.py					-->		# IgnoreParser (pattern matching)
├── exceptions.py				-->		# Custom exceptions
└── utils.py					-->		# (Optional) helper functions

---

## Dependencies

None – GITCLONER runs entirely on the Python standard library.

- `requirements.txt` – **not required**.
- `pyproject.toml`   – **not required** (but can be added for distribution).

---

## Features

| Status | Feature |
|--------|---------|
| ✅ 	 | Recursively scan a directory for text files
| ✅ 	 | Skip files/dirs using `.gitignore` or `.clonerignore` (supports `*`, `**`, `!`, trailing `/`, leading `/`)
| ✅ 	 | Write concatenated content with relative path headers
| ✅ 	 | Error handling for missing input/output/ignore files
| ✅ 	 | Gracefully skip files that cannot be decoded (UTF‑8 fallback)
| ✅ 	 | Works on Windows, Linux, macOS, and Termux
| ✅	 | Fully OOP – easy to extend
| ❌ 	 | Binary file detection (intentionally limited to text)

---
️
# Installation

### 1. Clone the repository

git clone https://github.com/yourusername/gitcloner.git
cd gitcloner


### 2. (Optional) Create a virtual environment

python -m venv venv
source venv/bin/activate   # Linux/macOS
venv\Scripts\activate      # Windows


### 3. Run directly


python -m gitcloner.main <input_directory> <output_file>


No installation required – just ensure you are in the parent directory of `gitcloner/`.

---

## Configuration (Ignore File)

GITCLONER **requires** either a `.gitignore` or `.clonerignore` file **in the root of the input directory**.  
If neither exists, the tool will exit with an error.

- **Pattern syntax** follows standard `.gitignore` rules:
  - `#` – comment lines are ignored.
  - `!` – negates a pattern (un‑ignore).
  - trailing `/` – matches only directories.
  - `*` – matches any character except `/`.
  - `**` – matches any number of directories (recursive).
  - leading `/` – anchors the pattern to the root of the input directory.

Example `.gitignore`:


```
*.log
build/
!important.log
docs/**/*.txt
```

---

## Usage

### Basic command


python -m gitcloner.main ./my_project ./output.txt


- `./my_project` – the input directory (must contain `.gitignore` or `.clonerignore`).
- `./output.txt` – the output file (**must already exist**; it will be overwritten).

### What happens

1. The tool validates that both paths exist.
2. It loads the ignore file and builds an internal matcher.
3. It walks the directory recursively, skipping any file/directory that matches an ignore rule.
4. For every remaining file, it reads the content as UTF‑8 text (with fallback to `replace` on decode errors).
5. It writes each file’s content preceded by a header line: `--- relative/path ---`.
6. The output file is overwritten with all collected data.

### Example output file snippet


--- README.md ---
# GITCLONER
...
--- src/main.py ---
import sys
...


---

## Testing

Currently, no automated tests are included.  
However, you can manually test by:


mkdir test_input
echo "Hello" > test_input/file1.txt
echo "*.txt" > test_input/.gitignore
touch test_input/output.txt
python -m gitcloner.main test_input test_input/output.txt   # Should produce empty output (file ignored)


Feel free to add `pytest` tests as needed.

---

## Deployment

This is a CLI tool – no deployment is required.  
You can make it globally available by:


pip install -e .


Then run it as `gitcloner <input> <output>`.

---

## Roadmap (Future Improvements)

- [ ] Add support for binary file exclusion based on MIME type.
- [ ] Allow optional inclusion of hidden files/directories.
- [ ] Provide a `--dry-run` option to list files that would be included.
- [ ] Enable reading/writing from stdin/stdout for piping.
- [ ] Add a `--exclude` command‑line flag to override ignore rules.
- [ ] Package for PyPI.

---

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/amazing-feature`).
3. Commit your changes (`git commit -m 'Add some amazing feature'`).
4. Push to the branch (`git push origin feature/amazing-feature`).
5. Open a Pull Request.

---

## Known Limitations

- Only reads files as **text** (UTF‑8). Binary files may produce garbled output.
- Does **not** detect symlinks or special files – they are skipped if not readable.
- Pattern matching does not support all exotic `.gitignore` edge cases (e.g., `[a-z]` character classes are not fully supported – only `*` and `?` are handled via `fnmatch`).
- The output file must exist before running – this is by design to prevent accidental overwrites.

---

## License

Distributed under the **MIT License**. See `LICENSE` for more information.

---

## Author

GitHub: [@ninjinpro](https://github.com/ninjinpro)  
LinkedIn: [niyigena-gracieux](https://linkedin.com/in/niyigena-gracieux)  
Email: [gracieuxdevelop@gmail.com](mailto:gracieuxdevelop@gmail.com)

---

## Acknowledgements

- Inspired by the need to quickly feed codebases into AI models.
- Thanks to the Python community for providing a robust standard library.

---

*Built with ❤️ and Python.*
