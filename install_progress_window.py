#!/usr/bin/env python3
"""Pop-up install console with live output and progress."""

from __future__ import annotations

import queue
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

import gui_theme

BG = gui_theme.BG
BG_LOG = gui_theme.LOG_BG
FG = gui_theme.FG
FG_DIM = gui_theme.FG_MUTED
ACCENT = gui_theme.ACCENT
SUCCESS = gui_theme.SUCCESS
ERROR = gui_theme.ERROR
WARN = gui_theme.WARN
CMD_COLOR = "#7dcfff"


def classify_log_line(line: str) -> str:
    low = line.lower()
    if line.startswith("  $ "):
        return "cmd"
    if line.startswith(">>>") or line.startswith("══"):
        return "header"
    if line.startswith("[ok]") or line.startswith("[skip]") or "success" in low:
        return "ok"
    if line.startswith("[fail]") or "not found" in low or "error" in low:
        return "error"
    if line.startswith("[warn]"):
        return "warn"
    return "out"


class InstallProgressWindow:
    """Modal-style window showing live install output."""

    def __init__(self, parent: Any, tk: Any, ttk: Any, *, tool_count: int) -> None:
        self._tk = tk
        self._ttk = ttk
        self._total = max(tool_count, 1)
        self._current = 0
        self._queue: queue.Queue[Any] = queue.Queue()
        self._closed = False
        self._busy = True

        self.win = tk.Toplevel(parent)
        self.win.title("Installing tools…")
        self.win.geometry("820x520")
        self.win.minsize(640, 400)
        gui_theme.configure_root_window(self.win)
        gui_theme.apply_ttk_styles(ttk.Style(self.win), self.win)
        self.win.transient(parent)
        try:
            self.win.grab_set()
        except tk.TclError:
            pass

        header = tk.Frame(self.win, bg=BG, padx=12, pady=10)
        header.pack(fill=tk.X)
        self.title_label = tk.Label(
            header,
            text="Preparing install…",
            bg=BG,
            fg=ACCENT,
            font=gui_theme.font(12, bold=True),
            anchor=tk.W,
        )
        self.title_label.pack(fill=tk.X)
        self.sub_label = tk.Label(
            header,
            text=f"0 / {self._total} tools",
            bg=BG,
            fg=FG_DIM,
            font=gui_theme.font(10),
            anchor=tk.W,
        )
        self.sub_label.pack(fill=tk.X, pady=(4, 8))

        self.progress = ttk.Progressbar(
            header, orient=tk.HORIZONTAL, length=400, mode="determinate", maximum=self._total
        )
        self.progress.pack(fill=tk.X)

        log_frame = tk.Frame(self.win, bg=BG, padx=12, pady=6)
        log_frame.pack(fill=tk.BOTH, expand=True)
        tk.Label(
            log_frame, text="Live output", bg=BG, fg=FG_DIM, font=gui_theme.font(9)
        ).pack(anchor=tk.W)
        inner = tk.Frame(log_frame, bg=BG_LOG)
        inner.pack(fill=tk.BOTH, expand=True, pady=4)

        self.log = tk.Text(inner, wrap=tk.NONE, bg=BG_LOG, fg=FG, relief=tk.FLAT)
        mono = gui_theme.font(10, mono=True)
        self.log.configure(
            insertbackground=gui_theme.ACCENT,
            font=mono,
            padx=8,
            pady=8,
            highlightthickness=1,
            highlightbackground=gui_theme.BORDER,
        )
        yscroll = ttk.Scrollbar(inner, orient=tk.VERTICAL, command=self.log.yview)
        xscroll = ttk.Scrollbar(inner, orient=tk.HORIZONTAL, command=self.log.xview)
        self.log.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.log.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        inner.rowconfigure(0, weight=1)
        inner.columnconfigure(0, weight=1)

        self.log.tag_configure("cmd", foreground=CMD_COLOR)
        self.log.tag_configure("header", foreground=ACCENT, font=("Consolas", 10, "bold"))
        self.log.tag_configure("ok", foreground=SUCCESS)
        self.log.tag_configure("error", foreground=ERROR)
        self.log.tag_configure("warn", foreground=WARN)
        self.log.tag_configure("out", foreground=FG_DIM)
        self.log.tag_configure("ts", foreground="#565f89")

        btn_row = tk.Frame(self.win, bg=BG, padx=12, pady=10)
        btn_row.pack(fill=tk.X)
        self.summary_label = tk.Label(
            btn_row, text="", bg=BG, fg=FG, font=gui_theme.font(10), anchor=tk.W
        )
        self.summary_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(btn_row, text="Save log", command=self._save_log).pack(side=tk.RIGHT, padx=4)
        ttk.Button(btn_row, text="Clear", command=self._clear_log).pack(side=tk.RIGHT, padx=4)
        self.close_btn = ttk.Button(btn_row, text="Close", command=self._on_close, state=tk.DISABLED)
        self.close_btn.pack(side=tk.RIGHT, padx=4)

        self.win.protocol("WM_DELETE_WINDOW", self._on_close)
        self._append_line("═══ Install session started ═══", "header")
        try:
            from pentest_installer import privilege_method

            method = privilege_method()
            hints = {
                "root": "Running as root — installs should work.",
                "sudo-nopasswd": "Using sudo (no password required).",
                "pkexec": "Using pkexec — approve the password dialog when it appears.",
                "sudo-interactive": (
                    "Approve the password prompt when installing. "
                    "Do not start the app with sudo — run: python3 pentest_installer.py --gui"
                ),
                "none": "No root access — only user-level pip/git installs may work.",
            }
            self._append_line(f"[info] Privilege mode: {method}", "header")
            self._append_line(hints.get(method, ""), "out")
        except Exception:
            pass
        self._poll()

    def log_fn(self, msg: str) -> None:
        """Thread-safe logger for install_tool."""
        self._queue.put(("line", msg))

    def report_progress(self, index: int, tool: dict[str, Any]) -> None:
        self._queue.put(("progress", index, tool.get("name", tool.get("id", "?"))))

    def report_finish(self, ok: int, failed: int) -> None:
        self._queue.put(("finish", ok, failed))

    def _append_line(self, text: str, tag: str | None = None) -> None:
        if self._closed:
            return
        ts = datetime.now().strftime("%H:%M:%S")
        self.log.insert(self._tk.END, f"[{ts}] ", "ts")
        tag = tag or classify_log_line(text)
        self.log.insert(self._tk.END, text + "\n", tag)
        self.log.see(self._tk.END)

    def _clear_log(self) -> None:
        self.log.delete("1.0", self._tk.END)

    def _save_log(self) -> None:
        from tkinter import filedialog

        path = filedialog.asksaveasfilename(
            parent=self.win,
            defaultextension=".log",
            filetypes=[("Log files", "*.log"), ("Text", "*.txt"), ("All", "*")],
            initialfile=f"pentest-install-{datetime.now():%Y%m%d-%H%M%S}.log",
        )
        if path:
            Path(path).write_text(self.log.get("1.0", self._tk.END), encoding="utf-8")
            self.summary_label.configure(text=f"Saved to {path}")

    def _on_close(self) -> None:
        if self._busy:
            from tkinter import messagebox

            if not messagebox.askyesno(
                "Install running",
                "Install is still in progress.\nClose anyway? (install continues in background)",
                parent=self.win,
            ):
                return
        self._closed = True
        try:
            self.win.grab_release()
        except self._tk.TclError:
            pass
        self.win.destroy()

    def _poll(self) -> None:
        if self._closed:
            return
        try:
            while True:
                item = self._queue.get_nowait()
                kind = item[0]
                if kind == "line":
                    self._append_line(item[1])
                elif kind == "progress":
                    self._current = item[1]
                    name = item[2]
                    self.progress["value"] = self._current
                    self.title_label.configure(text=f"Installing: {name}")
                    self.sub_label.configure(text=f"Tool {self._current} of {self._total}")
                elif kind == "finish":
                    ok, fail = item[1], item[2]
                    self._busy = False
                    self.progress["value"] = self._total
                    self.title_label.configure(text="Install complete")
                    color = SUCCESS if fail == 0 else WARN
                    self.summary_label.configure(
                        text=f"Done — {ok} succeeded, {fail} failed",
                        fg=color,
                    )
                    self._append_line(
                        f"═══ Finished: {ok} OK, {fail} failed ═══",
                        "ok" if fail == 0 else "warn",
                    )
                    self.close_btn.configure(state=self._tk.NORMAL)
                    try:
                        self.win.grab_release()
                    except self._tk.TclError:
                        pass
                    self.win.title("Install complete")
                elif kind is None:
                    pass
        except queue.Empty:
            pass
        if not self._closed:
            self.win.after(50, self._poll)
