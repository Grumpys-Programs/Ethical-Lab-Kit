"""Tkinter dialogs for beginner onboarding and learning content."""

from __future__ import annotations

from typing import Any, Callable

import beginner_support
from branding import APP_NAME, WINDOW_TITLE
import gui_theme


def _scroll_text(parent, tk, text: str, height: int = 16) -> None:
    frame = tk.Frame(parent, bg=gui_theme.BG)
    frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=4)
    yscroll = tk.Scrollbar(frame)
    yscroll.pack(side=tk.RIGHT, fill=tk.Y)
    box = tk.Text(frame, wrap=tk.WORD, height=height, yscrollcommand=yscroll.set)
    gui_theme.style_text_widget(box)
    box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    yscroll.config(command=box.yview)
    box.insert("1.0", text)
    box.configure(state=tk.DISABLED)


def show_update_dialog(parent: Any, tk: Any, ttk: Any, messagebox: Any) -> None:
    import update_support

    info = update_support.check_for_updates()
    report = update_support.format_update_report(info)

    win = tk.Toplevel(parent)
    win.title("Check for updates")
    win.geometry("620x480")
    win.minsize(480, 360)
    win.transient(parent)
    gui_theme.style_toplevel(win, tk, ttk)
    ttk.Label(win, text="Updates", style="Title.TLabel").pack(anchor=tk.W, padx=12, pady=8)
    _scroll_text(win, tk, report, height=20)

    btn_row = ttk.Frame(win, padding=(12, 8))
    btn_row.pack(fill=tk.X)

    def do_pull() -> None:
        ok, msg = update_support.run_git_pull()
        if ok:
            messagebox.showinfo("Update", msg + "\n\nRestart the app to use the new version.")
            win.destroy()
        else:
            messagebox.showerror("Update failed", msg)

    if info.get("is_git"):
        ttk.Button(btn_row, text="Update now (git pull)", command=do_pull).pack(side=tk.LEFT)
    ttk.Button(btn_row, text="Close", command=win.destroy).pack(side=tk.RIGHT)


def show_help_guide(parent: Any, tk: Any, ttk: Any) -> None:
    import user_help

    win = tk.Toplevel(parent)
    win.title("How to use this app")
    win.geometry("680x560")
    win.minsize(520, 400)
    win.transient(parent)
    gui_theme.style_toplevel(win, tk, ttk)
    ttk.Label(win, text="How to use this app", style="Title.TLabel").pack(
        anchor=tk.W, padx=12, pady=8
    )
    _scroll_text(win, tk, user_help.how_to_use_text(), height=24)
    ttk.Button(win, text="Close", command=win.destroy).pack(pady=8)


def show_overview(parent: Any, tk: Any, ttk: Any) -> None:
    win = tk.Toplevel(parent)
    win.title("Pentesting overview")
    win.geometry("640x480")
    win.transient(parent)
    gui_theme.style_toplevel(win, tk, ttk)
    ttk.Label(win, text="Pentesting overview", style="Title.TLabel").pack(
        anchor=tk.W, padx=12, pady=8
    )
    _scroll_text(win, tk, "\n\n".join(beginner_support.overview_lines()))
    ttk.Button(win, text="Close", command=win.destroy).pack(pady=8)


def show_glossary(parent: Any, tk: Any, ttk: Any) -> None:
    win = tk.Toplevel(parent)
    win.title("Glossary")
    win.geometry("560x520")
    win.transient(parent)
    gui_theme.style_toplevel(win, tk, ttk)
    lines = ["Glossary — common terms\n"]
    for term, definition in sorted(beginner_support.glossary().items()):
        lines.append(f"{term}\n  {definition}\n")
    _scroll_text(win, tk, "\n".join(lines))
    ttk.Button(win, text="Close", command=win.destroy).pack(pady=8)


def show_learning_paths(
    parent: Any,
    tk: Any,
    ttk: Any,
    catalog: dict[str, Any],
    on_select_tool: Callable[[str], None],
) -> None:
    win = tk.Toplevel(parent)
    win.title("Learning paths")
    win.geometry("620x520")
    win.transient(parent)
    gui_theme.style_toplevel(win, tk, ttk)
    ttk.Label(
        win,
        text="Suggested order for beginners — install and launch each tool from the main window.",
        wraplength=560,
    ).pack(anchor=tk.W, padx=12, pady=8)
    _scroll_text(win, tk, _format_paths(catalog), height=20)
    path_frame = ttk.Frame(win)
    path_frame.pack(fill=tk.X, padx=12, pady=4)
    ttk.Label(path_frame, text="Jump to tool:").pack(side=tk.LEFT)
    ids: list[str] = []
    for path in beginner_support.learning_paths():
        for step in path.get("steps", []):
            tid = step.get("tool", "")
            if tid and tid not in ids:
                ids.append(tid)

    var = tk.StringVar(value=ids[0] if ids else "")
    combo = ttk.Combobox(path_frame, textvariable=var, values=ids, state="readonly", width=24)
    combo.pack(side=tk.LEFT, padx=8)

    def go() -> None:
        tid = var.get().strip()
        if tid:
            on_select_tool(tid)
            win.destroy()

    ttk.Button(path_frame, text="Select in list", command=go).pack(side=tk.LEFT)
    ttk.Button(win, text="Close", command=win.destroy).pack(pady=8)


def _format_paths(catalog: dict[str, Any]) -> str:
    by_id = {t["id"]: t["name"] for t in catalog.get("tools", [])}
    parts: list[str] = []
    for path in beginner_support.learning_paths():
        parts.append(f"▸ {path.get('title', 'Path')}")
        parts.append(f"  {path.get('summary', '')}\n")
        for i, step in enumerate(path.get("steps", []), 1):
            tid = step.get("tool", "")
            name = by_id.get(tid, tid)
            parts.append(f"  {i}. {name} ({tid})")
            parts.append(f"     {step.get('why', '')}\n")
    return "\n".join(parts)


def show_exercise(parent: Any, tk: Any, ttk: Any, tool: dict[str, Any]) -> None:
    ex = beginner_support.tool_exercise(tool["id"])
    if not ex:
        return
    win = tk.Toplevel(parent)
    win.title(f"Practice — {tool['name']}")
    win.geometry("520x400")
    win.transient(parent)
    gui_theme.style_toplevel(win, tk, ttk)
    lines = [ex.get("title", "Exercise"), ""]
    lines.append("Steps:")
    for i, step in enumerate(ex.get("steps", []), 1):
        lines.append(f"  {i}. {step}")
    lines.append("")
    lines.append(f"Success looks like: {ex.get('success', 'Command runs without errors.')}")
    _scroll_text(win, tk, "\n".join(lines), height=14)
    ttk.Button(win, text="Close", command=win.destroy).pack(pady=8)


def show_welcome(
    parent: Any,
    tk: Any,
    ttk: Any,
    messagebox: Any,
    system_summary: str,
    *,
    on_starter_install: Callable[[], None],
    chromeos: bool,
) -> None:
    win = tk.Toplevel(parent)
    win.title(f"Welcome — {APP_NAME}")
    win.geometry("560x440")
    win.transient(parent)
    win.grab_set()
    gui_theme.style_toplevel(win, tk, ttk)
    gui_theme.add_accent_strip(win, tk)

    ttk.Label(win, text="Welcome", style="Header.TLabel").pack(anchor=tk.W, padx=12, pady=8)
    intro = (
        f"Welcome to {APP_NAME} — install security tools, run guided commands, "
        "and complete short lessons in small steps.\n\n"
        f"Your system: {system_summary}\n\n"
        "Recommended path:\n"
        "  1. Home tab — see progress and quick actions\n"
        "  2. Learn tab — click Continue learning (start Module 1)\n"
        "  3. Install starter pack when the lesson asks\n"
        "  4. Tools tab — Launch opens a helper that explains each command\n\n"
        "Only test systems you own or have written permission to audit.\n"
    )
    if chromeos:
        intro += (
            "\nFydeOS / Chrome OS Linux: many tools won't install from apt; wireless attacks "
            "usually need full Kali on real hardware. Launch may ask you to paste a command."
        )
    ttk.Label(win, text=intro, wraplength=520, justify=tk.LEFT).pack(anchor=tk.W, padx=12)

    btn_row = ttk.Frame(win)
    btn_row.pack(fill=tk.X, padx=12, pady=12)
    ttk.Button(
        btn_row,
        text="Install starter pack (nmap, whatweb, …)",
        command=lambda: (win.destroy(), on_starter_install()),
    ).pack(side=tk.LEFT)
    ttk.Button(
        btn_row,
        text="Go to Home",
        command=win.destroy,
    ).pack(side=tk.RIGHT, padx=6)

    def overview() -> None:
        show_overview(parent, tk, ttk)

    def help_guide() -> None:
        show_help_guide(parent, tk, ttk)

    extra = ttk.Frame(win)
    extra.pack(pady=4)
    ttk.Button(extra, text="How to use this app", command=help_guide).pack(
        side=tk.LEFT, padx=6
    )
    ttk.Button(extra, text="Pentesting overview", command=overview).pack(side=tk.LEFT)


def confirm_launch_permission(
    messagebox: Any,
    tool: dict[str, Any],
    prompt: str,
) -> bool:
    return messagebox.askyesno(
        "Permission required",
        prompt + "\n\nDo you have permission to test your target?",
        icon="warning",
        default="no",
    )
