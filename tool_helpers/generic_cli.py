#!/usr/bin/env python3
"""Universal interactive command helper for catalog CLI tools."""

from __future__ import annotations

import json
import os
import shlex
import shutil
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

WORKFLOWS_PATH = Path(__file__).resolve().parent / "workflows.json"


def load_workflows() -> dict[str, Any]:
    if not WORKFLOWS_PATH.is_file():
        return {}
    with WORKFLOWS_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def load_tool(tool_id: str) -> tuple[dict[str, Any], Path | None]:
    from pentest_installer import load_catalog, resolve_tool_binary

    catalog = load_catalog()
    tool = next((t for t in catalog["tools"] if t["id"] == tool_id.lower()), None)
    if not tool:
        raise SystemExit(f"Unknown tool id: {tool_id}")
    binary = resolve_tool_binary(tool)
    return tool, binary


def resolve_bin_command(tool: dict[str, Any], binary: Path | None) -> str:
    if binary:
        if binary.suffix == ".py" or binary.name.endswith(".py"):
            py = shutil.which("python3") or "python3"
            return f"{shlex.quote(py)} {shlex.quote(str(binary))}"
        return shlex.quote(str(binary))
    for name in tool.get("bins", []):
        found = shutil.which(name)
        if found:
            return shlex.quote(found)
    return shlex.quote(tool.get("bins", [tool["id"]])[0])


def fill_template(template: str, bin_cmd: str, values: dict[str, str]) -> str:
    cmd = template.replace("{bin}", bin_cmd)
    for key, val in values.items():
        cmd = cmd.replace("{" + key + "}", shlex.quote(val))
    if "{bin}" not in template and not cmd.strip().startswith(bin_cmd.split()[0]):
        return f"{bin_cmd} {cmd}".strip()
    return cmd.strip()


def collect_vars(spec: dict[str, Any]) -> dict[str, str]:
    values: dict[str, str] = {}
    for var in spec.get("vars", []):
        key = var["key"]
        label = var.get("label", key)
        default = var.get("default", "")
        required = var.get("required", True)
        if required:
            values[key] = prompt_required(label, default)
        else:
            val = prompt(label, default)
            if val:
                values[key] = val
    return values


def workflow_command(spec: dict[str, Any], bin_cmd: str) -> str:
    if "template" in spec:
        values = collect_vars(spec)
        return fill_template(str(spec["template"]), bin_cmd, values)
    args = spec.get("args", "")
    if isinstance(args, list):
        args = " ".join(args)
    values = collect_vars(spec)
    for key, val in values.items():
        args = args.replace("{" + key + "}", val)
    return f"{bin_cmd} {args}".strip()


def cmd_show_help(bin_cmd: str) -> str:
    for flag in ("--help", "-h"):
        return f"{bin_cmd} {flag}"
    return f"{bin_cmd} --help"


def cmd_custom_args(bin_cmd: str) -> str:
    args = prompt_required("Arguments (after the program name)")
    return f"{bin_cmd} {args}".strip()


def cmd_full_command() -> str:
    return prompt_required("Full command line")


def run_workflow(
    title: str,
    builder,
    *,
    spec: dict[str, Any] | None = None,
    tool_id: str = "",
) -> bool:
    print()
    print(bold(title))
    print(dim("  Ctrl+C returns to the menu."))
    if spec:
        from tool_helpers.common import show_workflow_help

        show_workflow_help(spec, tool_id=tool_id, label=title)
    try:
        cmd = builder()
    except KeyboardInterrupt:
        print(dim("\n  Back to menu."))
        return True
    if not cmd:
        return True
    show_command(cmd)
    if confirm_run():
        run_command(cmd)
    else:
        print(dim("  Copy the command above into your terminal when ready."))
    pause_return()
    return True


def tool_workflows(tool: dict[str, Any], data: dict[str, Any]) -> list[dict[str, Any]]:
    custom = tool.get("helper_workflows")
    if isinstance(custom, dict):
        presets = list(custom.get("workflows", []))
        if presets:
            return presets
    tid = tool["id"]
    if tid in data and isinstance(data[tid], dict):
        return list(data[tid].get("workflows", []))
    cat = tool.get("category", "")
    cats = data.get("_categories", {})
    if cat in cats:
        return list(cats[cat])
    return []


def print_header(tool: dict[str, Any]) -> None:
    os.system("clear" if os.name != "nt" else "cls")
    print(bold(f"{tool['name']} — command helper"))
    print(dim(f"  {tool.get('description', '')}"))
    print(yellow(DISCLAIMER.strip()))


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: generic_cli.py <tool-id>", file=sys.stderr)
        return 2

    try:
        import readline  # noqa: F401
    except ImportError:
        pass

    tool_id = sys.argv[1].strip().lower()
    tool, binary = load_tool(tool_id)
    bin_cmd = resolve_bin_command(tool, binary)

    if not binary and not any(shutil.which(b) for b in tool.get("bins", [])):
        print(yellow(f"\n  {tool['name']} does not appear to be installed."))
        print(dim("  Install it from the pentest installer first.\n"))

    data = load_workflows()
    presets = tool_workflows(tool, data)

    def cmd_learning_tip() -> str:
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
        return ""

    builtins: list[tuple[str, Any]] = [
        ("Learning tip (what this tool is for)", cmd_learning_tip),
        ("Show --help", lambda: cmd_show_help(bin_cmd)),
        ("Enter custom arguments", lambda: cmd_custom_args(bin_cmd)),
        ("Enter full command line", cmd_full_command),
    ]

    print_header(tool)

    while True:
        print()
        print(bold("Workflows"))
        idx = 1
        actions: list[tuple[str, Any]] = []
        for label, builder in builtins:
            print(f"  {cyan(str(idx))}) {label}")
            actions.append(("builtin", label, builder))
            idx += 1
        for spec in presets:
            label = spec.get("label", "Preset")
            print(f"  {cyan(str(idx))}) {label}")
            actions.append(("preset", label, spec))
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
            kind, label, payload = actions[int(choice) - 1]
        except (ValueError, IndexError):
            print(yellow("  Invalid choice."))
            continue
        if kind == "preset":
            run_workflow(
                label,
                lambda p=payload: workflow_command(p, bin_cmd),
                spec=payload,
                tool_id=tool_id,
            )
        else:
            run_workflow(label, payload)

    print(dim("Goodbye."))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print()
        raise SystemExit(0) from None
