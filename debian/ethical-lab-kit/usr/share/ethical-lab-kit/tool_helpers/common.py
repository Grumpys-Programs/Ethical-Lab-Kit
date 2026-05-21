"""Shared UI and command execution for tool helpers."""

from __future__ import annotations

import shlex
import subprocess
import sys

DISCLAIMER = """
LEGAL: Only test systems you own or have written permission to audit.
Unauthorized access is illegal in most jurisdictions.
"""


def _c(code: str, text: str) -> str:
    if not sys.stdout.isatty():
        return text
    return f"\033[{code}m{text}\033[0m"


def bold(t: str) -> str:
    return _c("1", t)


def dim(t: str) -> str:
    return _c("2", t)


def green(t: str) -> str:
    return _c("32", t)


def yellow(t: str) -> str:
    return _c("33", t)


def cyan(t: str) -> str:
    return _c("36", t)


def prompt(label: str, default: str = "") -> str:
    hint = f" [{default}]" if default else ""
    try:
        value = input(f"{label}{hint}: ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        raise KeyboardInterrupt from None
    return value or default


def prompt_required(label: str, default: str = "") -> str:
    while True:
        value = prompt(label, default)
        if value:
            return value
        print(yellow("  Required — enter a value or Ctrl+C to go back."))


def show_command(cmd: str) -> None:
    print()
    print(bold("Command:"))
    print(green(f"  {cmd}"))
    print()


def confirm_run() -> bool:
    try:
        ans = prompt("Run this command now? [y/N]", "n").lower()
    except KeyboardInterrupt:
        return False
    return ans in ("y", "yes")


def run_command(cmd: str) -> None:
    print(dim(f"  $ {cmd}"))
    print()
    try:
        subprocess.run(cmd, shell=True, check=False)
    except KeyboardInterrupt:
        print(yellow("\n  Interrupted."))


def pause_return() -> None:
    try:
        input(dim("\n  Press Enter to return to menu..."))
    except (EOFError, KeyboardInterrupt):
        print()


def show_workflow_help(
    spec: dict[str, Any],
    *,
    tool_id: str = "",
    label: str = "",
) -> None:
    """Show what a workflow does, prerequisites, and expected output."""
    explain = spec.get("explain", "")
    expect = spec.get("expect", "")
    requires = spec.get("requires", [])
    if tool_id and label and not explain:
        try:
            import beginner_support

            meta = beginner_support.workflow_meta(tool_id, label)
            explain = meta.get("explain", explain)
            expect = meta.get("expect", expect)
            requires = meta.get("requires", requires) or requires
        except ImportError:
            pass
    if requires:
        print()
        print(yellow("  Prerequisites:"))
        for req in requires:
            print(f"    • {req}")
    if explain:
        print()
        print(bold("  What this does:"))
        print(dim(f"  {explain}"))
    if expect:
        print()
        print(bold("  What to look for:"))
        print(dim(f"  {expect}"))
    if explain or expect or requires:
        print()
