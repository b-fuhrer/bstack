"""Verify the offline trigger harness."""

import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.error import URLError

import providers
import run


HOLDOUT = {"id": "blind-01", "skill": "debugging", "kind": "near_miss",
           "expected": "none", "prompt": "What is the plural of invoice?"}



class Selftest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills = run.skill_index()


    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.scratch = Path(directory.name)
        self.holdout = self.write_json("holdout.json", [HOLDOUT])


    def write_json(self, name, value):
        path = self.scratch / name
        path.write_text(json.dumps(value), encoding="utf-8")
        return path


    def cli(self, *args, status=0):
        with patch.object(run, "EVALS_DIRECTORY", self.scratch), patch.object(run, "skill_index", return_value=self.skills), \
             patch.object(run, "validate_evals"), \
             redirect_stdout(io.StringIO()) as output:
            self.assertEqual(run.main(args), status)
        return output.getvalue().splitlines()


    def evidence_directory(self, lines):
        return Path(lines[0].removeprefix("Evidence directory "))


    def read_evidence(self, directory):
        return [json.loads(line) for line in
                (directory / "evidence.jsonl").read_text(encoding="utf-8").splitlines()]


    def live_triggers(self, *args, status=0):
        lines = self.cli("triggers", "--dataset", str(self.holdout),
                         "--workers", "1", *args, status=status)
        directory = self.evidence_directory(lines)
        return run.load_json(directory / "summary.json"), self.read_evidence(directory)


    def test_opencode_executable_lookup_checks_both_names(self):
        calls = []

        def which(name):
            calls.append(name)
            return "opencode-cli-path" if name == "opencode-cli" else None

        with patch.object(providers.shutil, "which", side_effect=which):
            self.assertEqual(providers.provider_executable("opencode"), "opencode-cli-path")
        self.assertEqual(calls, ["opencode", "opencode-cli"])


    def test_run_command_isolates_provider_skill_discovery(self):
        (self.scratch / ".codex").mkdir()
        (self.scratch / ".codex" / "auth.json").write_text("stub-auth", encoding="utf-8")
        captured = {}

        def fake_run(command, **kwargs):
            environment = kwargs["env"]
            if "OPENCODE_CONFIG_DIR" in environment:
                config_directory = Path(environment["OPENCODE_CONFIG_DIR"])
                captured["opencode"] = {
                    "config": config_directory,
                    "exists": config_directory.is_dir(),
                    "claude_skills": environment.get("OPENCODE_DISABLE_CLAUDE_CODE_SKILLS"),
                    "external_skills": environment.get("OPENCODE_DISABLE_EXTERNAL_SKILLS"),
                }
            else:
                codex_home = Path(environment["CODEX_HOME"])
                captured["codex"] = {
                    "home": codex_home,
                    "exists": codex_home.is_dir(),
                    "files": sorted(path.name for path in codex_home.iterdir()),
                    "content": (codex_home / "auth.json").read_text(encoding="utf-8"),
                }
            return SimpleNamespace(returncode=0, stdout="", stderr="")

        with patch.object(providers.Path, "home", return_value=self.scratch), \
             patch.object(providers.subprocess, "run", side_effect=fake_run):
            providers.run_command(["opencode", "run"], self.scratch, 5, "prompt")
            providers.run_command([str(self.scratch / "opencode-cli.exe"), "run"],
                                  self.scratch, 5, "prompt")
            providers.run_command(["codex", "exec"], self.scratch, 5, "prompt")
        self.assertTrue(captured["opencode"]["exists"])
        self.assertEqual(captured["opencode"]["claude_skills"], "1")
        self.assertEqual(captured["opencode"]["external_skills"], "1")
        self.assertFalse(captured["opencode"]["config"].exists())
        self.assertTrue(captured["codex"]["exists"])
        self.assertEqual(captured["codex"]["files"], ["auth.json"])
        self.assertEqual(captured["codex"]["content"], "stub-auth")
        self.assertFalse(captured["codex"]["home"].exists())


    def test_opencode_stream_parsing_usage_and_session(self):
        stream = "\n".join(map(json.dumps, [
            {"type": "step_start", "sessionID": "ses_one",
             "part": {"type": "step-start", "messageID": "msg_1"}},
            {"type": "text", "sessionID": "ses_one",
             "part": {"type": "text", "messageID": "msg_1", "text": "working note"}},
            {"type": "tool_use", "sessionID": "ses_one",
             "part": {"type": "tool", "id": "call-1", "tool": "read",
                      "state": {"status": "completed"}}},
            {"type": "step_finish", "sessionID": "ses_one",
             "part": {"type": "step-finish", "reason": "tool-calls", "tokens": {
                 "input": 3604, "output": 100, "reasoning": 0,
                 "cache": {"read": 6016, "write": 0}}}},
            {"type": "step_start", "sessionID": "ses_one",
             "part": {"type": "step-start", "messageID": "msg_2"}},
            {"type": "tool_use", "sessionID": "ses_one",
             "part": {"type": "tool", "id": "call-2", "tool": "shell",
                      "state": {"status": "completed", "metadata": {"exit": 0}}}},
            {"type": "step_finish", "sessionID": "ses_one",
             "part": {"type": "step-finish", "reason": "tool-calls", "tokens": {
                 "input": 244, "output": 46, "reasoning": 132,
                 "cache": {"read": 9600, "write": 5}}}},
            {"type": "step_start", "sessionID": "ses_one",
             "part": {"type": "step-start", "messageID": "msg_3"}},
            {"type": "text", "sessionID": "ses_one",
             "part": {"type": "text", "messageID": "msg_3", "text": '{"skill":'}},
            {"type": "text", "sessionID": "ses_one",
             "part": {"type": "text", "messageID": "msg_3", "text": '"none"}'}},
            {"type": "step_finish", "sessionID": "ses_one",
             "part": {"type": "step-finish", "reason": "stop", "tokens": {
                 "input": 84, "output": 122, "reasoning": 0,
                 "cache": {"read": 9984, "write": 0}}}},
        ]))
        events, model, session, response, error, kind = providers.parse_cli_stream("opencode", stream)
        self.assertIsNone(kind)
        self.assertIsNone(error)
        self.assertIsNone(model)
        self.assertEqual(session, "ses_one")
        self.assertEqual(response, '{"skill":"none"}')
        self.assertEqual(providers.cli_usage("opencode", events), {
            "input_tokens": 29537, "cached_input_tokens": 25600, "output_tokens": 400,
        })

        error_stream = "\n".join(map(json.dumps, [
            {"type": "step_start", "sessionID": "ses_err",
             "part": {"type": "step-start", "messageID": "msg_1"}},
            {"type": "error", "sessionID": "ses_err",
             "error": {"type": "provider.no-route", "message": "Model unavailable"}},
        ]))
        _, _, error_session, error_response, parsed_error, kind = providers.parse_cli_stream(
            "opencode", error_stream)
        self.assertEqual(error_session, "ses_err")
        self.assertIsNone(error_response)
        self.assertIn("Model unavailable", parsed_error)
        self.assertEqual(kind, "error")

        with patch.object(providers, "provider_executable", return_value="opencode"), \
             patch.object(providers, "run_command", side_effect=[
                 ("opencode v2.6.6", "", 0, None),
                 (stream, "", 0, None),
             ]):
            summary, rows = self.live_triggers("--provider", "opencode", "--model", "claude-sonnet-4-5")
        self.assertEqual(summary["cli_version"], "opencode v2.6.6")
        self.assertEqual(summary["model"], "claude-sonnet-4-5")
        self.assertEqual(summary["total_input_tokens"], 29537)
        self.assertEqual(summary["total_cached_tokens"], 25600)
        self.assertEqual(summary["total_output_tokens"], 400)
        self.assertAlmostEqual(summary["est_cost_usd"], 0.025491)
        self.assertEqual(rows[0]["session"], "ses_one")
        self.assertEqual(rows[0]["predicted"], "none")


    def test_frozen_holdout(self):
        path = run.DEFAULT_DATASET.with_name("triggers_holdout.json")
        raw = run.load_json(path)
        self.assertIs(raw["frozen"], True)
        cases = run.trigger_cases(self.skills, path)
        self.assertEqual(len(cases), len(raw["cases"]))
        self.assertEqual(sorted(case["expected"] for case in cases), sorted(case["expected"] for case in raw["cases"]))
        self.assertEqual({case["prompt"] for case in cases} &
                         {case["prompt"] for case in run.trigger_cases(self.skills)}, set())
        lines = self.cli("triggers", "--dataset", str(path), "--dry-run")
        self.assertEqual(lines[-1], f"Validated {len(cases)} prompts across {len(self.skills)} skills. Selected {len(cases)} x 1 repeats.")


    def test_trigger_schema_and_parser(self):
        skills = self.skills
        original = run.trigger_cases(skills)
        self.assertEqual({case["skill"] for case in original}, skills.keys())
        self.assertEqual(run.trigger_cases(skills, self.holdout), [HOLDOUT])
        grouped = self.write_json("grouped.json", {"debugging": {
            "trigger": "trigger", "near_miss": "near miss", "sibling": ["audit", "sibling"],
            "extra_triggers": ["extra trigger"], "extra_near_misses": ["extra near"],
            "extra_siblings": [["writing-docs", "extra sibling"]],
        }})
        cases = run.trigger_cases(skills, grouped)
        grouped_data = run.load_json(grouped)["debugging"]
        self.assertEqual(len(cases), sum(len(value) if key.startswith("extra_") else 1
                                         for key, value in grouped_data.items()))
        self.assertEqual(cases[-1]["expected"], "writing-docs")
        duplicate = self.write_json("duplicate.json", [HOLDOUT, {**HOLDOUT, "id": "different"}])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            run.trigger_cases(skills, duplicate)
        self.assertEqual(run.predict('{"skill":"none"}', {"none"}), "none")
        for value in ('{"skill":[]}', '{"skill":"unknown"}', '{"skill":"none","why":"x"}', "none"):
            self.assertEqual(run.predict(value, {"none"}), run.INVALID)


    def test_dry_runs_do_not_invoke_providers(self):
        with patch.dict(os.environ, {"OPENAI_BASE_URL": "https://api.example.invalid/v1"}, clear=True):
            with patch.object(providers, "urlopen", side_effect=AssertionError("network call")), \
                 patch.object(providers, "run_command", side_effect=AssertionError("subprocess")):
                lines = self.cli("triggers", "--dry-run")
                names = [json.loads(line)["provider"] for line in lines[:-1]]
                self.assertEqual(names, list(providers.PROVIDERS))
                self.cli("triggers", "--provider", "openai-compat", "--dry-run")
                lines = self.cli("triggers", "--provider", "custom", "--provider-cmd", "missing-tool",
                                 "--dataset", str(self.holdout), "--repeats", "3", "--dry-run")
                self.assertIn("Selected 1 x 3 repeats.", lines[-1])


    def test_custom_uses_stdin_and_stdout(self):
        code = ("import sys; prompt = sys.stdin.read(); "
                "assert prompt.endswith('What is the plural of invoice?'); "
                """print('{"skill":"none"}')""")
        argv = [sys.executable, "-c", code]
        command = subprocess.list2cmdline(argv) if os.name == "nt" else shlex.join(argv)
        summary, rows = self.live_triggers("--provider", "custom", "--provider-cmd", command)
        self.assertEqual(summary["accuracy"], 1)
        self.assertIsNone(summary["cli_version"])
        self.assertEqual(rows[0]["predicted"], "none")
        self.assertTrue(all(rows[0][field] is None for field in providers.USAGE_FIELDS))
        self.assertIsNone(summary["est_cost_usd"])


    def test_chat_completions_repeats_and_error_limit(self):
        def completion(label):
            response = {"model": "stub-resolved", "usage": {
                "prompt_tokens": 12, "completion_tokens": 3,
                "prompt_tokens_details": {"cached_tokens": 2},
            }, "choices": [{"message": {
                "content": json.dumps({"skill": label}),
            }}]}
            reply = io.BytesIO(json.dumps(response).encode("utf-8"))
            reply.status = 200
            return reply

        env = {"OPENAI_BASE_URL": "https://api.example.invalid/v1/", "OPENAI_API_KEY": "stub-key"}
        args = ("--provider", "openai-compat", "--model", "stub-alias")
        with patch.dict(os.environ, env):
            with patch.object(providers, "urlopen", side_effect=[completion("none"), completion("audit")]) as http:
                summary, rows = self.live_triggers(*args, "--repeats", "2")
            request = http.call_args.args[0]
            body = json.loads(request.data)
            self.assertEqual(request.full_url, "https://api.example.invalid/v1/chat/completions")
            self.assertEqual(request.get_header("Authorization"), "Bearer stub-key")
            self.assertEqual(body["model"], "stub-alias")
            self.assertTrue(body["messages"][0]["content"].endswith(HOLDOUT["prompt"]))
            self.assertEqual(summary["model"], "stub-resolved")
            self.assertEqual(summary["total_input_tokens"], 24)
            self.assertEqual(summary["total_cached_tokens"], 4)
            self.assertEqual(summary["total_output_tokens"], 6)
            self.assertIsNone(summary["est_cost_usd"])
            self.assertIsNone(summary["cli_version"])
            self.assertEqual(summary["accuracy"], 0.5)
            self.assertEqual(summary["consistency"], 0.5)
            self.assertEqual(summary["by_skill"]["debugging"], {"correct": 1, "total": 2})
            self.assertEqual(summary["by_prompt"]["blind-01"]["consistency"], 0.5)
            self.assertEqual(summary["misses"], ["blind-01: expected none, got audit x1 (1/2 correct)"])
            self.assertEqual(len({row["id"] for row in rows}), 2)
            with patch.object(providers, "urlopen", side_effect=URLError("stub failure")) as http:
                summary, _ = self.live_triggers(*args, "--workers", "2", "--repeats", "20", status=1)
            self.assertLessEqual(http.call_count, run.MAX_PROVIDER_ERRORS + 1)
            self.assertGreaterEqual(http.call_count, run.MAX_PROVIDER_ERRORS)
            self.assertEqual(summary["provider_errors"], http.call_count)
            self.assertEqual(summary["malformed_predictions"], 0)
            self.assertTrue(summary["stopped_early"])


    def test_cli_version_and_stream_models(self):
        events = [
            {"type": "system", "subtype": "init", "model": "claude-init"},
            {"type": "assistant", "message": {"model": "claude-resolved"}},
            {"type": "result", "subtype": "success", "result": '{"skill":"none"}'},
        ]
        stream = "\n".join(map(json.dumps, events))
        with patch.object(providers, "provider_executable", return_value="claude"), \
             patch.object(providers, "run_command", side_effect=[
                 ("claude stub version", "", 0, None), (stream, "", 0, None),
             ]) as command:
            summary, _ = self.live_triggers("--provider", "claude")
        self.assertEqual(command.call_args_list[0].args[0], ["claude", "--version"])
        self.assertEqual(summary["cli_version"], "claude stub version")
        self.assertEqual(summary["model"], "claude-resolved")
        self.assertEqual(providers.parse_cli_stream("claude", json.dumps(events[0]))[1], "claude-init")
        codex = {"type": "item.completed", "item": {"type": "agent_message", "text": "answer"}}
        parsed = providers.parse_cli_stream("codex", json.dumps(codex), "model: codex-stub\n")
        self.assertEqual(parsed[1:4], ("codex-stub", None, "answer"))


    def test_token_usage_and_cost_from_cli_streams(self):
        message = {"id": "one", "model": "claude-sonnet-4-5-20250929", "usage": {
            "input_tokens": 20, "cache_read_input_tokens": 15,
            "cache_creation_input_tokens": 5, "output_tokens": 5,
        }}
        claude_message = {"type": "assistant", "message": message}
        claude_result = {"type": "result", "subtype": "success", "result": '{"skill":"none"}'}
        codex_message = {"type": "item.completed", "item": {"type": "agent_message",
                                                          "text": '{"skill":"none"}'}}
        cases = [
            ("claude", [claude_message, claude_message, claude_result], "", (40, 15, 5), 0.0001545),
            ("claude", [claude_message, {**claude_result, "usage": {
                **message["usage"], "input_tokens": 70, "output_tokens": 10,
            }}], "", (90, 15, 10), 0.0003795),
            ("codex", [codex_message, {"type": "turn.completed", "usage": {
                "input_tokens": 100, "cached_input_tokens": 30, "output_tokens": 10,
            }}], "model: gpt-5.4\n", (100, 30, 10), 0.0003325),
        ]
        for provider, events, stderr, usage, cost in cases:
            with self.subTest(provider=provider, usage=usage), \
                 patch.object(providers, "provider_executable", return_value=provider), \
                 patch.object(providers, "run_command", side_effect=[
                     ("stub version", "", 0, None),
                     ("\n".join(map(json.dumps, events)), stderr, 0, None),
                 ]):
                summary, rows = self.live_triggers("--provider", provider)
                self.assertEqual(tuple(rows[0][field] for field in providers.USAGE_FIELDS), usage)
                self.assertAlmostEqual(rows[0]["est_cost_usd"], cost)
                self.assertAlmostEqual(summary["est_cost_usd"], cost)
                self.assertAlmostEqual(summary["est_cost_per_pass_usd"], cost)


    def test_cli_command_shapes(self):
        codex = providers.cli_command("codex", "codex", "triggers", "model")
        self.assertEqual(codex[codex.index("-s") + 1], "read-only")
        self.assertIn("--ephemeral", codex)
        self.assertIn("skip_host_skill_discovery", codex)
        claude = providers.cli_command("claude", "claude", "triggers")
        self.assertEqual(claude[claude.index("--tools") + 1], "")
        self.assertIn("--no-session-persistence", claude)
        opencode = providers.cli_command("opencode", "opencode", "triggers", "model")
        self.assertIn("--archived", opencode)
        self.assertEqual(opencode[-2:], ["-m", "model"])

    def test_misses_count_invalid_answers(self):
        rows = [{**HOLDOUT, "prompt_id": HOLDOUT["id"], "predicted": predicted, "passed": False, "error": None}
                for predicted in ("audit", run.INVALID)]
        metrics = run.trigger_metrics(rows, self.skills, [HOLDOUT], 2)
        self.assertEqual(metrics["misses"], ["blind-01: expected none, got audit x1, <invalid> x1 (0/2 correct)"])

    def test_fingerprints_change_with_descriptions_and_prompts(self):
        argv = [sys.executable, "-c", """print('{"skill":"none"}')"""]
        command = subprocess.list2cmdline(argv) if os.name == "nt" else shlex.join(argv)
        first, _ = self.live_triggers("--provider", "custom", "--provider-cmd", command)
        self.assertEqual(first["misses"], [])
        repeated, _ = self.live_triggers("--provider", "custom", "--provider-cmd", command)
        self.holdout = self.write_json("changed.json", [{**HOLDOUT, "prompt": "What is the plural of index?"}])
        changed_prompt, _ = self.live_triggers("--provider", "custom", "--provider-cmd", command)
        edited = {**self.skills["debugging"], "description": "Use when testing."}
        with patch.object(self, "skills", {**self.skills, "debugging": edited}, create=True):
            changed_description, _ = self.live_triggers("--provider", "custom", "--provider-cmd", command)
        self.assertEqual(first["prompts_sha256"], repeated["prompts_sha256"])
        self.assertEqual(first["router_sha256"], repeated["router_sha256"])
        self.assertNotEqual(first["prompts_sha256"], changed_prompt["prompts_sha256"])
        self.assertEqual(first["router_sha256"], changed_prompt["router_sha256"])
        self.assertNotEqual(first["router_sha256"], changed_description["router_sha256"])

    def test_check_evals(self):
        result = subprocess.run([sys.executable, str(run.REPOSITORY_ROOT / "scripts" / "check-evals.py")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("both trigger datasets", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
