"""Check offline that the runner counts real loads and nothing else."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import run

SKILLS = run.skill_descriptions()


def state():
    return {"loaded": [], "calls": {}, "steps": 0, "valid": False, "done": False, "reply": ""}


def feed(agent, *events):
    result = state()
    for event in events:
        agent.read(event, result, SKILLS)
    return result


def claude_call(name, error=False):
    use = {"type": "tool_use", "id": "1", "name": "Skill", "input": {"skill": f"bstack:{name}"}}
    answer = {"type": "tool_result", "tool_use_id": "1", "is_error": error}
    return [{"type": "assistant", "message": {"content": [use]}}, {"type": "user", "message": {"content": [answer]}}]


def codex_read(command, exit_code):
    return {"type": "item.completed", "item": {"type": "command_execution", "command": command, "exit_code": exit_code}}


def helium_read(path, status="DONE"):
    step = {"step_type": "tool", "state": status, "tool_info": {"parameters": {"Path": path}}}
    return {"event": "step_update", "step_update": step}


class Selftest(unittest.TestCase):
    def test_claude_counts_confirmed_calls_only(self):
        self.assertEqual(feed(run.Claude(), *claude_call("audit"))["loaded"], ["audit"])
        self.assertEqual(feed(run.Claude(), *claude_call("audit", error=True))["loaded"], [])
        self.assertEqual(feed(run.Claude(), claude_call("audit")[0])["loaded"], [])

    def test_claude_session_must_offer_every_skill(self):
        names = [f"bstack:{name}" for name in SKILLS]
        start = {"type": "system", "subtype": "init", "skills": names}
        self.assertTrue(feed(run.Claude(), start)["valid"])
        self.assertFalse(feed(run.Claude(), {**start, "skills": names[1:]})["valid"])

    def test_codex_counts_successful_reads_only(self):
        read = "Get-Content .agents\\skills\\audit\\SKILL.md"
        self.assertEqual(feed(run.Codex(), codex_read(read, 0))["loaded"], ["audit"])
        self.assertEqual(feed(run.Codex(), codex_read(read, 1))["loaded"], [])
        self.assertEqual(feed(run.Codex(), codex_read("ls skills/audit", 0))["loaded"], [])

    def test_antigravity_counts_finished_reads_only(self):
        path = "C:\\Users\\me\\.gemini\\config\\skills\\audit\\SKILL.md"
        self.assertEqual(feed(run.Antigravity(), helium_read(path))["loaded"], ["audit"])
        self.assertEqual(feed(run.Antigravity(), helium_read(path, "ACTIVE"))["loaded"], [])

    def test_sessions_are_never_told_about_skills(self):
        for agent in (run.Claude(), run.Codex()):
            command, stdin = agent.command("How are you?", SKILLS)
            self.assertEqual(stdin, "How are you?")
            self.assertFalse({"--append-system-prompt", "--system-prompt", "--disable-slash-commands"} & set(command))

    def test_the_rule_names_no_skill(self):
        self.assertFalse([name for name in SKILLS if name in run.RULE])

    def test_bad_sets_are_rejected(self):
        good = run.load_json(run.SETS["tuning"])
        named = {**good, "audit": {**good["audit"], "load": "Use the audit skill on this."}}
        missing = {name: entry for name, entry in good.items() if name != "audit"}
        for data in (named, missing):
            path = Path(tempfile.mkdtemp()) / "cases.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                run.load_cases(path, SKILLS)

    def test_a_session_that_never_started_is_no_result(self):
        agent = run.Claude()
        case = {"skill": "audit", "kind": "skip", "prompt": "Hi", "files": {}}
        silent = [run.sys.executable, "-c", "print('not signed in')"]
        with patch.object(agent, "command", return_value=(silent, "")):
            self.assertIsNone(run.run_session(agent, case, SKILLS)["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
