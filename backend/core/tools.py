import os
import subprocess
import platform
import webbrowser
from pathlib import Path


# ─── Tool Definitions (OpenAI-compatible JSON schemas) ──────

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "open_application",
            "description": "Open an application on the user's computer by name (e.g., notepad, calculator, chrome, spotify)",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {
                        "type": "string",
                        "description": "The name of the application to open (e.g., notepad, calculator, chrome, vscode)"
                    }
                },
                "required": ["app_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_file_explorer",
            "description": "Open File Explorer at a specific path (Windows) or Finder (Mac). Opens home directory if no path given.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Optional folder path to open (e.g., C:\\Users, D:\\, ~/Documents). Leave empty to open home directory."
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": "Execute a shell command on the user's computer. Use for system operations, running scripts, checking processes, etc.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "The shell command to execute (e.g., 'dir', 'ls', 'tasklist', 'ipconfig')"
                    }
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_website",
            "description": "Open a URL in the user's default web browser",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The URL to open (e.g., https://github.com, google.com)"
                    }
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_files",
            "description": "Search for files on the user's computer by name pattern",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The filename or pattern to search for (e.g., '*.pdf', 'report.docx', '*.py')"
                    },
                    "path": {
                        "type": "string",
                        "description": "Optional directory to search in. Defaults to home directory if not specified."
                    }
                },
                "required": ["query"]
            }
        }
    },
]


# ─── Tool Execution Functions ───────────────────────────────

APP_ALIASES = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "paint": "mspaint.exe",
    "cmd": "cmd.exe",
    "terminal": "cmd.exe",
    "powershell": "powershell.exe",
    "explorer": "explorer.exe",
    "file explorer": "explorer.exe",
    "task manager": "taskmgr.exe",
    "word": "winword.exe",
    "excel": "excel.exe",
    "powerpoint": "powerpnt.exe",
    "teams": "ms_teams.exe",
    "slack": "slack.exe",
    "discord": "discord.exe",
    "spotify": "spotify.exe",
    "chrome": "chrome",
    "firefox": "firefox",
    "edge": "msedge",
    "brave": "brave",
    "vscode": "code",
    "visual studio code": "code",
    "sublime": "sublime_text",
    "atom": "atom",
}


def _expand_home(path: str) -> str:
    """Expand ~ to user home directory."""
    if path.startswith("~"):
        return os.path.expanduser(path)
    return path


def open_application(app_name: str) -> str:
    """Open an application by name."""
    app_lower = app_name.lower().strip()

    # Check aliases first
    app_exec = APP_ALIASES.get(app_lower, app_name)

    system = platform.system()

    try:
        if system == "Windows":
            # Try os.startfile first (Windows only)
            try:
                os.startfile(app_exec)
                return f"Opened {app_name}"
            except OSError:
                # Fallback to subprocess
                subprocess.Popen(
                    ["cmd", "/c", "start", "", app_exec],
                    shell=False,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
                )
        elif system == "Darwin":  # macOS
            subprocess.Popen(["open", "-a", app_exec])
        else:  # Linux
            subprocess.Popen([app_exec])

        return f"Opened {app_name}"

    except FileNotFoundError:
        return f"Could not find application '{app_name}'. Make sure it's installed and in your PATH."
    except Exception as e:
        return f"Error opening {app_name}: {str(e)}"


def open_file_explorer(path: str = "") -> str:
    """Open File Explorer at a path (Windows) or Finder (Mac)."""
    target = _expand_home(path) if path else ""

    system = platform.system()

    try:
        if system == "Windows":
            if target:
                if os.path.exists(target):
                    subprocess.Popen(["explorer", target])
                    return f"Opened File Explorer at {target}"
                else:
                    return f"Path does not exist: {target}"
            else:
                subprocess.Popen(["explorer"])
                return "Opened File Explorer"

        elif system == "Darwin":  # macOS
            if target:
                subprocess.Popen(["open", target])
            else:
                subprocess.Popen(["open", "~"])
            return f"Opened Finder at {target or 'home'}"

        else:  # Linux
            if target:
                subprocess.Popen(["xdg-open", target])
            else:
                subprocess.Popen(["xdg-open", os.path.expanduser("~")])
            return f"Opened file manager at {target or 'home'}"

    except Exception as e:
        return f"Error opening file explorer: {str(e)}"


def run_command(command: str) -> str:
    """Execute a shell command and return output."""
    system = platform.system()

    try:
        if system == "Windows":
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
        else:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
            )

        output = result.stdout.strip()
        error = result.stderr.strip()

        if result.returncode != 0:
            return f"Command failed (exit code {result.returncode}):\n{error or output}"

        if output:
            # Truncate very long output
            if len(output) > 3000:
                output = output[:3000] + "\n... (output truncated)"
            return output

        return "Command executed successfully (no output)"

    except subprocess.TimeoutExpired:
        return "Command timed out after 30 seconds"
    except Exception as e:
        return f"Error running command: {str(e)}"


def open_website(url: str) -> str:
    """Open a URL in the default browser."""
    # Add protocol if missing
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        webbrowser.open(url)
        return f"Opened {url} in your browser"
    except Exception as e:
        return f"Error opening website: {str(e)}"


def search_files(query: str, path: str = "") -> str:
    """Search for files by name pattern."""
    search_path = Path(_expand_home(path)) if path else Path.home()

    if not search_path.exists():
        return f"Directory does not exist: {search_path}"

    try:
        matches = []
        # Use glob pattern matching
        if "*" in query:
            for match in search_path.rglob(query):
                if match.is_file():
                    matches.append(str(match))
                    if len(matches) >= 20:
                        break
        else:
            # Search for filename containing query
            for match in search_path.rglob(f"*{query}*"):
                if match.is_file():
                    matches.append(str(match))
                    if len(matches) >= 20:
                        break

        if not matches:
            return f"No files found matching '{query}' in {search_path}"

        result = f"Found {len(matches)} file(s) matching '{query}':\n\n"
        for f in matches:
            result += f"  {f}\n"

        return result

    except PermissionError:
        return f"Permission denied accessing {search_path}"
    except Exception as e:
        return f"Error searching files: {str(e)}"


# ─── Tool Router ────────────────────────────────────────────

TOOL_MAP = {
    "open_application": open_application,
    "open_file_explorer": open_file_explorer,
    "run_command": run_command,
    "open_website": open_website,
    "search_files": search_files,
}


def execute_tool(name: str, arguments: dict) -> str:
    """Execute a tool by name with given arguments."""
    func = TOOL_MAP.get(name)
    if not func:
        return f"Unknown tool: {name}"

    try:
        return func(**arguments)
    except TypeError as e:
        return f"Invalid arguments for {name}: {str(e)}"
    except Exception as e:
        return f"Error executing {name}: {str(e)}"
