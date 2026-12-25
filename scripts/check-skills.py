#!/usr/bin/env python3
"""Deterministic static hygiene check for bstack skills."""

from __future__ import annotations

import argparse
import io
import json
import pathlib
import re
import subprocess
import sys
import tarfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
PROFILES_PATH = ROOT / "profiles.json"
MAX_DESC_LEN = 200
WARN_BULLETS_PER_HEADING = 8
WARN_WORDS_PER_BULLET = 60


def own_skill_dirs() -> list[pathlib.Path]:
    """Skip skills from elsewhere, which .git/info/exclude keeps out of the repo."""
    def ignored(path: pathlib.Path) -> bool:
        return subprocess.run(["git", "check-ignore", "-q", str(path)], cwd=ROOT).returncode == 0

    return sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and not ignored(p))


def parse_frontmatter(text: str, path: pathlib.Path) -> tuple[dict[str, str], str, list[str]]:
    errors: list[str] = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, [f"{path}: missing opening --- frontmatter"]
    end = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        return {}, text, [f"{path}: missing closing --- frontmatter"]

    fm: dict[str, str] = {}
    for line_no, raw in enumerate(lines[1:end], start=2):
        if not raw.strip():
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", raw)
        if not m:
            errors.append(f"{path}:{line_no}: malformed frontmatter line")
            continue
        key, val = m.group(1), m.group(2)
        if not val:
            errors.append(f"{path}:{line_no}: empty value for '{key}'")
            continue
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val_unquoted = val[1:-1]
        else:
            if ": " in val or val.endswith(":"):
                errors.append(f"{path}:{line_no}: unquoted colon in YAML scalar '{key}'")
            if val.startswith('"') or val.startswith("'"):
                errors.append(f"{path}:{line_no}: unmatched quote in '{key}'")
            val_unquoted = val
        fm[key] = val_unquoted

    if end + 1 < len(lines) and lines[end + 1].strip() != "":
        errors.append(f"{path}:{end + 2}: missing blank line after YAML frontmatter")

    body = "\n".join(lines[end + 1 :])
    return fm, body, errors


def check_markdown_structure(body: str, path: pathlib.Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    lines = body.splitlines()
    in_code = False
    bullet_count = 0
    current_heading = "<top>"

    for i, line in enumerate(lines):
        if "\u2014" in line:
            errors.append(f"{path}: em dash not allowed in skill files: {line[:80]}")

        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue

        if re.match(r"^#\s+", line):
            errors.append(f"{path}: H1 heading not allowed: {line}")

        if re.match(r"^#{2,4}\s+", line):
            if i > 0 and lines[i - 1].strip() != "" and not re.match(r"^#{2,4}\s+", lines[i - 1]):
                errors.append(f"{path}: missing blank line before heading '{line}'")
            current_heading = line
            bullet_count = 0
            continue

        if re.match(r"^- ", line):
            bullet_count += 1
            if bullet_count > WARN_BULLETS_PER_HEADING:
                warnings.append(
                    f"{path}: {bullet_count} bullets under '{current_heading}' (soft cap {WARN_BULLETS_PER_HEADING})"
                )
            if len(line.split()) > WARN_WORDS_PER_BULLET:
                warnings.append(f"{path}: {len(line.split())}-word bullet (soft cap {WARN_WORDS_PER_BULLET}): {line[:60]}")
            if not re.match(r"^- \*\*[^*]+:\*\*\s+", line):
                errors.append(f"{path}: bullet missing '- **Label:** text' format: {line[:60]}")

    return errors, warnings


def check_invocation(skill_dir: pathlib.Path, fm: dict[str, str], invocation: str | None) -> list[str]:
    """Each harness reads its own manual-only switch, so all of them must agree."""
    path = skill_dir / "agents" / "openai.yaml"
    rel = path.relative_to(ROOT)
    if not path.exists():
        return [f"{rel}: missing"]
    text = path.read_text(encoding="utf-8")
    errors = [
        f"{rel}: missing {key}"
        for key in ("display_name", "short_description")
        if not re.search(rf'^  {key}: "[^"]+"$', text, re.M)
    ]
    policy = re.search(r"^policy:\n  allow_implicit_invocation: (true|false)$", text, re.M)
    if not policy:
        return errors + [f"{rel}: missing policy.allow_implicit_invocation"]
    manual = {
        "profiles.json": invocation == "manual",
        "SKILL.md": fm.get("disable-model-invocation") == "true",
        "agents/openai.yaml": policy.group(1) == "false",
    }
    if len(set(manual.values())) > 1:
        only = ", ".join(place for place, value in manual.items() if value)
        errors.append(f"{skill_dir.relative_to(ROOT)}: manual-only in {only} but not everywhere")
    return errors


def check_skill(skill_dir: pathlib.Path, invocation: str | None) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return [f"{skill_dir}: missing SKILL.md"], warnings

    text = skill_md.read_text(encoding="utf-8")
    rel = skill_md.relative_to(ROOT)
    fm, body, fm_errors = parse_frontmatter(text, rel)
    errors.extend(fm_errors)

    name = fm.get("name", "")
    desc = fm.get("description", "")
    if name != skill_dir.name:
        errors.append(f"{rel}: frontmatter name '{name}' != directory '{skill_dir.name}'")
    if not desc:
        errors.append(f"{rel}: missing description")
    else:
        if len(desc) > MAX_DESC_LEN:
            warnings.append(f"{rel}: description is {len(desc)} chars (target <= {MAX_DESC_LEN})")
        if "\u2014" in desc:
            errors.append(f"{rel}: em dash not allowed in description")
        if not desc.startswith("Use "):
            warnings.append(f"{rel}: description does not start with 'Use '")
        if "Not " not in desc:
            warnings.append(f"{rel}: description has no 'Not ...' exclusion")

    errors.extend(check_invocation(skill_dir, fm, invocation))

    struct_errs, struct_warns = check_markdown_structure(body, rel)
    errors.extend(struct_errs)
    warnings.extend(struct_warns)

    refs_dir = skill_dir / "references"
    referenced = set(re.findall(r"`(references/[^`]+)`", body))
    for ref in sorted(referenced):
        target = skill_dir / ref
        if not target.exists():
            errors.append(f"{rel}: referenced file missing: {ref}")

    if refs_dir.exists():
        actual_refs = {f"references/{p.name}" for p in refs_dir.glob("*.md")}
        for orphan in sorted(actual_refs - referenced):
            errors.append(f"{rel}: orphaned reference not listed in body: {orphan}")
        for ref_file in sorted(refs_dir.glob("*.md")):
            ref_text = ref_file.read_text(encoding="utf-8")
            r_errs, r_warns = check_markdown_structure(ref_text, ref_file.relative_to(ROOT))
            errors.extend(r_errs)
            warnings.extend(r_warns)

    return errors, warnings


def skill_words(files: dict[str, str]) -> tuple[int, int]:
    body = sum(len(text.split()) for path, text in files.items() if path.endswith("/SKILL.md"))
    return body, sum(len(text.split()) for text in files.values()) - body


def skill_files(ref: str | None = None) -> dict[str, str]:
    if ref is None:
        return {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for d in own_skill_dirs() for p in d.rglob("*.md")}
    archive = subprocess.run(["git", "archive", ref, "skills"], cwd=ROOT, capture_output=True)
    if archive.returncode:
        raise SystemExit(f"Cannot read skills at {ref}: {archive.stderr.decode(errors='replace').strip()}")
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        return {m.name: tar.extractfile(m).read().decode("utf-8") for m in tar if m.name.endswith(".md")}


def size_report(since: str | None) -> str:
    body, references = skill_words(skill_files())
    report = f"Words: {body} in bodies, {references} in references"
    if since is None:
        return report + "."
    old_body, old_references = skill_words(skill_files(since))
    return f"{report} ({body - old_body:+d} and {references - old_references:+d} since {since})."


def readme_skills() -> set[tuple[str, str]]:
    layer, listed = "", set()
    for line in (ROOT / "README.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("### "):
            layer = line[4:].lower()
        elif match := re.match(r"\| `([a-z-]+)` \|", line):
            listed.add((match.group(1), layer))
    return listed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", metavar="REF", help="Compare the word count with this commit")
    args = parser.parse_args()
    skill_dirs = own_skill_dirs()
    all_errors: list[str] = []
    all_warnings: list[str] = []

    manifest = json.loads(PROFILES_PATH.read_text(encoding="utf-8"))
    invocations = {entry["name"]: entry["invocation"] for entry in manifest["skills"]}

    for sd in skill_dirs:
        errs, warns = check_skill(sd, invocations.get(sd.name))
        all_errors.extend(errs)
        all_warnings.extend(warns)

    actual = {sd.name for sd in skill_dirs}
    for missing in sorted(actual - invocations.keys()):
        all_errors.append(f"profiles.json: missing entry for skill '{missing}'")
    for extra in sorted(invocations.keys() - actual):
        all_errors.append(f"profiles.json: stale entry for nonexistent skill '{extra}'")

    layers = {(entry["name"], entry["layer"]) for entry in manifest["skills"]}
    if readme_skills() != layers:
        all_errors.append(f"README.md: skill tables differ from profiles.json: {sorted(readme_skills() ^ layers)}")

    portable = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    portable.pop("$schema", None)
    if portable != json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")):
        all_errors.append("plugin.json: differs from .claude-plugin/plugin.json beyond '$schema'")

    print(f"Checked {len(skill_dirs)} skills: {len(all_errors)} errors, {len(all_warnings)} warnings.")
    print(size_report(args.since))
    for e in all_errors:
        print(f"ERROR: {e}")
    for w in all_warnings:
        print(f"WARN:  {w}")
    return 1 if all_errors else 0


if __name__ == "__main__":
    sys.exit(main())
