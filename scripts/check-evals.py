"""Validate trigger datasets offline."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
from run import skill_index, validate_evals


def main():
    try:
        validate_evals(skill_index())
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(f"Eval validation failed: {exc}", file=sys.stderr)
        return 1
    print("Validated both trigger datasets.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
