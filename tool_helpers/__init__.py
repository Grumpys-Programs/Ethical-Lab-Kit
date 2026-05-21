"""Interactive command helpers launched from the pentest installer."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

_HELPERS_DIR = Path(__file__).resolve().parent
_GENERIC_CLI = _HELPERS_DIR / "generic_cli.py"
_TUI_HELPER = _HELPERS_DIR / "tui_helper.py"
_WORKFLOWS_PATH = _HELPERS_DIR / "workflows.json"

TUI_TOOL_IDS = frozenset(
    {
        "metasploit",
        "sqlmap",
        "recon-ng",
        "commix",
        "set",
        "evil-winrm",
    }
)

# Custom helpers override the generic / TUI engines.
HELPER_SCRIPTS: dict[str, str] = {
    "aircrack-ng": "aircrack_ng.py",
    "nmap": "nmap_helper.py",
    "amass": "amass_helper.py",
    "arjun": "arjun_helper.py",
}


def load_workflows() -> dict[str, Any]:
    if not _WORKFLOWS_PATH.is_file():
        return {}
    with _WORKFLOWS_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def resolve_helper_script(helper_id: str) -> Path | None:
    """Dedicated helper module, if one exists for this id."""
    name = HELPER_SCRIPTS.get(helper_id.lower())
    if not name:
        return None
    path = _HELPERS_DIR / name
    return path if path.is_file() else None


def build_helper_argv(tool: dict[str, Any]) -> list[str]:
    """Argv to start the appropriate helper (custom, TUI, or generic) for a catalog tool."""
    launch_cfg = tool.get("launch") if isinstance(tool.get("launch"), dict) else {}
    tool_id = tool.get("id", "")
    helper_id = str(launch_cfg.get("helper") or tool_id)
    py = shutil.which("python3") or "python3"
    custom = resolve_helper_script(helper_id)
    if custom:
        return [py, str(custom)]
    if tool_id.lower() in TUI_TOOL_IDS:
        if not _TUI_HELPER.is_file():
            raise FileNotFoundError(f"Missing TUI helper: {_TUI_HELPER}")
        return [py, str(_TUI_HELPER), tool_id]
    if not _GENERIC_CLI.is_file():
        raise FileNotFoundError(f"Missing generic helper: {_GENERIC_CLI}")
    return [py, str(_GENERIC_CLI), tool_id]
