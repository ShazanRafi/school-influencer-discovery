import argparse
import sys
from pathlib import Path

from pydantic import ValidationError

from backend.exports import to_csv_bytes, to_json_bytes
from backend.graph.workflow import run_discovery
from backend.schema import SourceDataset


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Rank commenters from authorized, user-supplied LinkedIn data."
    )
    parser.add_argument("--phrase", required=True, help="Phrase the supplied data was collected for")
    parser.add_argument("--dataset", required=True, type=Path, help="Path to source JSON")
    parser.add_argument("--output", type=Path, help="Optional path for JSON or CSV results")
    parser.add_argument(
        "--confirm-authorized",
        action="store_true",
        help="Confirm real data was obtained and may be processed lawfully.",
    )
    args = parser.parse_args()

    try:
        if args.output is not None and args.output.suffix.casefold() not in {
            ".json",
            ".csv",
        }:
            raise ValueError("Output path must end in .json or .csv.")
        if args.output is not None and not args.output.parent.is_dir():
            raise ValueError("Output directory does not exist.")
        if args.dataset.stat().st_size > 5 * 1024 * 1024:
            raise ValueError("Dataset must be 5 MB or smaller.")
        dataset = SourceDataset.model_validate_json(
            args.dataset.read_text(encoding="utf-8")
        )
        if dataset.source_mode != "synthetic_test" and not args.confirm_authorized:
            raise ValueError(
                "Pass --confirm-authorized only after verifying lawful access to the data."
            )
        result = run_discovery(
            args.phrase,
            dataset.model_dump(mode="json"),
        )
    except (OSError, UnicodeError, ValidationError, ValueError, RuntimeError) as error:
        print(f"Discovery failed: {error}", file=sys.stderr)
        return 2

    if args.output is None:
        print(to_json_bytes(result).decode("utf-8"))
    elif args.output.suffix.casefold() == ".json":
        args.output.write_bytes(to_json_bytes(result) + b"\n")
    elif args.output.suffix.casefold() == ".csv":
        args.output.write_bytes(to_csv_bytes(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
