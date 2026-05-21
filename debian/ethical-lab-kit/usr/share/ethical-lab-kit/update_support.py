"""Check for app updates (Git + optional GitHub releases)."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
VERSION_FILE = SCRIPT_DIR / "VERSION"

# Override in ~/.pentest-installer/settings.json with "update_repo": "owner/repo" if needed
try:
    from branding import GITHUB_REPO as DEFAULT_UPDATE_REPO
except ImportError:
    DEFAULT_UPDATE_REPO = "Grumpys-Programs/Ethical-Lab-Kit"


def read_local_version() -> str:
    if VERSION_FILE.is_file():
        return VERSION_FILE.read_text(encoding="utf-8").strip() or "0.0.0"
    return "0.0.0"


def get_update_repo() -> str:
    import os

    env = os.environ.get("PENTEST_UPDATE_REPO", "").strip()
    if env:
        return env
    if DEFAULT_UPDATE_REPO:
        return DEFAULT_UPDATE_REPO
    try:
        from beginner_support import load_settings

        repo = load_settings().get("update_repo", "")
        if isinstance(repo, str) and repo.strip():
            return repo.strip()
    except ImportError:
        pass
    return ""


def _parse_version(text: str) -> tuple[int, ...]:
    m = re.search(r"(\d+(?:\.\d+)*)", text)
    if not m:
        return (0,)
    return tuple(int(x) for x in m.group(1).split("."))


def version_is_newer(remote: str, local: str) -> bool:
    return _parse_version(remote) > _parse_version(local)


def is_git_clone() -> bool:
    return (SCRIPT_DIR / ".git").is_dir() and shutil.which("git") is not None


def git_update_status() -> dict[str, Any]:
    """Fetch and compare with upstream if this folder is a git clone."""
    if not is_git_clone():
        return {"is_git": False}
    try:
        subprocess.run(
            ["git", "fetch", "--quiet"],
            cwd=SCRIPT_DIR,
            check=False,
            timeout=60,
        )
        local = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=SCRIPT_DIR,
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        ).stdout.strip()
        upstream = subprocess.run(
            ["git", "rev-parse", "@{u}"],
            cwd=SCRIPT_DIR,
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
        if upstream.returncode != 0:
            return {
                "is_git": True,
                "has_upstream": False,
                "message": "Git repo has no upstream branch set (push to GitHub first).",
            }
        remote = upstream.stdout.strip()
        behind = subprocess.run(
            ["git", "rev-list", "--count", f"HEAD..{remote}"],
            cwd=SCRIPT_DIR,
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        ).stdout.strip()
        ahead = subprocess.run(
            ["git", "rev-list", "--count", f"{remote}..HEAD"],
            cwd=SCRIPT_DIR,
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        ).stdout.strip()
        n_behind = int(behind or "0")
        n_ahead = int(ahead or "0")
        return {
            "is_git": True,
            "has_upstream": True,
            "behind": n_behind,
            "ahead": n_ahead,
            "update_available": n_behind > 0,
            "local_sha": local[:8],
            "remote_sha": remote[:8],
        }
    except (subprocess.SubprocessError, OSError, ValueError) as exc:
        return {"is_git": True, "error": str(exc)}


def fetch_github_latest_release(repo: str) -> dict[str, Any] | None:
    """Public repo: latest release tag from GitHub API."""
    if not repo or "/" not in repo:
        return None
    url = f"https://api.github.com/repos/{repo}/releases/latest"
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "pentest-installer"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        tag = str(data.get("tag_name", "")).lstrip("v")
        return {
            "tag": tag,
            "name": data.get("name", tag),
            "html_url": data.get("html_url", f"https://github.com/{repo}/releases"),
            "body": (data.get("body") or "")[:500],
        }
    except (urllib.error.URLError, json.JSONDecodeError, TimeoutError, OSError):
        return None


def check_for_updates() -> dict[str, Any]:
    """Summary for GUI/CLI."""
    local = read_local_version()
    repo = get_update_repo()
    result: dict[str, Any] = {
        "local_version": local,
        "update_repo": repo,
        "is_git": is_git_clone(),
    }
    result["git"] = git_update_status()
    if repo:
        gh = fetch_github_latest_release(repo)
        result["github"] = gh
        if gh and version_is_newer(gh["tag"], local):
            result["update_available"] = True
    elif result["git"].get("update_available"):
        result["update_available"] = True
    else:
        result["update_available"] = False
    return result


def format_update_report(info: dict[str, Any]) -> str:
    lines = [
        f"Ethical Lab Kit version: {info.get('local_version', '?')}",
        "",
    ]
    git = info.get("git") or {}
    if git.get("is_git"):
        if git.get("update_available"):
            lines.append(
                f"Git: {git.get('behind', '?')} new commit(s) on the server — you can update."
            )
        elif git.get("has_upstream") is False:
            lines.append(f"Git: {git.get('message', '')}")
        elif git.get("error"):
            lines.append(f"Git: {git.get('error')}")
        else:
            lines.append("Git: you have the latest version from the remote.")
    else:
        lines.append("Git: this folder is not a git clone (see update steps below).")

    gh = info.get("github")
    repo = info.get("update_repo", "")
    if repo and not gh:
        lines.append(f"GitHub: could not reach releases for {repo} (offline or repo not public).")
    elif gh:
        tag = gh.get("tag", "?")
        if version_is_newer(tag, info.get("local_version", "0")):
            lines.append(f"GitHub: newer release available — {tag} ({gh.get('name', '')})")
            lines.append(f"  {gh.get('html_url', '')}")
        else:
            lines.append(f"GitHub: latest release is {tag} (you are up to date).")

    lines.extend(["", "How to update", "─────────────"])
    if git.get("is_git") and git.get("update_available"):
        lines.append("  From this folder run:")
        lines.append("    ./update.sh")
        lines.append("  or:  git pull")
    elif info.get("is_git"):
        lines.append("  When a new version is published, run:")
        lines.append("    ./update.sh")
    else:
        lines.append("  Option A — Git (recommended after first setup):")
        try:
            from branding import GITHUB_CLONE_URL, GITHUB_REPO

            lines.append(f"    git clone {GITHUB_CLONE_URL}")
            lines.append(f"    cd {GITHUB_REPO.split('/')[-1]} && ./update.sh")
        except ImportError:
            lines.append("    git clone https://github.com/Grumpys-Programs/Ethical-Lab-Kit.git")
            lines.append("    cd Ethical-Lab-Kit && ./update.sh")
        lines.append("  Option B — Download the latest ZIP:")
        try:
            from branding import GITHUB_RELEASES_URL

            lines.append(f"    {GITHUB_RELEASES_URL}")
        except ImportError:
            lines.append(
                "    https://github.com/Grumpys-Programs/Ethical-Lab-Kit/releases/latest"
            )
    return "\n".join(lines)


def run_git_pull() -> tuple[bool, str]:
    if not is_git_clone():
        return False, "Not a git repository — use git clone first or download a new release ZIP."
    try:
        proc = subprocess.run(
            ["git", "pull", "--ff-only"],
            cwd=SCRIPT_DIR,
            capture_output=True,
            text=True,
            timeout=120,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode == 0:
            return True, out.strip() or "Update finished successfully."
        return False, out.strip() or f"git pull failed (exit {proc.returncode})"
    except (subprocess.SubprocessError, OSError) as exc:
        return False, str(exc)
