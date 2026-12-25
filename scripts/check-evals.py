"""Validate both request sets offline."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import run


def main():
    try:
        skills = run.skill_descriptions()
        prompts = [case["prompt"] for path in run.SETS.values() for case in run.load_cases(path, skills)]
        if len(set(prompts)) != len(prompts):
            raise ValueError("the two sets share a request")
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f"Eval validation failed: {error}", file=sys.stderr)
        return 1
    print(f"Validated {len(prompts)} requests in {len(run.SETS)} sets.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
