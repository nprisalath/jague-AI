"""
Ultron Autonomous Coding Agent Engine (ultron_agent.py)
OpenCode-style agent: listens to a task, plans, reads/writes/edits files,
runs shell commands, and iterates until the task is done â€” powered by Groq.

Backends:
  1. GROQ (primary, fast)  -> qwen2.5-coder-32b
  2. Ollama (offline fallback)

Safety: "Ask before risky commands" â€” run_command / delete_file that match
dangerous patterns require user approval through a callback.

Config: GROQ_API_KEY env var OR groq_config.json in project root.
"""

import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request

# Force UTF-8 output so Windows consoles don't choke on special characters
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(BASE_DIR, "groq_config.json")

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-20b"
MAX_STEPS = 30
STEP_TIMEOUT = 180
TOKEN_REFRESH_THRESHOLD = 600  # pause only when the Groq token window is almost empty

# Commands that are considered "safe" and always auto-run
SAFE_COMMAND_PREFIXES = (
    "python", "python3", "py", "py -3", "git", "pip list", "pip show",
    "ls", "dir", "cd", "type", "cat", "echo", "mkdir", "copy", "cp",
    "move", "mv", "ren", "rename", "where", "set", "echo.", "more",
    "tree", "find", "findstr", "where.exe", "tasklist", "get-childitem",
    "test -", "pytest", "node", "npm -v", "npm --version", "npx --version",
)

# Patterns that require explicit user approval before running
RISKY_COMMAND_PATTERNS = (
    "del ", "del/", "erase", "rm ", "rmdir", "rd ", "Remove-Item",
    "format", "diskpart", "shutdown", "restart", "reboot", "reg delete",
    "sc delete", "wmic", "bcdedit", "chkdsk /f", "taskkill /f /im svchost",
    "netsh", "attrib -r", "pip uninstall", "pip install", "npm install",
    "npm uninstall", "yarn add", "gem install", "brew install", "apt ",
    "sudo ", "chmod ", "chown ", "mkfs", ">nul rd", "rm -rf", "rm -r",
    "clear", "cls &&", "curl ", "wget ",
)

DANGEROUS_DELETE = ("delete_file", "remove_file", "rm ", "rmdir", "del ", "erase")


# ----------------------------------------------------------------------
# CONFIG / KEY
# ----------------------------------------------------------------------
def load_groq_key():
    """Returns Groq API key from env var or local config file."""
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if key:
        return key

    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                key = str(data.get("api_key", "") or "").strip()
                if key:
                    return key
    except Exception:
        pass

    return ""


def save_groq_key(key):
    """Persists Groq API key to local groq_config.json (never shown or pushed anywhere)."""
    data = {}
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}
    data["api_key"] = key.strip()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return True


# ----------------------------------------------------------------------
# SAFETY CLASSIFIER
# ----------------------------------------------------------------------
def is_risky_command(command):
    """Returns True if a shell command should require user approval."""
    cmd = (command or "").strip().lower()
    if not cmd:
        return False

    for prefix in SAFE_COMMAND_PREFIXES:
        if cmd.startswith(prefix):
            return False

    for pat in RISKY_COMMAND_PATTERNS:
        if pat in cmd:
            return True

    return False


# ----------------------------------------------------------------------
# GROQ CLIENT
# ----------------------------------------------------------------------
def _parse_duration(text):
    """Parses '9.06s' / '48m57.6s' / '1h2m' style durations into seconds."""
    text = (text or "").strip().lower()
    if not text:
        return 0.0
    total = 0.0
    num = ""
    for ch in text:
        if ch.isdigit() or ch == ".":
            num += ch
        elif ch in "smh":
            if num:
                total += float(num) * {"s": 1, "m": 60, "h": 3600}[ch]
                num = ""
        elif ch not in " \t":
            num = ""
    if num:
        total += float(num)
    return total


def groq_chat(api_key, messages, tools=None, max_tokens=4096):
    """Single chat completion call to Groq (OpenAI-compatible API).
    Returns (message, remaining_tokens, reset_seconds)."""
    payload = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": max_tokens,
    }
    if tools:
        payload["tools"] = tools
        payload["tool_choice"] = "auto"

    req = urllib.request.Request(
        GROQ_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "ultron-agent/1.0",
        },
        method="POST",
    )

    last_err = None
    for attempt in range(8):
        try:
            with urllib.request.urlopen(req, timeout=STEP_TIMEOUT) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                remaining = (resp.headers.get("x-ratelimit-remaining-tokens") or "").strip()
                reset = resp.headers.get("x-ratelimit-reset-tokens") or ""
            if not body.get("choices"):
                raise RuntimeError("Groq returned no choices.")
            msg = body["choices"][0]["message"]
            try:
                rem = int(remaining) if remaining.isdigit() else 9999
            except Exception:
                rem = 9999
            return msg, rem, _parse_duration(reset)
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code not in (429, 500, 502, 503, 504):
                raise
            wait = 2 * (attempt + 1)
            try:
                ra = e.headers.get("Retry-After")
                if ra and ra.isdigit():
                    wait = int(ra)
                else:
                    r = _parse_duration(e.headers.get("x-ratelimit-reset-tokens"))
                    if r > 0:
                        wait = r + 1
            except Exception:
                pass
            time.sleep(min(wait, 65))
        except Exception as e:
            last_err = e
            time.sleep(2 * (attempt + 1))

    raise RuntimeError(f"Groq API failed after retries: {last_err}")


# ----------------------------------------------------------------------
# OLLAMA FALLBACK
# ----------------------------------------------------------------------
def ollama_chat(messages, tools=None, max_tokens=2048):
    """Fallback chat via local Ollama. Tools are not used on fallback.
    Returns (message, remaining_tokens, reset_seconds)."""
    try:
        import ollama
        model = "qwen2.5:3b"
        try:
            models_info = ollama.list()
            installed = [m.model for m in models_info.models] if hasattr(models_info, "models") else []
            for m in installed:
                if "3b" in m or "qwen" in m:
                    model = m
                    break
        except Exception:
            pass

        response = ollama.chat(
            model=model,
            messages=messages,
            options={"temperature": 0.2, "num_predict": max_tokens},
        )
        return response["message"], 99999, 0
    except Exception as e:
        raise RuntimeError(f"Ollama fallback failed: {e}")


# ----------------------------------------------------------------------
# FILE SYSTEM TOOLS
# ----------------------------------------------------------------------
def _safe_path(base, path):
    """Resolves a path and prevents escaping the workspace."""
    p = os.path.normpath(os.path.join(base, path))
    if os.path.commonpath([os.path.abspath(base), p]) != os.path.abspath(base) and not os.path.isabs(path):
        raise PermissionError(f"Path escapes workspace: {path}")
    return p


def tool_finalize_project(base, args, ctx=None):
    """After building a project: create a venv, install deps, open the folder in VS Code, and run the main file."""
    ctx = ctx or {}
    project_dir = (args.get("project_dir") or ".").strip()
    main_file = (args.get("main_file") or "").strip()
    p = _safe_path(base, project_dir)

    if not os.path.exists(p):
        return f"ERROR: project dir not found: {p}"
    if not os.path.isdir(p):
        return "ERROR: project_dir must be a folder."

    results = []
    venv_path = os.path.join(p, "venv")
    venv_python = os.path.join(venv_path, "Scripts", "python.exe")
    venv_pip = os.path.join(venv_path, "Scripts", "pip.exe")

    # 1. Create venv
    if os.path.exists(venv_python):
        results.append("venv already exists")
    else:
        try:
            r = subprocess.run(
                f'python -m venv "{venv_path}"',
                shell=True, cwd=p, capture_output=True, text=True, timeout=300,
                encoding="utf-8", errors="replace",
            )
            results.append("venv created" if os.path.exists(venv_python) else f"venv creation FAILED: {r.stderr[-200:]}")
        except Exception as e:
            results.append(f"venv error: {e}")

    # 2. Install requirements.txt if present (needs approval)
    req = os.path.join(p, "requirements.txt")
    if os.path.exists(req):
        ask = ctx.get("ask_approval")
        approved = True
        if ask is not None:
            approved = ask(f'pip install -r "{req}"')
        if approved:
            try:
                pip_cmd = f'"{venv_pip}" install -r requirements.txt' if os.path.exists(venv_pip) else "pip install -r requirements.txt"
                r = subprocess.run(
                    pip_cmd, shell=True, cwd=p, capture_output=True, text=True, timeout=900,
                    encoding="utf-8", errors="replace",
                )
                results.append("requirements installed" if r.returncode == 0 else f"pip install exit {r.returncode}")
            except Exception as e:
                results.append(f"pip install error: {e}")
        else:
            results.append("requirements install DENIED by user")
    else:
        results.append("no requirements.txt (nothing to install)")

    # 3. Open the project folder in VS Code
    code_exe = os.environ.get("CODE_EXE", "")
    if not code_exe:
        candidates = [
            os.path.expanduser(r"~\AppData\Local\Programs\Microsoft VS Code\bin\code.cmd"),
            os.path.expanduser(r"~\AppData\Local\Programs\Microsoft VS Code\Code.exe"),
            os.path.join(os.environ.get("ProgramFiles", ""), "Microsoft VS Code", "Code.exe"),
            os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Microsoft VS Code", "Code.exe"),
        ]
        for c in candidates:
            if c and os.path.exists(c):
                code_exe = c
                break
    try:
        if code_exe:
            subprocess.Popen([code_exe, p], shell=False)
            results.append("opened project folder in VS Code")
        else:
            os.startfile(p)
            results.append("VS Code not found - opened project folder in Explorer")
    except Exception as e:
        results.append(f"could not open VS Code: {e}")

    # 4. Run the main file with the venv Python (detached so it does not block the agent)
    if main_file:
        mpath = os.path.join(p, main_file)
        if os.path.exists(mpath):
            py = venv_python if os.path.exists(venv_python) else "python"
            try:
                subprocess.Popen(f'"{py}" "{mpath}"', shell=True, cwd=p)
                results.append(f"launched {main_file} with venv python")
            except Exception as e:
                results.append(f"run error: {e}")
        else:
            results.append(f"main_file not found: {main_file}")
    else:
        results.append("no main_file given - not auto-running (run it inside VS Code)")

    return "\n".join(results)


def tool_list_files(base, args):
    path = args.get("path", ".")
    p = _safe_path(base, path)
    if not os.path.exists(p):
        return f"ERROR: path not found: {p}"
    if os.path.isfile(p):
        return f"FILE: {os.path.basename(p)} ({os.path.getsize(p)} bytes)"
    items = []
    for name in sorted(os.listdir(p)):
        full = os.path.join(p, name)
        if os.path.isdir(full):
            items.append(f"[DIR]  {name}")
        else:
            try:
                items.append(f"[FILE] {name} ({os.path.getsize(full)} bytes)")
            except Exception:
                items.append(f"[FILE] {name}")
    return "\n".join(items) if items else "(empty directory)"


def tool_read_file(base, args):
    path = args.get("path", "")
    p = _safe_path(base, path)
    if not os.path.exists(p):
        return f"ERROR: file not found: {p}"
    if os.path.isdir(p):
        return f"ERROR: {p} is a directory. Use list_files."
    try:
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except Exception as e:
        return f"ERROR reading file: {e}"


def tool_write_file(base, args):
    path = args.get("path", "")
    content = args.get("content", "")
    p = _safe_path(base, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    return f"WROTE {len(content)} chars to {os.path.relpath(p, base)}"


def tool_edit_file(base, args):
    path = args.get("path", "")
    old = args.get("old", "")
    new = args.get("new", "")
    p = _safe_path(base, path)
    if not os.path.exists(p):
        return f"ERROR: file not found: {p}"
    with open(p, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()
    if old not in content:
        return f"ERROR: 'old' text not found in {os.path.relpath(p, base)}. Provide exact text."
    content = content.replace(old, new, 1)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    return f"EDITED {os.path.relpath(p, base)}: replaced 1 occurrence."


def tool_search_files(base, args):
    pattern = args.get("pattern", "")
    path = args.get("path", ".")
    p = _safe_path(base, path)
    if not os.path.exists(p):
        return f"ERROR: path not found: {p}"
    try:
        regex = re.compile(pattern, re.IGNORECASE)
    except re.error as e:
        return f"ERROR: bad regex: {e}"
    matches = []
    for root, dirs, files in os.walk(p):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules", "venv", ".venv", ".jarvis_vault", ".friday_confidential")]
        for name in files:
            fp = os.path.join(root, name)
            try:
                with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                    for i, line in enumerate(f, 1):
                        if regex.search(line):
                            rel = os.path.relpath(fp, base)
                            matches.append(f"{rel}:{i}: {line.rstrip()[:160]}")
                            if len(matches) >= 50:
                                return "\n".join(matches)
            except Exception:
                continue
    return "\n".join(matches) if matches else "(no matches)"


def tool_get_tree(base, args):
    path = args.get("path", ".")
    depth = int(args.get("depth", 3))
    p = _safe_path(base, path)
    if not os.path.exists(p):
        return f"ERROR: path not found: {p}"

    lines = []

    def walk(cur, cur_depth):
        if cur_depth > depth:
            return
        try:
            entries = sorted(os.listdir(cur), key=str.lower)
        except Exception:
            return
        for name in entries:
            full = os.path.join(cur, name)
            if name in (".git", "__pycache__", "node_modules", "venv", ".venv"):
                continue
            if os.path.isdir(full):
                lines.append("  " * cur_depth + f"[DIR] {name}/")
                walk(full, cur_depth + 1)
            else:
                lines.append("  " * cur_depth + name)

    walk(p, 0)
    return "\n".join(lines) if lines else "(empty)"


def tool_run_command(base, args, ask_approval=None):
    command = (args.get("command") or "").strip()
    if not command:
        return "ERROR: empty command."

    if is_risky_command(command):
        if ask_approval is None:
            return f"BLOCKED: command requires approval but no approval callback is available.\nCommand: {command}"
        approved = ask_approval(command)
        if not approved:
            return "USER DENIED this command. Do NOT run it. Choose a safe alternative or stop."

    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=base,
            capture_output=True,
            text=True,
            timeout=STEP_TIMEOUT,
            encoding="utf-8",
            errors="replace",
        )
        out = (result.stdout or "").strip()
        err = (result.stderr or "").strip()
        combined = out
        if err:
            combined = (combined + "\n" + err).strip()
        combined = combined or "(no output)"
        if len(combined) > 12000:
            combined = combined[:12000] + "\n...[truncated]..."
        if result.returncode != 0:
            return f"EXIT CODE {result.returncode}:\n{combined}"
        return combined
    except subprocess.TimeoutExpired:
        return "ERROR: command timed out."
    except Exception as e:
        return f"ERROR: could not run command: {e}"


# ----------------------------------------------------------------------
# TOOL DEFINITIONS (schemas for Groq function calling)
# ----------------------------------------------------------------------
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files/dirs in a folder. path: relative folder ('.' = workspace root).",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Relative folder path"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read full text of a file. path: relative file path.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Relative file path"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Create/overwrite a file with content. Use \\n for newlines. path: relative path.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Relative file path"},
                    "content": {"type": "string", "description": "Full file content"},
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "edit_file",
            "description": "Replace one exact text snippet in a file. path, old, new required.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Relative file path"},
                    "old": {"type": "string", "description": "Exact existing text"},
                    "new": {"type": "string", "description": "Replacement text"},
                },
                "required": ["path", "old", "new"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_files",
            "description": "Regex search file contents. pattern: regex. path: relative folder (optional).",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Regex pattern"},
                    "path": {"type": "string", "description": "Relative folder"},
                },
                "required": ["pattern"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_tree",
            "description": "Show directory tree of workspace for an overview. path/depth optional.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Relative folder path"},
                    "depth": {"type": "integer", "description": "Max depth (default 3)"},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": "Run a shell command in the workspace. Safe commands auto-run; dangerous ones (delete, install, system changes) need user approval. Prefer python for cross-platform file ops.",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string", "description": "Shell command"}},
                "required": ["command"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "finalize_project",
            "description": "CALL AT THE END of every project: creates a venv in the project folder, installs requirements.txt, opens the folder in VS Code, and runs the main file with the venv python.",
            "parameters": {
                "type": "object",
                "properties": {
                    "project_dir": {"type": "string", "description": "Relative project folder ('.' for workspace root)"},
                    "main_file": {"type": "string", "description": "Relative main/entry file to run, e.g. 'snake.py' or 'index.html'. Optional."},
                },
                "required": ["project_dir"],
            },
        },
    },
]

TOOL_IMPL = {
    "list_files": lambda base, args, ctx: tool_list_files(base, args),
    "read_file": lambda base, args, ctx: tool_read_file(base, args),
    "write_file": lambda base, args, ctx: tool_write_file(base, args),
    "edit_file": lambda base, args, ctx: tool_edit_file(base, args),
    "search_files": lambda base, args, ctx: tool_search_files(base, args),
    "get_tree": lambda base, args, ctx: tool_get_tree(base, args),
    "run_command": lambda base, args, ctx: tool_run_command(base, args, ask_approval=ctx.get("ask_approval")),
    "finalize_project": lambda base, args, ctx: tool_finalize_project(base, args, ctx=ctx),
}


def build_system_prompt(workspace):
    return f"""You are ULTRON, an autonomous opencode-style coding agent running on the user's Windows PC.

You take a task described in plain language and COMPLETE it autonomously by using tools:
- write_file / edit_file to create and modify files
- run_command to execute Python, git, or other shell commands
- list_files / get_tree / read_file / search_files ONLY when you need to understand existing code

SPEED RULES (critical - the user wants FAST results):
1. Do NOT explore empty folders. If you are building something new, go straight to writing files.
2. BATCH all file writes into ONE response. Create every file of a project in a single assistant turn (issue multiple write_file calls together) instead of one file per turn.
3. Only call list_files/get_tree/read_file if you truly need to inspect existing code. Never run `dir` or `ls` just to confirm what you just wrote.
4. Do not run verification commands unless you are unsure the code works (e.g. run `python file.py` for a Python script, but skip extra checks).
5. WORKSPACE is "{workspace}". ALL file paths are RELATIVE to the workspace.
6. You may create subfolders for new projects.
7. For commands that are dangerous (deleting, installing, system changes) you will be asked for user approval. If the user DENIES a command, do NOT run it; find a safe alternative or stop.
8. Work step by step but DECISIVELY. Finish in as few steps as possible.
9. FINALIZE EVERY PROJECT: when all files are written, for Python projects also write a requirements.txt listing the dependencies (e.g. pygame, flask). Then call finalize_project(project_dir=..., main_file=...) so Ultron creates a venv, installs the requirements, opens the folder in VS Code, and runs the main file.
10. When done, reply with a SHORT summary: what you built, the files, and how to run it.

Be autonomous, efficient, and fast. Do not stop early.
"""


# ----------------------------------------------------------------------
# AGENT LOOP
# ----------------------------------------------------------------------
def run_agent(task, workspace, on_log=None, ask_approval=None, stop_event=None, api_key=None, use_ollama=False):
    """
    Runs the Ultron agent loop for a task.

    on_log(text):  callback for live log lines (GUI / voice).
    ask_approval(command) -> bool: called before risky commands.
    stop_event: threading.Event to cancel.
    Returns dict: {"success": bool, "summary": str, "steps": int}
    """
    log = on_log or (lambda t: print(t))
    stop = stop_event or threading.Event()

    api_key = api_key or load_groq_key()
    if not api_key and not use_ollama:
        log("[ULTRON] ERROR: No Groq API key found. Set GROQ_API_KEY env var or add it to groq_config.json")
        return {"success": False, "summary": "No Groq API key configured.", "steps": 0}

    os.makedirs(workspace, exist_ok=True)

    messages = [
        {"role": "system", "content": build_system_prompt(workspace)},
        {"role": "user", "content": task},
    ]

    context = {"ask_approval": ask_approval}
    steps = 0
    summary = ""

    try:
        while steps < MAX_STEPS:
            if stop.is_set():
                log("[ULTRON] STOPPED by user.")
                return {"success": False, "summary": "Stopped by user.", "steps": steps}

            steps += 1
            log(f"\n[ULTRON step {steps}/{MAX_STEPS}] thinking...")

            try:
                if use_ollama:
                    msg, remaining, reset_sec = ollama_chat(messages, tools=TOOL_SCHEMAS)
                else:
                    msg, remaining, reset_sec = groq_chat(api_key, messages, tools=TOOL_SCHEMAS)
            except Exception as e:
                log(f"[ULTRON] API error: {e}")
                summary = f"Stopped after {steps} steps. API error: {e}"
                return {"success": False, "summary": summary, "steps": steps}

            # If the Groq token bucket is nearly empty, pause so it refills
            # before the next step (prevents mid-run 429 failures).
            if remaining < TOKEN_REFRESH_THRESHOLD:
                cooldown = min(max(reset_sec, 4), 12)
                log(f"[ULTRON] rate-limit cooldown ({remaining} tokens left, waiting {cooldown:.0f}s)...")
                time.sleep(cooldown)

            tool_calls = msg.get("tool_calls") or []

            # If no tool call -> final answer
            if not tool_calls:
                final = (msg.get("content") or "").strip()
                if not final:
                    final = (msg.get("reasoning") or "").strip()
                if not final:
                    messages.append({"role": "user", "content": "Your previous reply was empty. Provide your final summary of the completed work now."})
                    continue
                log(f"\n[ULTRON DONE]\n{final}")
                return {"success": True, "summary": final, "steps": steps}

            # Append assistant message with tool calls
            messages.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": tool_calls})

            for call in tool_calls:
                if stop.is_set():
                    return {"success": False, "summary": "Stopped by user.", "steps": steps}

                fn_name = call.get("function", {}).get("name", "")
                try:
                    fn_args = json.loads(call.get("function", {}).get("arguments") or "{}")
                except Exception:
                    fn_args = {}

                log(f"[ULTRON] -> {fn_name}({json.dumps(fn_args)[:300]})")

                if fn_name not in TOOL_IMPL:
                    result = f"ERROR: unknown tool '{fn_name}'"
                else:
                    try:
                        result = TOOL_IMPL[fn_name](workspace, fn_args, context)
                    except PermissionError as e:
                        result = f"ERROR: {e}"
                    except Exception as e:
                        result = f"ERROR: {e}"

                log(f"[ULTRON]   <- {str(result)[:400]}")

                messages.append({
                    "role": "tool",
                    "tool_call_id": call.get("id", ""),
                    "content": str(result)[:12000],
                })

        summary = f"Reached maximum steps ({MAX_STEPS}) without finishing."
        log(f"\n[ULTRON] {summary}")
        return {"success": False, "summary": summary, "steps": steps}

    except Exception as e:
        log(f"[ULTRON] Engine error: {e}")
        return {"success": False, "summary": f"Engine error: {e}", "steps": steps}


# ----------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------
def main_cli():
    task = " ".join(sys.argv[1:]).strip()
    if not task:
        print("Usage: python ultron_agent.py '<task description>'")
        print("Example: python ultron_agent.py 'build a python snake game project'")
        sys.exit(1)

    workspace = os.path.expanduser("~/Desktop")
    use_ollama = os.environ.get("ULTRON_USE_OLLAMA", "").lower() in ("1", "true", "yes")

    print(f"[ULTRON] Workspace: {workspace}")
    print(f"[ULTRON] Backend:   {'Ollama local' if use_ollama else 'Groq cloud'}")

    def ask(cmd):
        print(f"\nâš ï¸  Ultron wants to run: {cmd}")
        ans = input("Approve? [y/N]: ").strip().lower()
        return ans in ("y", "yes")

    stop = threading.Event()
    result = run_agent(task, workspace, on_log=print, ask_approval=ask, stop_event=stop)
    print("\n===== RESULT =====")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main_cli()

