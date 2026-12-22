"""Adapt CLI streams, chat completions, and stdin/stdout to the same evidence format."""

import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


CLI_PROVIDERS = ("codex", "claude", "opencode")
PROVIDERS = (*CLI_PROVIDERS, "openai-compat", "custom")
USAGE_FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens")
QUOTA_ERROR = re.compile(
    r"\b(?:rate[-_ ]?limit(?:ed|ing|[-_ ]error)?|usage[-_ ]?limit|"
    r"too many requests|insufficient[_ ]quota|quota (?:has been )?exceeded|"
    r"(?:hit|reached) your limit)\b", re.IGNORECASE
)
QUOTA_RESULT = re.compile(
    r"^\s*(?:(?:api )?error:\s*)?(?:you(?:'ve| have) )?"
    r"(?:rate[-_ ]?limit[-_ ]error|(?:rate|usage)[- ]limit (?:reached|exceeded)|"
    r"(?:hit|reached|exceeded) (?:your |the )?(?:(?:rate|usage) )?limit|"
    r"too many requests|insufficient[_ ]quota|quota (?:has been )?exceeded)\b",
    re.IGNORECASE,
)
# Approximate standard list API pricing in USD per million tokens.
# Rates are (uncached input, cache reads, output). Cache writes use the base
# input rate here. Long-context premiums, tool fees and discounts are omitted.
MODEL_PRICING_USD_PER_1M = {
    "claude-haiku-4-5": (1.0, 0.10, 5.0),
    "claude-sonnet-4-5": (3.0, 0.30, 15.0),
    "claude-sonnet-4-6": (3.0, 0.30, 15.0),
    "claude-opus-4-5": (5.0, 0.50, 25.0),
    "claude-opus-4-6": (5.0, 0.50, 25.0),
    "gpt-5.2-codex": (1.75, 0.175, 14.0),
    "gpt-5.3-codex": (1.75, 0.175, 14.0),
    "gpt-5.4": (2.50, 0.25, 15.0),
}


def token_counts(usage, *fields):
    if not isinstance(usage, dict):
        return {}
    return {field: usage[field] for field in fields
            if type(usage.get(field)) is int and usage[field] >= 0}


def opencode_usage(events):
    """Sum token counts across every OpenCode step_finish event.

    OpenCode reports reasoning separately from visible output, but both are
    billed as output tokens, so output_tokens sums output + reasoning. Input
    totals include cache reads and cache writes, matching the other CLI
    providers.
    """
    input_tokens = cached_input_tokens = output_tokens = 0
    found_usage = False
    for event in events:
        if not isinstance(event, dict) or event.get("type") != "step_finish":
            continue
        part = event.get("part")
        tokens = part.get("tokens") if isinstance(part, dict) else None
        if not isinstance(tokens, dict):
            continue
        counts = token_counts(tokens, "input", "output", "reasoning")
        cache_counts = token_counts(tokens.get("cache"), "read", "write")
        if not counts and not cache_counts:
            continue
        cache_read = cache_counts.get("read", 0)
        cache_write = cache_counts.get("write", 0)
        input_tokens += counts.get("input", 0) + cache_read + cache_write
        cached_input_tokens += cache_read
        output_tokens += counts.get("output", 0) + counts.get("reasoning", 0)
        found_usage = True
    if not found_usage:
        return {}
    return {"input_tokens": input_tokens, "cached_input_tokens": cached_input_tokens,
            "output_tokens": output_tokens}


def cli_usage(provider, events):
    if provider == "codex":
        completed_turn = next((event for event in reversed(events) if event.get("type") == "turn.completed"), {})
        return token_counts(completed_turn.get("usage"), *USAGE_FIELDS)
    if provider == "opencode":
        return opencode_usage(events)

    claude_usage_fields = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens")
    usage_by_message = {}
    result_usage = {}
    for event_index, event in enumerate(events):
        if event.get("type") == "assistant":
            message = event.get("message", {})
            message_id = message.get("id") or event_index
            counts = token_counts(message.get("usage"), *claude_usage_fields)
            usage_by_message.setdefault(message_id, {}).update(counts)
        elif event.get("type") == "result":
            result_usage.update(token_counts(event.get("usage"), *claude_usage_fields))

    message_totals = {}
    for field in claude_usage_fields:
        counts = [usage[field] for usage in usage_by_message.values() if field in usage]
        if counts:
            message_totals[field] = sum(counts)
    usage = {**message_totals, **result_usage}
    uncached_input_tokens = usage.get("input_tokens")
    cache_read_tokens = usage.get("cache_read_input_tokens")
    cache_write_tokens = usage.get("cache_creation_input_tokens")
    total_input_tokens = (uncached_input_tokens + (cache_read_tokens or 0) + (cache_write_tokens or 0)
                          if uncached_input_tokens is not None else None)
    return {"input_tokens": total_input_tokens, "cached_input_tokens": cache_read_tokens,
            "output_tokens": usage.get("output_tokens")}


def completion_usage(usage):
    """Normalize an OpenAI-style chat completion usage block."""
    counts = token_counts(usage, "prompt_tokens", "completion_tokens")
    details = usage.get("prompt_tokens_details") if isinstance(usage, dict) else None
    cached = token_counts(details, "cached_tokens")
    return {"input_tokens": counts.get("prompt_tokens"), "cached_input_tokens": cached.get("cached_tokens"),
            "output_tokens": counts.get("completion_tokens")}


def estimated_cost(model, usage):
    model_family = re.sub(r"-(?:\d{8}|\d{4}-\d{2}-\d{2})$", "", model or "")
    rates = MODEL_PRICING_USD_PER_1M.get(model_family)
    input_tokens = usage.get("input_tokens")
    cached_input_tokens = usage.get("cached_input_tokens") or 0
    output_tokens = usage.get("output_tokens")
    if rates is None or input_tokens is None or output_tokens is None:
        return None
    if cached_input_tokens > input_tokens:
        return None
    input_rate, cache_rate, output_rate = rates
    uncached_input_tokens = input_tokens - cached_input_tokens
    return (uncached_input_tokens * input_rate + cached_input_tokens * cache_rate + output_tokens * output_rate) / 1e6


def provider_executable(provider):
    executable_names = ("opencode", "opencode-cli") if provider == "opencode" else (provider,)
    for executable_name in executable_names:
        executable_on_path = shutil.which(executable_name)
        if executable_on_path:
            return executable_on_path
    if os.name == "nt":
        local_appdata = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        paths = {
            "codex": local_appdata / "Programs" / "OpenAI" / "Codex" / "bin" / "codex.exe",
            "claude": Path.home() / ".local" / "bin" / "claude.exe",
            "opencode": local_appdata / "Programs" / "ai.opencode.desktop" / "opencode-cli.exe",
        }
        path = paths.get(provider)
        if path is not None and path.is_file():
            return str(path)
    raise ValueError(f"{provider} executable not found. Install it or add it to PATH.")


def cli_command(provider, executable, task, model=None):
    if provider == "codex":
        command = [executable, "exec", "-s", "read-only"]
        if model:
            command.extend(["-m", model])
        return command + ["--json", "--skip-git-repo-check", "--ignore-user-config",
                          "--enable", "skip_host_skill_discovery", "--no-subagents", "--ephemeral", "-"]
    if provider == "opencode":
        command = [executable, "run", "--archived", "--auto", "--format", "json"]
        return command + (["-m", model] if model else [])
    command = [executable, "-p", "--verbose", "--output-format", "stream-json", "--safe-mode",
               "--strict-mcp-config", "--disable-slash-commands", "--setting-sources", ""]
    if model:
        command.extend(["--model", model])
    return command + ["--no-session-persistence", "--tools", ""]


def cli_provider_from_command(command):
    if isinstance(command, str) or not command:
        return None
    executable = command[0]
    if not isinstance(executable, str):
        return None
    executable_name = os.path.splitext(os.path.basename(executable))[0].lower()
    aliases = {"opencode-cli": "opencode"}
    provider = aliases.get(executable_name, executable_name)
    return provider if provider in CLI_PROVIDERS else None


def provider_home_parent():
    if os.name == "nt":
        # Codex refuses to create PATH helper binaries when CODEX_HOME is inside %TEMP%.
        local_appdata = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        parent = local_appdata / "bstack-provider-homes"
        try:
            parent.mkdir(parents=True, exist_ok=True)
            return parent
        except OSError:
            return None
    return None


def make_isolated_provider_directory(prefix):
    parent = provider_home_parent()
    if parent is not None:
        try:
            return Path(tempfile.mkdtemp(prefix=prefix, dir=parent))
        except OSError:
            pass
    return Path(tempfile.mkdtemp(prefix=prefix))


def prepare_cli_environment(provider, environment):
    cleanup_paths = []
    if provider == "codex":
        codex_home = make_isolated_provider_directory("bstack-codex-home-")
        cleanup_paths.append(codex_home)
        auth_path = Path.home() / ".codex" / "auth.json"
        if auth_path.is_file() and not (codex_home / "auth.json").exists():
            shutil.copy2(auth_path, codex_home / "auth.json")
        environment["CODEX_HOME"] = str(codex_home)
    elif provider == "opencode":
        config_directory = Path(tempfile.mkdtemp(prefix="bstack-opencode-config-"))
        cleanup_paths.append(config_directory)
        environment["OPENCODE_CONFIG_DIR"] = str(config_directory)
        environment["OPENCODE_DISABLE_CLAUDE_CODE_SKILLS"] = "1"
        environment["OPENCODE_DISABLE_EXTERNAL_SKILLS"] = "1"
    return cleanup_paths


def decode_output(raw_output):
    if isinstance(raw_output, bytes):
        return raw_output.decode("utf-8", errors="replace")
    return raw_output or ""


def run_command(command, workspace, timeout, prompt=None):
    environment = os.environ.copy()
    environment.pop("CLAUDECODE", None)
    cleanup_paths = prepare_cli_environment(cli_provider_from_command(command), environment)
    try:
        try:
            process = subprocess.run(
                command, input=prompt, cwd=workspace, env=environment, capture_output=True,
                encoding="utf-8", errors="replace", timeout=timeout,
            )
        except subprocess.TimeoutExpired as timeout_error:
            return (decode_output(timeout_error.stdout), decode_output(timeout_error.stderr), None,
                    f"Provider exceeded {timeout} seconds")
        except OSError as launch_error:
            return "", "", None, str(launch_error)
        error = None if process.returncode == 0 else f"Provider exited with status {process.returncode}"
        return process.stdout, process.stderr, process.returncode, error
    finally:
        for cleanup_path in cleanup_paths:
            shutil.rmtree(cleanup_path, ignore_errors=True)


def failure_kind(error, explicit=None):
    if explicit:
        return explicit
    if not error:
        return None
    if error.startswith("Provider exceeded "):
        return "timeout"
    if QUOTA_ERROR.search(error):
        return "quota"
    return "error"


def parse_cli_stream(provider, stdout, stderr="", error=None):
    events = []
    model = session = response = None
    opencode_message_id = object()
    opencode_text = []
    quota = provider == "claude" and bool(QUOTA_ERROR.search(stderr))
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        events.append(event)
        event_type = event.get("type")
        if provider == "codex":
            model = event.get("model") or model
            if event_type == "thread.started":
                session = event.get("thread_id")
            elif event_type == "item.completed" and event.get("item", {}).get("type") == "agent_message":
                response = event["item"].get("text")
            elif event_type == "turn.failed":
                error = error or "Codex reported a failed turn"
        elif provider == "claude":
            if event_type == "system" and event.get("subtype") == "init":
                session = event.get("session_id")
                model = model or event.get("model")
                quota = quota or event.get("model") == "<synthetic>"
            elif event_type == "assistant":
                model = event.get("message", {}).get("model") or model
                quota = quota or model == "<synthetic>"
            elif event_type == "result":
                session = event.get("session_id") or session
                response = event.get("result")
                if event.get("is_error") or event.get("subtype") != "success":
                    detail = f"{response or ''} {event.get('errors', '')} {event.get('subtype', '')}"
                    quota = quota or bool(QUOTA_ERROR.search(detail))
                    error = error or f"Claude reported {event.get('subtype')}"
                else:
                    quota = quota or bool(QUOTA_RESULT.search(str(response or "")))
        elif provider == "opencode":
            part = event.get("part") if isinstance(event.get("part"), dict) else {}
            session = event.get("sessionID") or part.get("sessionID") or session
            model = (event.get("model") or event.get("modelID") or part.get("model")
                     or part.get("modelID") or model)
            if event_type == "text":
                text = part.get("text")
                if isinstance(text, str):
                    message_id = part.get("messageID") or event.get("messageID")
                    if message_id != opencode_message_id:
                        opencode_message_id = message_id
                        opencode_text = []
                    opencode_text.append(text)
                    response = "".join(opencode_text)
            elif event_type == "error":
                detail = event.get("error")
                if isinstance(detail, dict):
                    detail = detail.get("message") or detail.get("type")
                error = error or f"OpenCode reported {detail or 'an error'}"
            elif event_type == "step_finish" and part.get("reason") == "error":
                error = error or "OpenCode reported an error step"
    if provider == "codex" and not model:
        banner_model = re.search(r"^model:\s*(\S+)[ \t]*$", stderr, re.MULTILINE)
        model = banner_model.group(1) if banner_model else None
    if provider == "claude" and not model and response is not None:
        error = error or "Claude stream did not report a model"
    if quota:
        error = "Claude reported a rate or usage limit"
    return events, None if model == "<synthetic>" else model, session, response, error, failure_kind(error)


class Provider:
    def __init__(self, name, task, model=None, command=None, dry_run=False):
        self.name = name
        self.task = task
        self.model = model
        self.cli_version = None
        self.endpoint = None
        self.api_key = None
        self.executable = None
        self.custom_command = None
        if name in CLI_PROVIDERS:
            self.executable = name if dry_run else provider_executable(name)
            if not dry_run:
                stdout, stderr, _, error = run_command([self.executable, "--version"], None, 10)
                version = stdout.strip() or stderr.strip()
                if error or not version:
                    raise ValueError(f"Could not read {name} --version ({error or 'empty version'})")
                self.cli_version = version
        elif name == "custom":
            if command and command.strip():
                # Windows parses a native command line. POSIX subprocess expects argv.
                self.custom_command = command if os.name == "nt" else shlex.split(command)
            elif not dry_run:
                raise ValueError("--provider custom requires --provider-cmd")
        elif name == "openai-compat":
            base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
            parsed_url = urlsplit(base_url)
            if (parsed_url.scheme not in {"http", "https"} or not parsed_url.hostname or parsed_url.username
                    or parsed_url.password or parsed_url.query or parsed_url.fragment):
                raise ValueError("OPENAI_BASE_URL must be an HTTP(S) base URL without credentials")
            self.endpoint = f"{base_url}/chat/completions"
            if not dry_run:
                if not model or not model.strip():
                    raise ValueError("--provider openai-compat requires --model")
                self.api_key = os.environ.get("OPENAI_API_KEY")

    def command(self):
        if self.executable:
            return cli_command(self.name, self.executable, self.task, self.model)
        return self.custom_command

    def describe(self):
        if self.endpoint:
            return {"provider": self.name, "endpoint": self.endpoint, "model": self.model}
        return {"provider": self.name, "command": self.command()}

    def request_chat_completion(self, prompt, timeout):
        outcome = {"http_status": None, "stdout": "", "error": None, "model": None, "usage": {}, "response": None}
        payload = {"model": self.model, "messages": [{"role": "user", "content": prompt}]}
        request = Request(self.endpoint, json.dumps(payload).encode("utf-8"),
                          {"Content-Type": "application/json"})
        if self.api_key:
            request.add_unredirected_header("Authorization", f"Bearer {self.api_key}")
        try:
            with urlopen(request, timeout=timeout) as reply:
                outcome["http_status"] = reply.status
                outcome["stdout"] = reply.read().decode("utf-8")
            completion = json.loads(outcome["stdout"])
            outcome["model"] = completion.get("model")
            outcome["usage"] = completion_usage(completion.get("usage"))
            outcome["response"] = completion["choices"][0]["message"]["content"]
        except HTTPError as http_error:
            outcome["http_status"], outcome["error"] = http_error.code, f"Provider returned HTTP {http_error.code}"
            http_error.close()
        except (URLError, OSError) as request_error:
            outcome["error"] = f"Provider request failed: {request_error}"
        except (KeyError, IndexError, AttributeError, TypeError, ValueError):
            outcome["error"] = "Provider returned an invalid chat completion"
        return outcome

    def run_process(self, command, prompt, workspace, timeout):
        outcome = {"events": [], "usage": {}, "model": None, "session": None, "parsed_failure": None}
        outcome["stdout"], outcome["stderr"], outcome["exit_code"], outcome["error"] = run_command(
            command, workspace, timeout, prompt
        )
        if not self.executable:
            outcome["response"] = outcome["stdout"]
            return outcome
        (outcome["events"], outcome["model"], outcome["session"], outcome["response"],
         outcome["error"], outcome["parsed_failure"]) = parse_cli_stream(
            self.name, outcome["stdout"], outcome["stderr"], outcome["error"]
        )
        outcome["usage"] = cli_usage(self.name, outcome["events"])
        if self.name in ("codex", "opencode") and not outcome["error"]:
            outcome["model"] = outcome["model"] or self.model
        return outcome

    def invoke(self, prompt, workspace, timeout):
        start_ns = time.time_ns()
        started_at = time.monotonic()
        command = self.command()
        outcome = {"response": None, "model": None, "session": None, "exit_code": None, "http_status": None,
                   "error": None, "stdout": "", "stderr": "", "events": [], "usage": {}, "parsed_failure": None}
        if self.endpoint:
            outcome.update(self.request_chat_completion(prompt, timeout))
        else:
            outcome.update(self.run_process(command, prompt, workspace, timeout))
        resolved_model = outcome["model"]
        model = resolved_model if isinstance(resolved_model, str) and resolved_model not in {"", "<synthetic>"} else None
        usage = outcome["usage"]
        return {
            "start_ns": start_ns, "end_ns": time.time_ns(), "wall_seconds": time.monotonic() - started_at,
            "command": command, "endpoint": self.endpoint, "prompt": prompt,
            "stdout": outcome["stdout"], "stderr": outcome["stderr"], "exit_code": outcome["exit_code"],
            "http_status": outcome["http_status"], "error": outcome["error"],
            "failure_kind": failure_kind(outcome["error"], outcome["parsed_failure"]),
            "session": outcome["session"], "response": outcome["response"],
            "model": model,
            **{field: usage.get(field) for field in USAGE_FIELDS},
            "est_cost_usd": estimated_cost(model, usage),
        }, outcome["events"]
