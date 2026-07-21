import argparse
import sys

from .cloner import Cloner
from .exceptions import ClonerError


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Clone all text files from a directory into a single output file."
    )
    parser.add_argument(
        "input_dir",
        help="Path to the input directory (must exist)."
    )
    parser.add_argument(
        "output_file",
        help="Path to the output file (must already exist)."
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        cloner = Cloner(args.input_dir, args.output_file)
        cloner.clone()
        print(f"Successfully cloned data from '{args.input_dir}' into '{args.output_file}'.")
    except ClonerError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()