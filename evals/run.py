"""Send ordinary requests to fresh agent sessions and record which skills they load on their own."""

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETS = {"tuning": ROOT / "evals/cases.json", "holdout": ROOT / "evals/holdout.json"}
RUNS = ROOT / "evals/.runs"
STEP_LIMIT = 8  # Skills load at the start of a task. After this many other tool calls the session is stopped.
TIMEOUT_SECONDS = 150
# The one instruction bstack asks users to add. Every session gets it as its workspace instruction file.
RULE = next(line for line in (ROOT / "AGENTS.md.template").read_text(encoding="utf-8").splitlines()
            if line.startswith("Load every skill"))
# Tools that reach other sessions, accounts or schedules
BLOCKED_TOOLS = ("Artifact,ArtifactComments,ArtifactData,CronCreate,CronDelete,PushNotification,"
                 "RemoteTrigger,SavePlugin,ScheduleWakeup,SendMessage")


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def skill_descriptions(root=ROOT):
    skills = {}
    for entry in load_json(root / "profiles.json")["skills"]:
        text = (root / "skills" / entry["name"] / "SKILL.md").read_text(encoding="utf-8")
        value = re.search(r"^description: (.+)$", text, re.M).group(1)
        skills[entry["name"]] = json.loads(value) if value.startswith('"') else value
    return skills


def load_cases(path, skills):
    """Two requests per skill: one that should load it and a similar one that should not."""
    data = load_json(path)
    if data.keys() != skills.keys():
        raise ValueError(f"{path}: needs exactly the skills in profiles.json")
    cases = []
    for skill, entry in data.items():
        if not {"load", "skip"} <= entry.keys() <= {"load", "skip", "files"}:
            raise ValueError(f"{path}: {skill} needs load and skip, plus optional files")
        for kind in ("load", "skip"):
            prompt = entry[kind]
            if re.search(r"\bskills?\b", prompt, re.I) or ("-" in skill and skill in prompt.lower()):
                raise ValueError(f"{path}: {skill}/{kind} names a skill")
            cases.append({"skill": skill, "kind": kind, "prompt": prompt, "files": entry.get("files", {})})
    if len({case["prompt"] for case in cases}) != len(cases):
        raise ValueError(f"{path}: duplicate request")
    return cases


def skill_in_path(text, skills):
    return [name for name in skills if re.search(rf"[\\/]{name}[\\/]+SKILL\.md", text)]


class Claude:
    """Claude Code with this repo as its only plugin and no personal settings."""

    def __init__(self, model="claude-sonnet-5-6", effort="medium"):
        self.model, self.effort = model, effort
        self.cli = shutil.which("claude")

    def command(self, prompt, skills):
        return [self.cli, "-p", "--verbose", "--output-format", "stream-json", "--setting-sources", "project",
                "--strict-mcp-config", "--no-chrome", "--no-session-persistence", "--plugin-dir", str(ROOT),
                "--disallowedTools", BLOCKED_TOOLS, "--model", self.model, "--effort", self.effort], prompt

    def prepare(self, workspace, skills):
        pass

    def read(self, event, state, skills):
        if event.get("parent_tool_use_id"):
            return
        kind = event.get("type")
        if kind == "system" and event.get("subtype") == "init":
            offered = {name.removeprefix("bstack:") for name in event["skills"] if name.startswith("bstack:")}
            state["valid"] = offered == set(skills)
        elif kind in ("assistant", "user") and isinstance(event["message"]["content"], list):
            for block in event["message"]["content"]:
                if block["type"] == "tool_use":
                    name = str(block["input"].get("skill", "")).removeprefix("bstack:")
                    if block["name"] == "Skill" and name in skills:
                        state["calls"][block["id"]] = name
                    else:
                        state["steps"] += 1
                elif block["type"] == "tool_result" and not block.get("is_error"):
                    if block["tool_use_id"] in state["calls"]:
                        state["loaded"].append(state["calls"][block["tool_use_id"]])
        elif kind == "result":
            state["reply"] = str(event.get("result") or "")
            state["done"] = not event.get("is_error")


class Codex:
    """Codex with the skills in the workspace and the global copies switched off."""

    def __init__(self, model="gpt-6.2-sol", effort="medium"):
        self.model, self.effort = model, effort
        self.cli = shutil.which("codex")
        self.home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))

    def command(self, prompt, skills):
        paths = {(root / name / "SKILL.md").resolve() for name in skills
                 for root in (Path.home() / ".agents/skills", self.home / "skills") if (root / name).exists()}
        disabled = ",".join("{path=" + json.dumps(path.as_posix()) + ",enabled=false}" for path in sorted(paths))
        sandbox = ["-c", 'windows.sandbox="elevated"'] if os.name == "nt" else []
        return [self.cli, "exec", "-c", f"skills.config=[{disabled}]", *sandbox, "--ignore-user-config",
                "--no-read-memories", "--no-subagents", "--disable", "omit_skill_descriptions",
                "--disable", "plugins", "--disable", "apps", "--web-search", "disabled", "--json",
                "--skip-git-repo-check", "-s", "read-only", "-m", self.model, "--effort", self.effort, "-"], prompt

    def prepare(self, workspace, skills):
        shutil.copytree(ROOT / "skills", workspace / ".agents/skills")

    def read(self, event, state, skills):
        if event["type"] == "thread.started":
            state["thread"] = event["thread_id"]
        elif event["type"] == "item.completed":
            item = event["item"]
            if item["type"] == "command_execution":
                names = skill_in_path(item["command"], skills)
                if names and item["exit_code"] == 0:
                    state["loaded"] += names
                state["steps"] += not names
            elif item["type"] == "agent_message":
                state["reply"] = item["text"]
        elif event["type"] == "turn.completed":
            state["done"] = True

    def confirm(self, state, skills):
        """The session log must show every current description exactly once."""
        log = next((self.home / "sessions").glob(f"**/*-{state.get('thread')}.jsonl"), None)
        messages = [line for line in log.read_text(encoding="utf-8").splitlines()
                    if json.loads(line)["type"] == "response_item"] if log else []
        text = "\n".join(messages)
        state["valid"] = all(
            text.count(json.dumps(f"- {name}: {description} (file: ", ensure_ascii=False)[1:-1]) == 1
            for name, description in skills.items())


class Antigravity:
    """Antigravity with the globally linked skills, which must match this checkout."""

    def __init__(self, model="gemini-helium", effort="medium"):
        self.model = f"{model}-{effort}"
        self.cli = os.environ.get("AGY_CLI") or shutil.which("agy")

    def command(self, prompt, skills):
        live = Path.home() / ".gemini/config/skills"
        for name in skills:
            if (live / name / "SKILL.md").read_text("utf-8") != (ROOT / "skills" / name / "SKILL.md").read_text("utf-8"):
                raise ValueError(f"{live / name} differs from this checkout")
        return [self.cli, "-p", prompt, "--output-format", "stream-json", "--model", self.model], ""

    def prepare(self, workspace, skills):
        pass

    def read(self, event, state, skills):
        if event["event"] == "init":
            state["valid"] = event["init"]["model"] == self.model
        elif event["event"] == "step_update":
            step = event["step_update"]
            if step.get("step_type") == "tool" and step["state"] == "DONE":
                names = skill_in_path(json.dumps(step.get("tool_info", {}).get("parameters", {})), skills)
                state["loaded"] += names
                state["steps"] += not names
        elif event["event"] == "result":
            state["reply"] = event["result"].get("response", "")
            state["done"] = event["result"].get("status") != "ERROR"


AGENTS = {"sonnet": Claude, "sol": Codex, "helium": Antigravity}


def stop(process):
    if process.poll() is None:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True)
        else:
            process.kill()


def run_session(agent, case, skills, rule=RULE):
    state = {"loaded": [], "calls": {}, "steps": 0, "valid": False, "done": False, "reply": ""}
    environment = {key: value for key, value in os.environ.items() if key not in ("CLAUDECODE", "CLAUDE_CONFIG_DIR")}
    workspace = Path(tempfile.mkdtemp(prefix="work-"))
    started = time.monotonic()
    end = "finished"
    try:
        agent.prepare(workspace, skills)
        files = dict(case["files"])
        for name in ("CLAUDE.md", "AGENTS.md") if rule else ():
            files[name] = f"{rule}\n{files.get(name, '')}"
        for name, content in files.items():
            path = workspace / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        command, stdin = agent.command(case["prompt"], skills)
        process = subprocess.Popen(command, cwd=workspace, env=environment, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                   text=True, encoding="utf-8", errors="replace")
        timer = threading.Timer(TIMEOUT_SECONDS, stop, [process])
        timer.start()
        try:
            process.stdin.write(stdin)
            process.stdin.close()
            for line in process.stdout:
                if not line.startswith("{"):
                    continue
                agent.read(json.loads(line), state, skills)
                if case["skill"] in state["loaded"]:
                    end = "loaded"
                    break
                if state["steps"] >= STEP_LIMIT:
                    end = "step limit"
                    break
        finally:
            timer.cancel()
            stop(process)
            process.wait()
        if hasattr(agent, "confirm"):
            agent.confirm(state, skills)
    finally:
        shutil.rmtree(workspace, ignore_errors=True)
    if end == "finished" and not state["done"]:
        end = "timeout" if time.monotonic() - started >= TIMEOUT_SECONDS else "error"
    loaded = list(dict.fromkeys(state["loaded"]))
    observed = state["valid"] and end not in ("error", "timeout")
    correct = (case["skill"] in loaded) == (case["kind"] == "load")
    return {"skill": case["skill"], "kind": case["kind"], "ok": correct if observed else None,
            "loaded": loaded, "end": end if state["valid"] else f"invalid, {end}",
            "seconds": round(time.monotonic() - started), "prompt": case["prompt"], "reply": state["reply"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", choices=AGENTS)
    parser.add_argument("--effort", choices=("low", "medium", "high"), default="medium")
    parser.add_argument("--without-rule", action="store_true", help="Leave out the instruction to load fitting skills")
    parser.add_argument("--set", choices=SETS, default="tuning")
    parser.add_argument("--skill", action="append", help="Only this skill's two requests. Repeatable.")
    parser.add_argument("--kind", choices=("load", "skip"))
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--label", default="", help="Note stored with every row, such as a description variant")
    args = parser.parse_args()

    skills = skill_descriptions()
    cases = [case for case in load_cases(SETS[args.set], skills)
             if (not args.skill or case["skill"] in args.skill) and args.kind in (None, case["kind"])]
    RUNS.mkdir(exist_ok=True)
    output = RUNS / f"{args.set}-{args.agent}-{time.strftime('%Y%m%d-%H%M%S')}-{os.getpid()}.jsonl"
    failures = 0

    def trial(case):
        if failures >= 3:
            return None
        return run_session(AGENTS[args.agent](effort=args.effort), case, skills, "" if args.without_rule else RULE)

    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool, output.open("w", encoding="utf-8") as file:
        for future in concurrent.futures.as_completed([pool.submit(trial, case) for case in cases * args.repeats]):
            row = future.result()
            if row is None:
                continue
            failures += row["ok"] is None
            file.write(json.dumps({"agent": args.agent, "set": args.set, "label": args.label,
                                   "effort": args.effort, "rule": not args.without_rule, "description": skills[row["skill"]], **row}, ensure_ascii=False) + "\n")
            file.flush()
            mark = {True: "ok   ", False: "WRONG", None: "ERROR"}[row["ok"]]
            print(f"{mark} {row['skill']}/{row['kind']}: {', '.join(row['loaded']) or '-'} "
                  f"({row['end']}, {row['seconds']} s)", flush=True)
    print(output)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
