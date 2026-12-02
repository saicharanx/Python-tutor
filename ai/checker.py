"""Code checker for student Python code.

Known limit: this is NOT a secure sandbox. It runs student code as a separate
process with `python -I` and a time limit. Do not expose it on a public server
until it runs in an isolated container with no network access.
"""

import ast
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass

TIMEOUT_SECONDS = 3


@dataclass
class CheckResult:
    syntax_ok: bool
    error: str | None
    output: str


def check_syntax(code: str) -> str | None:
    """Return a message with the line number if the code has a syntax error, else None."""
    try:
        ast.parse(code)
        return None
    except SyntaxError as e:
        return f"Syntax error on line {e.lineno}: {e.msg}"


def run_code(code: str, stdin_text: str = "") -> tuple[str, str | None]:
    """Run the code in a separate process. Return (stdout, error message or None)."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "student.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)
        try:
            proc = subprocess.run(
                [sys.executable, "-I", path],
                input=stdin_text,
                capture_output=True,
                text=True,
                timeout=TIMEOUT_SECONDS,
                cwd=tmp,
            )
        except subprocess.TimeoutExpired:
            return "", f"Your code took longer than {TIMEOUT_SECONDS} seconds. Check for an endless loop."

    if proc.returncode != 0:
        last_line = proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else "Your code stopped with an error."
        return proc.stdout, last_line
    return proc.stdout, None


def check_code(code: str, stdin_text: str = "") -> CheckResult:
    """Check syntax first, then run the code if the syntax is valid."""
    syntax_error = check_syntax(code)
    if syntax_error:
        return CheckResult(syntax_ok=False, error=syntax_error, output="")

    output, run_error = run_code(code, stdin_text)
    return CheckResult(syntax_ok=True, error=run_error, output=output)
