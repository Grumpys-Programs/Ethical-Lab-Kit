"""Beginner-friendly content, permissions, and install hints for the pentest installer."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Callable

SCRIPT_DIR = Path(__file__).resolve().parent
BEGINNER_CONTENT_PATH = SCRIPT_DIR / "beginner_content.json"
SETTINGS_PATH = Path.home() / ".pentest-installer" / "settings.json"

_content_cache: dict[str, Any] | None = None


def load_beginner_content() -> dict[str, Any]:
    global _content_cache
    if _content_cache is not None:
        return _content_cache
    if not BEGINNER_CONTENT_PATH.is_file():
        _content_cache = {}
        return _content_cache
    with BEGINNER_CONTENT_PATH.open(encoding="utf-8") as f:
        _content_cache = json.load(f)
    return _content_cache


def load_settings() -> dict[str, Any]:
    if not SETTINGS_PATH.is_file():
        return {}
    try:
        with SETTINGS_PATH.open(encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def save_settings(data: dict[str, Any]) -> None:
    SETTINGS_PATH.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with SETTINGS_PATH.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def welcome_seen() -> bool:
    return bool(load_settings().get("welcome_seen"))


def mark_welcome_seen() -> None:
    s = load_settings()
    s["welcome_seen"] = True
    save_settings(s)


def beginner_mode_default() -> bool:
    return load_settings().get("beginner_mode", True)


def set_beginner_mode(enabled: bool) -> None:
    s = load_settings()
    s["beginner_mode"] = enabled
    save_settings(s)


def tool_skill(tool: dict[str, Any]) -> str:
    return str(tool.get("skill", "intermediate")).lower()


def filter_tools_by_skill(tools: list[dict[str, Any]], beginner_only: bool) -> list[dict[str, Any]]:
    if not beginner_only:
        return tools
    return [t for t in tools if tool_skill(t) == "beginner"]


def tool_tips(tool_id: str) -> dict[str, Any]:
    return load_beginner_content().get("tool_tips", {}).get(tool_id, {})


def tool_exercise(tool_id: str) -> dict[str, Any] | None:
    ex = load_beginner_content().get("exercises", {}).get(tool_id)
    return ex if isinstance(ex, dict) else None


def learning_paths() -> list[dict[str, Any]]:
    return list(load_beginner_content().get("learning_paths", []))


def glossary() -> dict[str, str]:
    return dict(load_beginner_content().get("glossary", {}))


def overview_lines() -> list[str]:
    data = load_beginner_content()
    lines = [data.get("overview_title", "Overview"), ""]
    lines.extend(data.get("overview", []))
    return lines


def starter_tool_ids() -> list[str]:
    return list(load_beginner_content().get("starter_install", []))


def is_sensitive_tool(tool: dict[str, Any]) -> bool:
    cat = tool.get("category", "")
    sensitive = load_beginner_content().get("sensitive_categories", [])
    if cat in sensitive:
        return True
    return tool_skill(tool) == "advanced"


def workflow_meta(tool_id: str, workflow_label: str) -> dict[str, str]:
    data = load_beginner_content().get("workflow_meta", {})
    tool_block = data.get(tool_id, {})
    if isinstance(tool_block, dict):
        meta = tool_block.get(workflow_label, {})
        if isinstance(meta, dict):
            return meta
    return {}


def enrich_tool_details(
    base: str,
    tool: dict[str, Any],
    *,
    chromeos: bool = False,
) -> str:
    """Append beginner-oriented sections to the detail panel text."""
    tips = tool_tips(tool["id"])
    lines = [base]
    if tips:
        lines.append("")
        lines.append("── For beginners ──")
        if tips.get("what"):
            lines.append(f"What: {tips['what']}")
        if tips.get("when"):
            lines.append(f"When: {tips['when']}")
        if tips.get("prerequisites"):
            lines.append("Need first:")
            for p in tips["prerequisites"]:
                lines.append(f"  • {p}")
        note = tips.get("fydeos") if chromeos else tips.get("fydeos_note") or tips.get("fydeos")
        if note:
            lines.append(f"Note: {note}")
    ex = tool_exercise(tool["id"])
    if ex:
        lines.append("")
        lines.append(f"Practice: {ex.get('title', 'Exercise')} — use 'Practice exercise' in the GUI.")
    skill = tool_skill(tool)
    if skill != "intermediate":
        lines.append(f"Skill level: {skill}")
    return "\n".join(lines)


PermissionFn = Callable[[dict[str, Any], str], bool]


def permission_prompt_text(tool: dict[str, Any]) -> str:
    return (
        f"You are about to launch: {tool['name']}\n\n"
        "This category of tool can affect networks, accounts, or systems. "
        "Only proceed if you own the target or have written permission to test.\n\n"
        "Unauthorized use may be illegal. Lab targets: your own VMs, DVWA, "
        "Metasploitable, or course platforms that allow testing."
    )


def check_launch_permission(
    tool: dict[str, Any],
    *,
    gui_confirm: PermissionFn | None = None,
) -> bool:
    if not is_sensitive_tool(tool):
        return True
    if gui_confirm is not None:
        return gui_confirm(tool, permission_prompt_text(tool))
    try:
        print(permission_prompt_text(tool))
        ans = input("Type YES if you have permission to test your target: ").strip()
        return ans.upper() == "YES"
    except (EOFError, KeyboardInterrupt):
        return False


_INSTALL_HINTS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"unable to locate package|package .* not found|has no installation candidate", re.I),
        "This package is not in your distro's repositories. On FydeOS/Debian many Kali-only tools "
        "need a script/git install or a full Kali VM.",
    ),
    (
        re.compile(r"could not get lock|unable to lock|dpkg.*lock", re.I),
        "Another program is using apt (Software Center, unattended-upgrades). "
        "Wait a minute and try again.",
    ),
    (
        re.compile(r"password is required|sudo: a terminal is required", re.I),
        "sudo needs your password in a real terminal. Run the installer from a terminal, "
        "or configure passwordless sudo for your user.",
    ),
    (
        re.compile(r"externally-managed-environment|PEP 668", re.I),
        "Python on this system blocks system-wide pip installs. The installer will try apt "
        "python3-* packages or pip --user when possible.",
    ),
    (
        re.compile(r"command not found|not found", re.I),
        "A required command was missing. Install build deps or run from a full Linux "
        "environment (not a minimal container).",
    ),
    (
        re.compile(r"404|not found.*curl|failed to download", re.I),
        "Download failed (bad URL or no network). Check internet and try again later.",
    ),
]


def friendly_install_hint(output: str) -> str | None:
    if not output:
        return None
    for pattern, hint in _INSTALL_HINTS:
        if pattern.search(output):
            return hint
    return None


def emit_install_failure_hint(output: str, emit_fn: Callable[[str], None]) -> None:
    hint = friendly_install_hint(output)
    if hint:
        emit_fn(f"  [help] {hint}")
