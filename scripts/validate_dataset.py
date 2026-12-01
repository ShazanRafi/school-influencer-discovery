import argparse
import json
import sys
from pathlib import Path

from pydantic import ValidationError

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.schema import SourceDataset


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate an authorized discovery dataset without making network calls."
    )
    parser.add_argument("dataset", type=Path)
    args = parser.parse_args()
    try:
        dataset = SourceDataset.model_validate_json(
            args.dataset.read_text(encoding="utf-8")
        )
    except (OSError, UnicodeError, ValidationError) as error:
        parser.error(str(error))
    print(
        json.dumps(
            {
                "valid": True,
                "source_mode": dataset.source_mode,
                "source_phrase": dataset.source_phrase,
                "posts": len(dataset.posts),
                "comment_records": sum(len(post.commenters) for post in dataset.posts),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
