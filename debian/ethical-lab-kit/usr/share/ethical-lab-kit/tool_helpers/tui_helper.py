#!/usr/bin/env python3
"""Hybrid helpers for TUI tools: guided commands plus open full interactive console."""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from tool_helpers.common import (
    DISCLAIMER,
    bold,
    confirm_run,
    cyan,
    dim,
    green,
    pause_return,
    prompt,
    prompt_required,
    run_command,
    show_command,
    yellow,
)

_TUI_WORKFLOWS_PATH = Path(__file__).resolve().parent / "tui_workflows.json"


def load_tui_workflows() -> dict[str, Any]:
    if not _TUI_WORKFLOWS_PATH.is_file():
        return {}
    with _TUI_WORKFLOWS_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def load_tool(tool_id: str) -> tuple[dict[str, Any], Any]:
    from pentest_installer import load_catalog, resolve_tool_binary

    catalog = load_catalog()
    tool = next((t for t in catalog["tools"] if t["id"] == tool_id.lower()), None)
    if not tool:
        raise SystemExit(f"Unknown tool id: {tool_id}")
    return tool, resolve_tool_binary(tool)


def resolve_bin_command(tool: dict[str, Any], binary: Any) -> str:
    if binary:
        if binary.suffix == ".py" or binary.name.endswith(".py"):
            py = shutil.which("python3") or "python3"
            return f"{shlex.quote(py)} {shlex.quote(str(binary))}"
        return shlex.quote(str(binary))
    for name in tool.get("bins", []):
        found = shutil.which(name)
        if found:
            if found.endswith(".py"):
                py = shutil.which("python3") or "python3"
                return f"{shlex.quote(py)} {shlex.quote(found)}"
            return shlex.quote(found)
    return shlex.quote(tool.get("bins", [tool["id"]])[0])


def console_argv(tool: dict[str, Any], binary: Any) -> list[str]:
    if binary:
        if binary.suffix == ".py" or binary.name.endswith(".py"):
            py = shutil.which("python3") or "python3"
            return [py, str(binary)]
        return [str(binary)]
    for name in tool.get("bins", []):
        found = shutil.which(name)
        if found:
            if found.endswith(".py"):
                py = shutil.which("python3") or "python3"
                return [py, found]
            return [found]
    raise FileNotFoundError(f"{tool['name']} binary not found")


def fill_template(template: str, bin_cmd: str, values: dict[str, str]) -> str:
    cmd = template.replace("{bin}", bin_cmd)
    for key, val in values.items():
        cmd = cmd.replace("{" + key + "}", shlex.quote(val) if val else "")
    return cmd.strip()


def collect_vars(spec: dict[str, Any]) -> dict[str, str]:
    values: dict[str, str] = {}
    for var in spec.get("vars", []):
        key = var["key"]
        label = var.get("label", key)
        default = var.get("default", "")
        required = var.get("required", True)
        if required and not default:
            values[key] = prompt_required(label, default)
        else:
            val = prompt(label, default)
            if val or required:
                values[key] = val or default
    return values


def workflow_command(spec: dict[str, Any], bin_cmd: str) -> str:
    values = collect_vars(spec)
    return fill_template(str(spec["template"]), bin_cmd, values)


def show_hints(spec: dict[str, Any]) -> None:
    print()
    print(bold(spec.get("label", "Commands to type in the console")))
    for line in spec.get("lines", []):
        print(green(f"  {line}"))
    print(dim("\n  Copy these into the interactive console after you open it."))
    pause_return()


def open_interactive_console(tool: dict[str, Any], binary: Any, hint: str) -> None:
    print()
    print(bold("Opening interactive console"))
    if hint:
        print(dim(f"  {hint}"))
    print(dim("  Exit the program normally to return to your shell."))
    print()
    try:
        argv = console_argv(tool, binary)
        subprocess.run(argv, check=False)
    except KeyboardInterrupt:
        print(yellow("\n  Interrupted."))
    except FileNotFoundError as exc:
        print(yellow(f"  {exc}"))


def print_header(tool: dict[str, Any], cfg: dict[str, Any]) -> None:
    os.system("clear" if os.name != "nt" else "cls")
    print(bold(f"{tool['name']} — starter helper"))
    print(dim(f"  {cfg.get('description', tool.get('description', ''))}"))
    print(yellow(DISCLAIMER.strip()))


def check_installed(tool: dict[str, Any], binary: Any) -> None:
    if binary or any(shutil.which(b) for b in tool.get("bins", [])):
        return
    print(yellow(f"\n  {tool['name']} does not appear to be installed."))
    print(dim(f"  Install: python3 pentest_installer.py --install {tool['id']}\n"))


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: tui_helper.py <tool-id>", file=sys.stderr)
        return 2

    try:
        import readline  # noqa: F401
    except ImportError:
        pass

    tool_id = sys.argv[1].strip().lower()
    all_cfg = load_tui_workflows()
    cfg = all_cfg.get(tool_id)
    if not cfg:
        raise SystemExit(f"No TUI helper defined for: {tool_id}")

    tool, binary = load_tool(tool_id)
    bin_cmd = resolve_bin_command(tool, binary)

    print_header(tool, cfg)
    check_installed(tool, binary)

    workflows = list(cfg.get("workflows", []))
    hints = list(cfg.get("hints", []))
    console_hint = cfg.get("console_hint", "")

    def show_learning_tip() -> None:
        try:
            import beginner_support

            tips = beginner_support.tool_tips(tool_id)
            tip = tips.get("helper_tip") or tips.get("when") or tips.get("what")
            if tip:
                print()
                print(bold("  Learning tip:"))
                print(dim(f"  {tip}"))
                print()
            else:
                print(yellow("  No learning tip for this tool yet."))
        except ImportError:
            pass
        pause_return()

    while True:
        print()
        print(bold("Options"))
        actions: list[tuple[str, str]] = []
        idx = 1
        print(f"  {cyan(str(idx))}) Learning tip")
        actions.append(("tip", ""))
        idx += 1
        print(f"  {cyan(str(idx))}) {bold('Open full interactive console')}")
        actions.append(("console", ""))
        idx += 1
        for spec in workflows:
            print(f"  {cyan(str(idx))}) {spec.get('label', 'Command')}")
            actions.append(("workflow", json.dumps(spec)))
            idx += 1
        for spec in hints:
            print(f"  {cyan(str(idx))}) {spec.get('label', 'Hint')} (copy-paste)")
            actions.append(("hint", json.dumps(spec)))
            idx += 1
        print(f"  {cyan('0')}) Exit")

        try:
            choice = prompt("\nChoice", "").strip()
        except KeyboardInterrupt:
            print()
            break
        if choice in ("0", "q", "quit", "exit"):
            break
        try:
            kind, payload = actions[int(choice) - 1]
        except (ValueError, IndexError):
            print(yellow("  Invalid choice."))
            continue

        if kind == "tip":
            show_learning_tip()
            continue
        if kind == "console":
            open_interactive_console(tool, binary, console_hint)
            pause_return()
            continue
        if kind == "hint":
            show_hints(json.loads(payload))
            continue
        spec = json.loads(payload)
        print()
        print(bold(spec.get("label", "Command")))
        from tool_helpers.common import show_workflow_help

        show_workflow_help(spec, tool_id=tool_id, label=spec.get("label", ""))
        try:
            cmd = workflow_command(spec, bin_cmd)
        except KeyboardInterrupt:
            print(dim("\n  Back to menu."))
            continue
        show_command(cmd)
        if confirm_run():
            run_command(cmd)
        else:
            print(dim("  Copy the command above, or open the full console to run manually."))
        pause_return()

    print(dim("Goodbye."))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print()
        raise SystemExit(0) from None
