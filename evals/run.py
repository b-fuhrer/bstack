"""Run bstack skill routing evaluations."""

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import uuid
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from providers import (
    PROVIDERS, Provider, USAGE_FIELDS,
)


EVALS_DIRECTORY = Path(__file__).resolve().parent
REPOSITORY_ROOT = EVALS_DIRECTORY.parent
DEFAULT_DATASET = EVALS_DIRECTORY / "triggers.json"


NONE = "none"
INVALID = "<invalid>"
MAX_PROVIDER_ERRORS = 3
PROVIDER_FAILURES = ("timeout", "quota", "error")
def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def skill_index():
    skills = {}
    for entry in load_json(REPOSITORY_ROOT / "profiles.json")["skills"]:
        name = entry["name"]
        path = REPOSITORY_ROOT / "skills" / name / "SKILL.md"
        body = path.read_text(encoding="utf-8-sig")
        fence, frontmatter, _ = body.split("---", 2)
        fields = dict(line.split(": ", 1) for line in frontmatter.strip().splitlines())
        description = fields["description"]
        if description.startswith('"'):
            description = json.loads(description)
        if fence.strip() or fields["name"] != name or name in skills or not description:
            raise ValueError(f"{path} has inconsistent skill frontmatter")
        skills[name] = {"description": description, "invocation": entry["invocation"], "body": body}
    skill_directories = {path.parent.name for path in (REPOSITORY_ROOT / "skills").glob("*/SKILL.md")}
    if not skills or skill_directories != skills.keys():
        raise ValueError("Manifest and skill directories disagree")
    return skills


def grouped_cases(dataset, skills):
    fields = {"trigger", "near_miss", "sibling"}
    extras = {"extra_triggers", "extra_near_misses", "extra_siblings"}
    for skill, examples in dataset.items():
        if skill not in skills:
            raise ValueError(f"Unknown dataset skill {skill!r}")
        if (not isinstance(examples, dict) or not fields <= examples.keys()
                or examples.keys() - fields - extras):
            raise ValueError(f"{skill} requires a trigger, near miss, and sibling example")
        for kind, extra in (("trigger", "extra_triggers"), ("near_miss", "extra_near_misses"),
                            ("sibling", "extra_siblings")):
            additional = examples.get(extra, [])
            if not isinstance(additional, list):
                raise ValueError(f"{skill}/{extra} must be a list")
            for index, prompt in enumerate([examples[kind], *additional], 1):
                case_id = f"{skill}/{kind}"
                if index > 1:
                    case_id += f"/{index}"
                expected = skill if kind == "trigger" else NONE
                if kind == "sibling":
                    if not isinstance(prompt, list) or len(prompt) != 2:
                        raise ValueError(f"{case_id} must be [expected_skill, prompt]")
                    expected, prompt = prompt
                yield {"id": case_id, "skill": skill, "kind": kind,
                       "expected": expected, "prompt": prompt}


def trigger_cases(skills, path=DEFAULT_DATASET):
    dataset = load_json(path)
    if not isinstance(dataset, (dict, list)) or not dataset:
        raise ValueError("Trigger dataset must be a nonempty skill map or case list")
    if isinstance(dataset, dict) and "cases" in dataset:
        if (type(dataset.get("schema_version")) is not int or dataset["schema_version"] != 1
                or dataset.get("split") != "holdout"
                or dataset.get("frozen") is not True or not isinstance(dataset["cases"], list)):
            raise ValueError("Expected a frozen holdout with schema_version 1 and a case list")
        dataset = holdout_cases(dataset["cases"])
    elif isinstance(dataset, dict):
        dataset = grouped_cases(dataset, skills)

    seen_prompts = set()
    seen_case_ids = set()
    cases = []
    for index, case in enumerate(dataset, 1):
        if not isinstance(case, dict) or case.keys() != {"id", "skill", "kind", "expected", "prompt"}:
            raise ValueError(f"Case {index} requires id, skill, kind, expected, and prompt")
        if not all(isinstance(value, str) and value.strip() for value in case.values()):
            raise ValueError(f"Case {index} fields must be nonempty strings")
        case_id, skill, kind, expected, prompt = (
            case[field] for field in ("id", "skill", "kind", "expected", "prompt")
        )
        if case_id in seen_case_ids or prompt in seen_prompts:
            raise ValueError(f"{case_id} has a duplicate ID or prompt")
        if ((skill not in skills and (skill, kind) != (NONE, "near_miss"))
                or kind not in {"trigger", "near_miss", "sibling"}):
            raise ValueError(f"{case_id} has an unknown skill or case kind")
        if (kind == "trigger" and expected != skill
                or kind == "near_miss" and expected != NONE
                or kind == "sibling" and (expected not in skills or expected == skill)):
            raise ValueError(f"{case_id} has an invalid expected label for {kind}")
        seen_case_ids.add(case_id)
        seen_prompts.add(prompt)
        cases.append(case)
    if not cases:
        raise ValueError("Trigger dataset must contain at least one case")
    if path.resolve() == DEFAULT_DATASET.resolve() and {case["skill"] for case in cases} != skills.keys():
        raise ValueError("Default trigger dataset must cover every skill in profiles.json")
    return cases


def holdout_cases(cases):
    for index, case in enumerate(cases, 1):
        if not isinstance(case, dict) or case.keys() != {"id", "expected", "prompt"}:
            raise ValueError(f"Holdout case {index} requires id, expected, and prompt")
        expected = case["expected"]
        yield {**case, "skill": expected, "kind": "near_miss" if expected == NONE else "trigger"}


def router_prompt(skills, prompt):
    index = "\n".join(
        f"- {name} ({skill['invocation']}): {skill['description']}"
        for name, skill in skills.items()
    )
    return (
        "Classify the request using the skill index below. Choose the most specific applicable "
        "skill when general working or engineering principles also apply. An explicit-only skill "
        "requires the user to request its method. Choose an offer-once skill when explicitly "
        "requested or when its offer criteria apply. Choose none if no listed skill applies. "
        'Do not perform the request or use tools. Return only a JSON object such as {"skill":"none"}.'
        f"\n\nSkill index\n{index}\n\nRequest\n{prompt}"
    )


def sha256_12(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def predict(response, labels):
    if isinstance(response, str):
        try:
            answer = json.loads(response)
        except json.JSONDecodeError:
            return INVALID
        if (isinstance(answer, dict) and list(answer) == ["skill"]
                and isinstance(answer["skill"], str) and answer["skill"] in labels):
            return answer["skill"]
    return INVALID


def fraction(count, total):
    return count / total if total else None


def usage_metrics(rows):
    totals = {}
    for field in (*USAGE_FIELDS, "est_cost_usd"):
        reported_values = [row[field] for row in rows if row.get(field) is not None]
        complete_cost = len(reported_values) == len(rows)
        totals[field] = sum(reported_values) if reported_values and (field in USAGE_FIELDS or complete_cost) else None
    return totals


def summary_usage(rows, passes):
    totals = usage_metrics(rows)
    cost = totals["est_cost_usd"]
    return {
        "total_input_tokens": totals["input_tokens"],
        "total_cached_tokens": totals["cached_input_tokens"],
        "total_output_tokens": totals["output_tokens"],
        "est_cost_usd": cost,
        "est_cost_per_pass_usd": fraction(cost, passes) if cost is not None else None,
    }


def wilson_95(correct, total):
    if not total:
        return None
    rate = correct / total
    z_score_95 = 1.959963984540054
    squared_z_score = z_score_95 ** 2
    scale = 1 + squared_z_score / total
    center = (rate + squared_z_score / (2 * total)) / scale
    uncertainty = (rate * (1 - rate) / total + (z_score_95 / (2 * total)) ** 2) ** 0.5
    margin = z_score_95 * uncertainty / scale
    return [max(0.0, center - margin), min(1.0, center + margin)]


def trigger_metrics(rows, skills, selected, repeats):
    predictions_by_expected_label = {}
    trials_by_prompt = {case["id"]: [] for case in selected}
    by_skill = {case["skill"]: {"correct": 0, "total": 0} for case in selected}
    for row in rows:
        predictions_by_expected_label.setdefault(row["expected"], Counter())[row["predicted"]] += 1
        trials_by_prompt[row["prompt_id"]].append(row)
        skill_counts = by_skill[row["skill"]]
        skill_counts["correct"] += row["passed"]
        skill_counts["total"] += 1

    by_prompt = {}
    agreed_total = valid_total = 0
    for case in selected:
        trials = trials_by_prompt[case["id"]]
        predictions = Counter(row["predicted"] for row in trials if row["predicted"] != INVALID)
        correct_trials = sum(row["passed"] for row in trials)
        valid_predictions = sum(predictions.values())
        agreement = None
        if valid_predictions > 1:
            most_common_count = max(predictions.values())
            agreement = most_common_count / valid_predictions
            agreed_total += most_common_count
            valid_total += valid_predictions
        by_prompt[case["id"]] = {
            "expected": case["expected"], "correct": correct_trials, "total": len(trials),
            "accuracy": fraction(correct_trials, len(trials)), "consistency": agreement,
            "predictions": predictions,
        }
    misses = [
        f"{prompt_id}: expected {result['expected']}, got "
        + ", ".join(f"{label} x{count}" for label, count in Counter(
            row["predicted"] for row in trials_by_prompt[prompt_id] if not row["passed"]).items())
        + (f" ({result['correct']}/{result['total']} correct)" if result["total"] > 1 else "")
        for prompt_id, result in by_prompt.items() if result["correct"] < result["total"]
    ]
    correct = sum(row["passed"] for row in rows)
    true_positives = sum(predictions_by_expected_label.get(name, {}).get(name, 0) for name in skills)
    planned = len(selected) * repeats
    return {
        "prompt_count": len(selected), "repeats": repeats, "planned_trials": planned,
        "trials": len(rows), "stopped_early": len(rows) < planned, "correct": correct,
        "provider_errors": sum(bool(row["error"]) for row in rows),
        "invalid_predictions": sum(row["predicted"] == INVALID for row in rows),
        "malformed_predictions": sum(not row["error"] and row["predicted"] == INVALID for row in rows),
        "accuracy": fraction(correct, len(rows)), "wilson_95": wilson_95(correct, len(rows)),
        "precision": fraction(true_positives, sum(row["predicted"] in skills for row in rows)),
        "recall": fraction(true_positives, sum(row["expected"] in skills for row in rows)),
        "consistency": fraction(agreed_total, valid_total),
        "consistency_trials": valid_total,
        "misses": misses, "by_skill": by_skill, "by_prompt": by_prompt,
        "confusion_matrix": {"labels": [*skills, NONE, INVALID], "expected_by_predicted": predictions_by_expected_label},
        **summary_usage(rows, correct),
    }


def neutral_path(path):
    return not path.is_relative_to(REPOSITORY_ROOT) and not any(
        word in path.name.lower() for word in ("eval", "test", "outcome", "judge")
    )


def make_workspace():
    temporary_roots = [Path(tempfile.gettempdir())]
    if os.name == "nt":
        local_appdata = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        windows_root = Path(os.environ.get("SystemRoot", "C:/Windows"))
        temporary_roots.extend([local_appdata / "Temp", windows_root / "Temp"])
    else:
        temporary_roots.append(Path("/tmp"))
    for temporary_root in dict.fromkeys(path.resolve() for path in temporary_roots):
        if not neutral_path(temporary_root):
            continue
        while True:
            try:
                workspace = Path(tempfile.mkdtemp(prefix="bstack-work-", dir=temporary_root))
            except OSError:
                break
            if neutral_path(workspace):
                return workspace
            workspace.rmdir()
    raise OSError("No writable temporary directory with a neutral path outside the repository")


@contextmanager
def temporary_workspace(keep=False):
    workspace = make_workspace()
    try:
        yield workspace
    finally:
        if not keep:
            remove_workspace(workspace)


def remove_workspace(workspace):
    cleanup_options = {}
    if os.name == "nt":
        error_handler_parameter = "onexc" if sys.version_info >= (3, 12) else "onerror"
        cleanup_options[error_handler_parameter] = retry_readonly_unlink
    try:
        shutil.rmtree(workspace, **cleanup_options)
    except OSError as cleanup_error:
        shutil.rmtree(workspace, ignore_errors=True)
        print(f"Warning: could not fully remove {workspace}: {cleanup_error}", file=sys.stderr, flush=True)


def retry_readonly_unlink(operation, path, error):
    if isinstance(error, tuple):
        error = error[1]
    if operation is os.unlink and isinstance(error, PermissionError) and not os.path.islink(path):
        mode = os.stat(path).st_mode
        if not mode & stat.S_IWRITE:
            os.chmod(path, mode | stat.S_IWRITE)
            operation(path)
            return
    raise error


def triggers(args, skills, selected, provider, record):
    planned = len(selected) * args.repeats
    workers = min(args.workers, planned)
    trials = ((case, repeat) for repeat in range(1, args.repeats + 1) for case in selected)
    rows = []
    errors = 0
    with temporary_workspace() as workspace, concurrent.futures.ThreadPoolExecutor(workers) as pool:
        def run_case(case, repeat):
            invocation, _ = provider.invoke(router_prompt(skills, case["prompt"]), workspace, 120)
            label = INVALID if invocation["error"] else predict(invocation["response"], [*skills, NONE])
            case_id = case["id"]
            trial_id = f"{case_id}#{repeat}" if args.repeats > 1 else case_id
            return {"type": "trigger", "provider": args.provider, **invocation, **case,
                    "id": trial_id, "prompt_id": case_id, "repeat": repeat,
                    "predicted": label, "passed": label == case["expected"]}

        pending = {pool.submit(run_case, *next(trials)) for _ in range(workers)}
        try:
            while pending:
                finished, pending = concurrent.futures.wait(
                    pending, return_when=concurrent.futures.FIRST_COMPLETED
                )
                for future in finished:
                    row = future.result()
                    record(row)
                    rows.append(row)
                    errors += bool(row["error"])
                    print(f"[{len(rows)}/{planned}] {row['id']}: {row['predicted']}", flush=True)
                if errors >= MAX_PROVIDER_ERRORS:
                    continue
                for _ in finished:
                    trial = next(trials, None)
                    if trial is not None:
                        pending.add(pool.submit(run_case, *trial))
        except BaseException:
            for future in pending:
                future.cancel()
            raise
    return trigger_metrics(rows, skills, selected, args.repeats)


def validate_evals(skills):
    trigger_cases(skills, DEFAULT_DATASET)
    holdout_path = DEFAULT_DATASET.with_name("triggers_holdout.json")
    holdout = load_json(holdout_path)
    if not isinstance(holdout, dict) or "cases" not in holdout:
        raise ValueError(f"{holdout_path}: expected a frozen holdout")
    trigger_cases(skills, holdout_path)


def positive_int(value):
    count = int(value)
    if count < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return count


def repo_commit():
    try:
        git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPOSITORY_ROOT, capture_output=True,
                             text=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return git.stdout.strip() if git.returncode == 0 else None


def evidence_recorder(file, models):
    """Append each row to the evidence file and remember every real resolved model."""
    def record(row):
        if row.get("model") and row["model"] != "<synthetic>":
            models.add(row["model"])
        file.write(json.dumps(row, ensure_ascii=False) + "\n")
        file.flush()
    return record


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="task", required=True)
    trigger_parser = subparsers.add_parser("triggers")
    trigger_parser.add_argument("--provider", choices=PROVIDERS)
    trigger_parser.add_argument("--provider-cmd", help="Custom command that reads stdin and writes stdout")
    trigger_parser.add_argument("--model", help="Provider model override (required for live openai-compat)")
    trigger_parser.add_argument("--workers", type=positive_int, default=6, help="Concurrent trigger requests")
    trigger_parser.add_argument("--skill", help="Run the cases grouped under this skill")
    trigger_parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET, help="Trigger dataset JSON")
    trigger_parser.add_argument("--repeats", type=positive_int, default=1, help="Independent calls per prompt")
    trigger_parser.add_argument("--dry-run", action="store_true")
    return parser, trigger_parser


def select_trigger_cases(args, skills, cases):
    if args.skill and args.skill not in skills:
        raise ValueError(f"Unknown skill {args.skill!r}")
    selected = [case for case in cases if not args.skill or case["skill"] == args.skill]
    if not selected:
        raise ValueError(f"No cases for {args.skill!r} in {args.dataset}")
    return selected


def print_trigger_dry_run(args, cases, selected):
    for name in (args.provider,) if args.provider else PROVIDERS:
        plan = Provider(name, args.task, args.model, args.provider_cmd, dry_run=True)
        print(json.dumps(plan.describe()))
    covered_skills = len({case["skill"] for case in cases} - {NONE})
    print(f"Validated {len(cases)} prompts across {covered_skills} skills. "
          f"Selected {len(selected)} x {args.repeats} repeats.")


def run_trigger_command(args, skills, trigger_parser):
    if not args.dry_run and not args.provider:
        trigger_parser.error("--provider is required for a live run")
    if args.provider_cmd and args.provider != "custom":
        trigger_parser.error("--provider-cmd requires --provider custom")
    cases = trigger_cases(skills, args.dataset)
    selected = select_trigger_cases(args, skills, cases)
    if args.dry_run:
        print_trigger_dry_run(args, cases, selected)
        return 0
    provider = Provider(args.provider, args.task, args.model, args.provider_cmd)
    date = datetime.now(timezone.utc).isoformat()
    commit = repo_commit()
    evidence_directory = EVALS_DIRECTORY / ".runs" / f"{args.task}-{args.provider}-{uuid.uuid4().hex[:12]}"
    evidence_directory.mkdir(parents=True)
    print(f"Evidence directory {evidence_directory}", flush=True)
    models = set()
    with (evidence_directory / "evidence.jsonl").open("w", encoding="utf-8") as file:
        metrics = triggers(args, skills, selected, provider, evidence_recorder(file, models))
        metrics["dataset"] = str(args.dataset.resolve())
        metrics["prompts_sha256"] = sha256_12(json.dumps([[case["prompt"], case["expected"]] for case in selected]))
        metrics["router_sha256"] = sha256_12(router_prompt(skills, ""))
    resolved_models = sorted(models)
    summary = {
        "run_id": evidence_directory.name, "date": date, "commit": commit, "task": args.task,
        "provider": args.provider, "cli_version": provider.cli_version,
        "requested_model": args.model, "model": resolved_models[0] if resolved_models else None,
        "models": resolved_models, **metrics,
    }
    (evidence_directory / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    console_summary = {key: value for key, value in summary.items() if key not in {"confusion_matrix", "by_prompt"}}
    print(json.dumps(console_summary, indent=2))
    return 1 if summary["provider_errors"] else 0


def main(argv=None):
    parser, trigger_parser = build_parser()
    args = parser.parse_args(argv)
    try:
        skills = skill_index()
        validate_evals(skills)
        return run_trigger_command(args, skills, trigger_parser)
    except KeyboardInterrupt:
        return 130
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
