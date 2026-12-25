"""Command-line adapter for the deterministic incident workflow."""
import argparse
import json
from pathlib import Path
import sys

from incident import build_report


def main() -> int:
    parser = argparse.ArgumentParser(description="Classify synthetic incident telemetry")
    parser.add_argument(
        "path", type=Path, nargs="?",
        default=Path(__file__).parent / "fixtures" / "telemetry.json",
    )
    args = parser.parse_args()
    try:
        payload = json.loads(args.path.read_text(encoding="utf-8"))
        report = build_report(payload)
    except (OSError, ValueError) as exc:
        print(f"Invalid telemetry: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
