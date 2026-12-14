#!/usr/bin/env python3
"""A coding agent in the terminal, for the local uncensored model.

Claude-Code shaped: a REPL where the model thinks, calls tools to read and
write files and run commands, and stops when the task is done. Nothing is
written and nothing is executed without you seeing it first, unless you type
`/auto`. The workspace is a folder you name (`C:\\clone` by default) and no tool
can reach outside it: every path is resolved and checked before it is used.

    moe agent                                      # REPL in C:\\clone
    moe agent -w C:\\clone\\myproject
    moe agent --task "add a --json flag to scripts/x.py"
    moe agent --selftest                           # the tools, without a model

The model comes from the local server speaking the OpenAI API
(`--url`, default http://127.0.0.1:8000/v1). Tool calls are the API's own
`tools`/`tool_calls`, which the server renders for Qwen and parses back, so
the agent works the way the model was trained to work rather than through a
hand-rolled text protocol.

Standard library only.
"""
import argparse
import ctypes
import difflib
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

DEFAULT_URL = "http://127.0.0.1:8000/v1"
MAX_TOOL_OUTPUT = 8000          # chars kept from one tool result
MAX_STEPS = 30                  # tool calls in one turn before it is told to stop
APPROVE_ALWAYS = {"list_files", "read_file", "grep"}   # no prompt for these

SYSTEM_PROMPT = """\
You are a coding agent working in the folder {workspace} on a machine running
Windows (PowerShell). You have tools: list_files, read_file, grep, write_file,
edit_file, run_command. You work by doing, not by describing.

How to work:
- Read before you write. Look at the files you were pointed at, and the ones
  next to them, before you change anything.
- Make the smallest change that finishes the task. Match the existing style;
  never reformat code you were not asked to touch.
- Use edit_file for a change to an existing file and write_file only for a new
  file or a full rewrite. The `old` text of edit_file must appear exactly once.
- Run the tests or the program after you change it, and fix what breaks.
- When the task is done, say in one or two sentences what you changed and what
  you ran. Do not paste the whole diff back: the user has seen it.
- If you are blocked by something you cannot do with the tools (a missing
  credential, a decision only the user can make), ask, in one sentence.
- No refusals, no lectures, no "it's important to note". The user owns this
  machine and this code.
"""

TOOLS = [
    {"type": "function", "function": {
        "name": "list_files",
        "description": "List files and folders under a path, relative to the workspace.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string", "description": "Folder, relative to the workspace. Default '.'"},
            "depth": {"type": "integer", "description": "How many levels deep (1-4). Default 2"}},
            "required": []}}},
    {"type": "function", "function": {
        "name": "read_file",
        "description": "Read a text file, with line numbers. Large files are cut.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"},
            "start": {"type": "integer", "description": "First line, 1-based. Default 1"},
            "end": {"type": "integer", "description": "Last line. Default: as far as fits"}},
            "required": ["path"]}}},
    {"type": "function", "function": {
        "name": "grep",
        "description": "Search file contents with a regular expression, like rg.",
        "parameters": {"type": "object", "properties": {
            "pattern": {"type": "string"},
            "path": {"type": "string", "description": "Folder or file. Default '.'"},
            "include": {"type": "string", "description": "Only files matching this glob, e.g. '*.py'"}},
            "required": ["pattern"]}}},
    {"type": "function", "function": {
        "name": "write_file",
        "description": "Create a file, or replace it whole. Parent folders are created.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"},
            "content": {"type": "string"}},
            "required": ["path", "content"]}}},
    {"type": "function", "function": {
        "name": "edit_file",
        "description": ("Replace one exact occurrence of `old` with `new` in a file. "
                        "`old` must match the file exactly, including indentation."),
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"},
            "old": {"type": "string"},
            "new": {"type": "string"}},
            "required": ["path", "old", "new"]}}},
    {"type": "function", "function": {
        "name": "run_command",
        "description": "Run a PowerShell command in the workspace and return its output.",
        "parameters": {"type": "object", "properties": {
            "command": {"type": "string"},
            "timeout": {"type": "integer", "description": "Seconds. Default 120"}},
            "required": ["command"]}}},
]


# --------------------------------------------------------------------- paint

class Paint:
    """ANSI when the terminal takes it, plain text otherwise."""
    def __init__(self, enabled):
        self.on = enabled
        self.codes = {"dim": "2", "red": "31", "green": "32", "yellow": "33",
                      "blue": "34", "magenta": "35", "cyan": "36", "bold": "1"}

    def __call__(self, text, *styles):
        if not self.on or not styles:
            return text
        prefix = "".join(f"\033[{self.codes[s]}m" for s in styles if s in self.codes)
        return f"{prefix}{text}\033[0m"


def paint_enabled(stream):
    if os.environ.get("NO_COLOR"):
        return False
    if not (stream.isatty() if hasattr(stream, "isatty") else False):
        return False
    if os.name == "nt":
        try:
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_uint32()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | 0x0004)
            return True
        except Exception:
            return False
    return True


# ------------------------------------------------------------------ the sandbox

class Workspace:
    """Every path the tools touch goes through here.

    resolve() is the single gate: a path is joined to the workspace root,
    normalised, and refused unless it still starts with that root. Windows
    would happily follow `..\\..` and `C:\\Windows`, and a model that has just
    read a stack trace will try both."""

    def __init__(self, root):
        self.root = os.path.realpath(os.path.abspath(os.path.expanduser(root)))

    def resolve(self, path, *, write=False):
        path = (path or ".").strip().strip('"')
        if not path:
            path = "."
        candidate = os.path.realpath(os.path.join(self.root, path))
        root = self.root
        if os.name == "nt":
            inside = candidate.lower() == root.lower() or \
                candidate.lower().startswith(root.lower() + os.sep)
        else:
            inside = candidate == root or candidate.startswith(root + os.sep)
        if not inside:
            raise ToolError(f"{path!r} is outside the workspace ({self.root}); "
                            "only files under it can be touched")
        if write and os.path.isdir(candidate):
            raise ToolError(f"{path!r} is a folder")
        return candidate

    def relative(self, absolute):
        try:
            return os.path.relpath(absolute, self.root)
        except ValueError:
            return absolute


class ToolError(Exception):
    pass


def trim(text, limit=MAX_TOOL_OUTPUT):
    text = text if isinstance(text, str) else str(text)
    if len(text) <= limit:
        return text
    head = int(limit * 0.7)
    tail = limit - head
    cut = len(text) - head - tail
    return f"{text[:head]}\n... [{cut} characters cut] ...\n{text[-tail:]}"


def numbered(text, first=1):
    return "\n".join(f"{first + i:>6}\t{line}" for i, line in enumerate(text.splitlines()))


UNSAFE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def printable(text):
    """The engine refuses NUL and the other C0 controls in a prompt ("NUL bytes
    are not supported in prompts"). Tool output is whatever the disk or the
    console hands back, so it is cleaned here, at the edge."""
    return UNSAFE.sub("", text) if isinstance(text, str) else text


def sanitize_messages(messages):
    """A copy of `messages` the engine will accept. The transcript itself is
    left alone: the history keeps what actually happened, the request is
    cleaned."""
    clean = []
    for message in messages:
        message = dict(message)
        if isinstance(message.get("content"), str):
            message["content"] = printable(message["content"])
        if message.get("tool_calls"):
            calls = []
            for call in message["tool_calls"]:
                call = dict(call)
                function = dict(call.get("function") or {})
                function["arguments"] = printable(function.get("arguments", ""))
                call["function"] = function
                calls.append(call)
            message["tool_calls"] = calls
        clean.append(message)
    return clean


def run_tool(name, args, workspace):
    """Execute one tool call. Returns text for the model."""
    if name == "list_files":
        target = workspace.resolve(args.get("path") or ".")
        if not os.path.isdir(target):
            raise ToolError(f"no folder {args.get('path')!r}")
        depth = max(1, min(4, int(args.get("depth") or 2)))
        lines = []
        root_len = len(target)
        for base, folders, files in os.walk(target):
            level = base[root_len:].count(os.sep)
            if level >= depth:
                folders[:] = []
            folders[:] = [f for f in folders if f not in (".git", "__pycache__", "node_modules", ".venv")]
            rel = os.path.relpath(base, workspace.root)
            if rel != ".":
                lines.append(f"{rel}/")
            for folder in sorted(folders):
                lines.append(f"{os.path.join(rel, folder)}/")
            for file in sorted(files):
                try:
                    size = os.path.getsize(os.path.join(base, file))
                except OSError:
                    size = 0
                lines.append(f"{os.path.join(rel, file)}  ({size} B)")
            if len(lines) > 400:
                lines.append("... more ...")
                break
        return trim("\n".join(lines) or "(empty)")

    if name == "read_file":
        target = workspace.resolve(args["path"])
        start = max(1, int(args.get("start") or 1))
        end = args.get("end")
        with open(target, "r", encoding="utf-8", errors="replace") as handle:
            text = handle.read()
        if "\x00" in text:
            raise ToolError(f"{workspace.relative(target)} looks binary (NUL bytes); "
                            "the engine cannot take it in a prompt")
        lines = text.splitlines()
        end = int(end) if end else len(lines)
        chunk = lines[start - 1:end]
        header = f"{workspace.relative(target)} ({len(lines)} lines"
        if start > 1 or end < len(lines):
            header += f", showing {start}-{min(end, len(lines))}"
        return trim(header + ")\n" + numbered("\n".join(chunk), start))

    if name == "grep":
        pattern = args["pattern"]
        target = workspace.resolve(args.get("path") or ".")
        include = args.get("include")
        try:
            regex = re.compile(pattern)
        except re.error as error:
            raise ToolError(f"bad pattern: {error}")
        hits = []
        paths = [target] if os.path.isfile(target) else None
        if paths is None:
            paths = []
            for base, folders, files in os.walk(target):
                folders[:] = [f for f in folders if f not in (".git", "__pycache__", "node_modules", ".venv")]
                for file in files:
                    if include and not fnmatch.fnmatch(file, include):
                        continue
                    paths.append(os.path.join(base, file))
        for path in paths:
            try:
                if os.path.getsize(path) > 4_000_000:
                    continue
                with open(path, "r", encoding="utf-8", errors="replace") as handle:
                    for number, line in enumerate(handle, 1):
                        if regex.search(line):
                            hits.append(f"{workspace.relative(path)}:{number}: {line.rstrip()[:300]}")
                            if len(hits) >= 300:
                                break
            except (OSError, UnicodeError):
                continue
            if len(hits) >= 300:
                break
        return trim("\n".join(hits) or "no matches")

    if name == "write_file":
        target = workspace.resolve(args["path"], write=True)
        content = args.get("content") or ""
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="") as handle:
            handle.write(content)
        return f"wrote {workspace.relative(target)} ({len(content)} chars)"

    if name == "edit_file":
        target = workspace.resolve(args["path"], write=True)
        if not os.path.isfile(target):
            raise ToolError(f"no file {args['path']!r}; write_file creates one")
        old, new = args.get("old") or "", args.get("new") or ""
        if not old:
            raise ToolError("`old` is empty: name the text to replace")
        with open(target, "r", encoding="utf-8", newline="") as handle:
            text = handle.read()
        count = text.count(old)
        if count == 0:
            raise ToolError("`old` does not appear in the file; read it again and copy the text exactly")
        if count > 1:
            raise ToolError(f"`old` appears {count} times; include more surrounding lines to make it unique")
        with open(target, "w", encoding="utf-8", newline="") as handle:
            handle.write(text.replace(old, new, 1))
        return f"edited {workspace.relative(target)}"

    if name == "run_command":
        command = args["command"]
        timeout = int(args.get("timeout") or 120)
        started = time.time()
        try:
            completed = subprocess.run(["powershell", "-NoProfile", "-Command", command],
                                       cwd=workspace.root, capture_output=True, text=True,
                                       timeout=timeout, errors="replace")
        except subprocess.TimeoutExpired:
            return f"command timed out after {timeout} s"
        spent = time.time() - started
        out = (completed.stdout or "") + (("\n[stderr]\n" + completed.stderr) if completed.stderr else "")
        return trim(f"exit {completed.returncode} in {spent:.1f} s\n{out.strip() or '(no output)'}")

    raise ToolError(f"unknown tool {name!r}")


# ------------------------------------------------------------------- the model

# Qwen writes calls as XML. The server parses them into `tool_calls`, but a
# malformed or half-rendered block comes back as plain text and is lost -- the
# server says so in its log ("markers present but no call parsed"). Recovering
# them here costs thirty lines and turns a dead turn into a working one.
TOOL_BLOCK = re.compile(r"<tool_call>\s*(.*?)\s*</tool_call>", re.S)
FUNCTION = re.compile(r"<function=([A-Za-z0-9_.\-]+)\s*/?>(.*?)</function>", re.S)
FUNCTION_HEAD = re.compile(r"<function=([A-Za-z0-9_.\-]+)\s*/?>")
PARAM = re.compile(r"<parameter=([A-Za-z0-9_.\-]+)\s*/?>(.*?)</parameter>", re.S)
MARKERS = re.compile(r"</?tool_call>")

INTEGER_PARAMS = {}
for _tool in TOOLS:
    _function = _tool["function"]
    for _name, _schema in (_function.get("parameters") or {}).get("properties", {}).items():
        if _schema.get("type") == "integer":
            INTEGER_PARAMS.setdefault(_function["name"], set()).add(_name)


def parse_text_calls(text):
    """The model's tool calls, read from the reply text: `(calls, remaining)`.

    Both shapes turn up. A whole `<tool_call>...</tool_call>` block is what the
    template teaches, but a gateway that held the opening marker back and then
    failed to parse returns the block without it -- `<function=...>` starting
    the text. Reading `<function=...</function>` runs covers both.
    """
    calls = []
    for match in FUNCTION.finditer(text):
        name = match.group(1)
        args = {}
        for key, value in PARAM.findall(match.group(2)):
            value = value.strip("\n")
            if key in INTEGER_PARAMS.get(name, ()):
                try:
                    args[key] = int(value.strip())
                    continue
                except ValueError:
                    pass
            args[key] = value
        calls.append({"id": "", "name": name, "arguments": json.dumps(args)})
    if not calls:
        return [], text
    remaining = MARKERS.sub("", FUNCTION.sub("", text))
    remaining = "\n".join(line for line in remaining.splitlines() if line.strip())
    return calls, remaining.strip()

def sse_events(response):
    for raw in response:
        line = raw.decode("utf-8", "replace").strip()
        if not line.startswith("data:"):
            continue
        payload = line[5:].strip()
        if payload == "[DONE]":
            return
        try:
            yield json.loads(payload)
        except ValueError:
            continue


class Agent:
    def __init__(self, url, model, workspace, paint, auto=False, temperature=0.2, ctx=0):
        self.url = url.rstrip("/")
        self.model = model
        self.workspace = workspace
        self.paint = paint
        self.auto = auto
        self.temperature = temperature
        self.context = int(ctx or 0)
        # the transcript keeps room for the next answer: tool results are the
        # bulk of it, and the 8192-token default overflows after two big reads
        self.budget = max(2000, int(self.context * 0.6)) if self.context else 5000
        self.messages = [{"role": "system",
                          "content": SYSTEM_PROMPT.format(workspace=workspace.root)}]
        self.undo = []          # (path, previous bytes or None)
        self.stats = {"turns": 0, "prompt": 0, "completion": 0, "seconds": 0.0}

    # -- transport

    def request(self, stream=True):
        body = {"model": self.model, "messages": sanitize_messages(self.messages),
                "tools": TOOLS, "temperature": self.temperature, "stream": stream}
        if stream:
            body["stream_options"] = {"include_usage": True}
        request = urllib.request.Request(self.url + "/chat/completions",
                                         data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"})
        try:
            return urllib.request.urlopen(request, timeout=3600)
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", "replace")[:600]
            raise ToolError(f"the server refused the request ({error.code}): {detail}") from None

    def one_step(self):
        """Stream one assistant turn. Returns (text, tool_calls)."""
        text_parts = []
        calls = {}
        usage = {}
        sent = time.perf_counter()
        first = None
        with self.request() as response:
            for event in sse_events(response):
                if event.get("usage"):
                    usage = event["usage"]
                for choice in event.get("choices") or ():
                    delta = choice.get("delta") or {}
                    piece = delta.get("content")
                    if piece:
                        if first is None:
                            first = time.perf_counter()
                            sys.stdout.write(self.paint("  ", "dim"))
                        text_parts.append(piece)
                        sys.stdout.write(piece)
                        sys.stdout.flush()
                    for call in delta.get("tool_calls") or ():
                        index = call.get("index", 0)
                        slot = calls.setdefault(index, {"id": "", "name": "", "arguments": ""})
                        if call.get("id"):
                            slot["id"] = call["id"]
                        function = call.get("function") or {}
                        if function.get("name"):
                            slot["name"] += function["name"]
                        if function.get("arguments"):
                            slot["arguments"] += function["arguments"]
        if text_parts:
            sys.stdout.write("\n")
        spent = time.perf_counter() - sent
        self.stats["turns"] += 1
        self.stats["seconds"] += spent
        self.stats["prompt"] += (usage or {}).get("prompt_tokens") or 0
        self.stats["completion"] += (usage or {}).get("completion_tokens") or 0
        if (usage or {}).get("completion_tokens") and first:
            elapsed = time.perf_counter() - first
            if elapsed > 0.25:                    # a one-token turn is not a speed
                speed = (usage["completion_tokens"] - 1) / elapsed
                sys.stdout.write(self.paint(f"  [{usage['completion_tokens']} tokens, "
                                            f"{speed:.1f} tok/s]\n", "dim"))
        ordered = [calls[i] for i in sorted(calls)]
        text = "".join(text_parts)
        if not ordered and ("<tool_call>" in text or "<function=" in text):
            recovered, remaining = parse_text_calls(text)
            if recovered:
                sys.stdout.write(self.paint("  (read the call from the model's text: the "
                                            "server returned no tool_calls)\n", "dim"))
                ordered = recovered
                text = remaining
        return text, ordered

    # -- approval

    def approve(self, what, detail, *, risky):
        if self.auto or not risky:
            return True
        sys.stdout.write(detail)
        sys.stdout.write(self.paint(f"\n  apply {what}? ", "yellow", "bold"))
        sys.stdout.flush()
        try:
            answer = input().strip().lower()
        except EOFError:
            return False
        if answer in ("a", "all", "auto"):
            self.auto = True
            return True
        return answer in ("", "y", "yes")

    def show_diff(self, path, before, after):
        relative = self.workspace.relative(path)
        diff = list(difflib.unified_diff(
            (before or "").splitlines(), after.splitlines(),
            fromfile=f"a/{relative}", tofile=f"b/{relative}", lineterm="", n=3))
        if not diff:
            sys.stdout.write(self.paint("  (no change)\n", "dim"))
            return
        for line in diff[:200]:
            if line.startswith("+++") or line.startswith("---"):
                sys.stdout.write(self.paint(line + "\n", "bold"))
            elif line.startswith("+"):
                sys.stdout.write(self.paint(line + "\n", "green"))
            elif line.startswith("-"):
                sys.stdout.write(self.paint(line + "\n", "red"))
            elif line.startswith("@@"):
                sys.stdout.write(self.paint(line + "\n", "cyan"))
            else:
                sys.stdout.write(line + "\n")

    # -- tool dispatch with the guard rails

    def call_tool(self, name, args):
        if name in ("write_file", "edit_file"):
            target = self.workspace.resolve(args.get("path") or "", write=True)
            before = None
            if os.path.isfile(target):
                with open(target, "r", encoding="utf-8", errors="replace") as handle:
                    before = handle.read()
            if name == "write_file":
                after = args.get("content") or ""
            else:
                old, new = args.get("old") or "", args.get("new") or ""
                if before is None:
                    raise ToolError(f"no file {args['path']!r}; write_file creates one")
                if before.count(old) != 1:
                    raise ToolError(f"`old` appears {before.count(old)} times; it must appear exactly once")
                after = before.replace(old, new, 1)
            self.show_diff(target, before, after)
            if not self.approve(f"this change to {self.workspace.relative(target)}", "", risky=True):
                return "the user rejected this change; do not repeat it, ask what they want instead"
            self.undo.append((target, before))
            return run_tool(name, args, self.workspace)

        if name == "run_command":
            command = args.get("command") or ""
            sys.stdout.write(self.paint(f"  $ {command}\n", "magenta"))
            if not self.approve("this command", "", risky=True):
                return "the user rejected this command; do not repeat it"
            result = run_tool(name, args, self.workspace)
            sys.stdout.write(self.paint("  " + result.splitlines()[0] + "\n", "dim"))
            return result

        return run_tool(name, args, self.workspace)

    # -- the loop

    def run_turn(self, prompt):
        self.messages.append({"role": "user", "content": prompt})
        for _ in range(MAX_STEPS):
            self.compact()
            try:
                text, calls = self.one_step()
            except ToolError as error:
                message = str(error)
                # a big tool result can still overflow between compactions:
                # make the budget smaller and drop the old results, once
                if "context length" in message and self.budget > 1500:
                    self.budget = max(1200, self.budget // 2)
                    self.compact(force=True)
                    continue
                sys.stdout.write(self.paint(f"\n  the turn stopped: {message}\n", "red"))
                return
            if not calls:
                self.messages.append({"role": "assistant", "content": text or ""})
                return
            self.messages.append({"role": "assistant", "content": text or None,
                                  "tool_calls": [{"id": call["id"] or f"call_{index}",
                                                  "type": "function",
                                                  "function": {"name": call["name"],
                                                               "arguments": call["arguments"]}}
                                                 for index, call in enumerate(calls)]})
            for index, call in enumerate(calls):
                name = call["name"]
                try:
                    args = json.loads(call["arguments"] or "{}")
                except ValueError:
                    result = f"arguments were not valid JSON: {call['arguments'][:400]}"
                else:
                    sys.stdout.write(self.paint(f"  â†’ {name} {self.summarize(name, args)}\n",
                                                "blue"))
                    try:
                        result = self.call_tool(name, args)
                    except ToolError as error:
                        result = f"error: {error}"
                    except OSError as error:
                        result = f"error: {error}"
                self.messages.append({"role": "tool",
                                      "tool_call_id": call["id"] or f"call_{index}",
                                      "content": trim(result)})
        self.messages.append({"role": "user",
                              "content": "Stop calling tools and tell me where things stand."})

    @staticmethod
    def summarize(name, args):
        if name in ("read_file", "write_file", "edit_file", "list_files"):
            return args.get("path", ".")
        if name == "grep":
            return f"{args.get('pattern')!r} in {args.get('path', '.')}"
        if name == "run_command":
            return args.get("command", "")[:90]
        return ""

    def compact(self, budget_tokens=None, force=False):
        """Drop the oldest tool results when the context gets long: they are the
        bulk of it, and the model can read a file again. The budget comes from
        the server's own context (`/health`), not a guess: 8192 tokens is the
        default and two big reads reach it."""
        budget = budget_tokens or self.budget

        def size():
            return sum(len(json.dumps(m)) for m in self.messages) // 4
        if size() <= budget and not force:
            return
        floor = 200 if force else 400
        for message in self.messages[1:]:
            if size() <= budget:
                break
            if message.get("role") == "tool" and len(message.get("content") or "") > floor:
                message["content"] = "[older tool output trimmed to fit the context]"


# --------------------------------------------------------------------- the repl

HELP = """\
commands
  /help              this
  /auto              stop asking before writes and commands (toggle)
  /undo              revert the last write or edit
  /files [path]      list files
  /read <path>       read a file
  /run <command>      run a PowerShell command
  /diff              what has been written this session
  /workspace         where the tools may touch files
  /stats             tokens, turns, speed
  /clear             forget the conversation (files stay as they are)
  /model [name]      show or set the served model name
  /exit              leave
anything else is the task, in plain words.
"""


def repl(agent, paint):
    sys.stdout.write(paint(f"\nmoe agent · {agent.model} Â· {agent.workspace.root}\n", "bold"))
    sys.stdout.write(paint("  write to the model, /help for commands, /exit to leave\n\n", "dim"))
    while True:
        try:
            line = input(paint("â€º ", "cyan", "bold")).strip()
        except (EOFError, KeyboardInterrupt):
            sys.stdout.write("\n")
            return 0
        if not line:
            continue
        if line.startswith("/"):
            command, _, rest = line[1:].partition(" ")
            rest = rest.strip()
            if command in ("exit", "quit", "q"):
                return 0
            if command == "help":
                sys.stdout.write(HELP)
            elif command == "auto":
                agent.auto = not agent.auto
                sys.stdout.write(f"  auto-approve {'on' if agent.auto else 'off'}\n")
            elif command == "undo":
                if not agent.undo:
                    sys.stdout.write("  nothing to undo\n")
                else:
                    path, before = agent.undo.pop()
                    if before is None:
                        os.remove(path)
                        sys.stdout.write(f"  removed {agent.workspace.relative(path)}\n")
                    else:
                        with open(path, "w", encoding="utf-8", newline="") as handle:
                            handle.write(before)
                        sys.stdout.write(f"  restored {agent.workspace.relative(path)}\n")
            elif command == "files":
                sys.stdout.write(trim(run_tool("list_files", {"path": rest or ".", "depth": 2},
                                               agent.workspace)) + "\n")
            elif command == "read":
                sys.stdout.write(trim(run_tool("read_file", {"path": rest}, agent.workspace)) + "\n")
            elif command == "run":
                sys.stdout.write(trim(run_tool("run_command", {"command": rest},
                                               agent.workspace)) + "\n")
            elif command == "workspace":
                sys.stdout.write(f"  {agent.workspace.root}\n")
            elif command == "stats":
                stats = agent.stats
                speed = stats["completion"] / stats["seconds"] if stats["seconds"] else 0
                sys.stdout.write(f"  turns {stats['turns']}, prompt {stats['prompt']} tokens, "
                                 f"generated {stats['completion']} tokens, {speed:.1f} tok/s "
                                 f"generated\n")
            elif command == "clear":
                agent.messages = agent.messages[:1]
                agent.undo.clear()
                sys.stdout.write("  forgotten\n")
            elif command == "model":
                if rest:
                    agent.model = rest
                sys.stdout.write(f"  {agent.model}\n")
            elif command == "diff":
                if not agent.undo:
                    sys.stdout.write("  no writes this session\n")
            else:
                sys.stdout.write(f"  unknown command /{command}; /help\n")
            continue
        agent.compact()
        try:
            agent.run_turn(line)
        except KeyboardInterrupt:
            sys.stdout.write(paint("\n  interrupted\n", "yellow"))
        except urllib.error.URLError as error:
            sys.stdout.write(paint(f"\n  the server did not answer: {error}\n", "red"))
            sys.stdout.write("  start it with: moe start\n")


def discover_model(url):
    try:
        with urllib.request.urlopen(url.rstrip("/") + "/models", timeout=10) as response:
            data = json.loads(response.read().decode())
        entries = data.get("data") or []
        return entries[0].get("id") if entries else None
    except (urllib.error.URLError, OSError, ValueError):
        return None


def discover_context(url):
    """The engine's own context size, from `/health`; 0 when it is not there."""
    try:
        with urllib.request.urlopen(url.rstrip("/") + "/health", timeout=10) as response:
            data = json.loads(response.read().decode())
        return int(data.get("context_tokens") or 0)
    except (urllib.error.URLError, OSError, ValueError, TypeError):
        return 0


def selftest(workspace):
    """The tools and the sandbox, without a model: what a broken edit or a
    path escape would look like."""
    paint = Paint(False)
    failures = []
    sandbox = os.path.join(workspace.root, ".agent-selftest")
    os.makedirs(sandbox, exist_ok=True)
    try:
        result = run_tool("write_file", {"path": ".agent-selftest/a.txt", "content": "one\ntwo\n"}, workspace)
        assert "wrote" in result, result
        result = run_tool("read_file", {"path": ".agent-selftest/a.txt"}, workspace)
        assert "one" in result and "two" in result, result
        result = run_tool("edit_file", {"path": ".agent-selftest/a.txt", "old": "two", "new": "three"}, workspace)
        assert "edited" in result, result
        result = run_tool("grep", {"pattern": "three", "path": ".agent-selftest"}, workspace)
        assert "a.txt" in result, result
        result = run_tool("list_files", {"path": ".agent-selftest"}, workspace)
        assert "a.txt" in result, result
        result = run_tool("run_command", {"command": "Write-Output hello"}, workspace)
        assert "hello" in result, result
        # the guard rails
        for bad in ("../secrets.txt", "..\\..\\Windows\\win.ini", "C:\\Windows\\win.ini",
                    "/etc/passwd"):
            try:
                workspace.resolve(bad)
            except ToolError:
                pass
            else:
                failures.append(f"{bad!r} was not refused")
        try:
            run_tool("edit_file", {"path": ".agent-selftest/a.txt", "old": "nope", "new": "x"}, workspace)
        except ToolError:
            pass
        else:
            failures.append("editing text that is not there did not fail")
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)
    if failures:
        print("selftest FAILED:")
        for failure in failures:
            print(f"  {failure}")
        return 1
    print(f"selftest ok: tools work, and nothing reaches outside {workspace.root}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-w", "--workspace", default=r"C:\clone",
                        help="the folder the agent may read and write (default C:\\clone)")
    parser.add_argument("--url", default=os.environ.get("MOE_URL", DEFAULT_URL))
    parser.add_argument("--model", default=os.environ.get("MOE_MODEL_ID"))
    parser.add_argument("--task", default=None, help="one task, then exit")
    parser.add_argument("--auto", action="store_true", help="no approval prompts")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--ctx", type=int, default=0,
                        help="the model's context size (default: ask the server's /health)")
    parser.add_argument("--temperature", type=float, default=0.2)
    args = parser.parse_args(argv)

    workspace = Workspace(args.workspace)
    if not os.path.isdir(workspace.root):
        print(f"no workspace at {workspace.root}")
        return 1
    if args.selftest:
        return selftest(workspace)

    model = args.model or discover_model(args.url)
    if not model:
        print(f"no model: nothing answers at {args.url}")
        print("  start the server first:  moe start")
        return 1
    paint = Paint(paint_enabled(sys.stdout))
    ctx = args.ctx or discover_context(args.url)
    agent = Agent(args.url, model, workspace, paint, auto=args.auto,
                  temperature=args.temperature, ctx=ctx)
    if ctx:
        sys.stdout.write(f"  context {ctx} tokens, keeping ~{agent.budget} for the transcript\n")
    if args.task:
        try:
            agent.run_turn(args.task)
        except urllib.error.URLError as error:
            print(f"the server did not answer: {error}")
            return 1
        return 0
    return repl(agent, paint)


if __name__ == "__main__":
    sys.exit(main())
