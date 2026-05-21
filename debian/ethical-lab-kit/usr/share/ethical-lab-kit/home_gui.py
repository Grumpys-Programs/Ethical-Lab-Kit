"""Home / Start tab — dashboard for new users."""

from __future__ import annotations

from typing import Any, Protocol

import gui_theme
import user_help
from branding import APP_NAME


class HomeHost(Protocol):
    def home_go_learn(self) -> None: ...
    def home_install_starter(self) -> None: ...
    def home_go_tools(self) -> None: ...
    def home_show_help(self) -> None: ...
    def home_show_overview(self) -> None: ...
    def home_show_glossary(self) -> None: ...
    def home_check_updates(self) -> None: ...


class HomePanel:
    def __init__(
        self,
        parent: Any,
        tk: Any,
        ttk: Any,
        host: HomeHost,
        catalog: dict[str, Any],
    ) -> None:
        self.host = host
        self.catalog = catalog
        self.tk = tk

        self.frame = ttk.Frame(parent, style="Panel.TFrame", padding=16)
        self.frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(self.frame, text=f"Welcome to {APP_NAME}", style="Header.TLabel").pack(
            anchor=tk.W
        )
        ttk.Label(
            self.frame,
            text="Learn ethical hacking step by step — install tools safely and practice on your own lab.",
            style="Dim.TLabel",
            wraplength=720,
        ).pack(anchor=tk.W, pady=(4, 12))

        self.next_step_var = tk.StringVar()
        next_frame = ttk.LabelFrame(self.frame, text="Suggested next step", padding=10)
        next_frame.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(
            next_frame,
            textvariable=self.next_step_var,
            wraplength=700,
            style="Card.TLabel",
        ).pack(anchor=tk.W)

        stats_row = ttk.Frame(self.frame)
        stats_row.pack(fill=tk.X, pady=(0, 12))
        self._stat_vars: dict[str, tk.StringVar] = {}
        for key in ("installed", "course", "catalog", "badges"):
            var = tk.StringVar()
            self._stat_vars[key] = var
            box = ttk.Frame(stats_row, style="Card.TFrame", padding=8)
            box.pack(side=tk.LEFT, padx=(0, 10))
            ttk.Label(box, textvariable=var, style="Card.TLabel").pack()

        actions = ttk.LabelFrame(self.frame, text="Quick actions", padding=10)
        actions.pack(fill=tk.X, pady=(0, 12))
        row1 = ttk.Frame(actions)
        row1.pack(fill=tk.X)
        ttk.Button(
            row1,
            text="Start learning",
            style="Accent.TButton",
            command=host.home_go_learn,
        ).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(
            row1,
            text="Install starter pack",
            style="Accent.TButton",
            command=host.home_install_starter,
        ).pack(side=tk.LEFT, padx=8)
        ttk.Button(row1, text="Browse tools", command=host.home_go_tools).pack(
            side=tk.LEFT, padx=8
        )
        ttk.Button(row1, text="How to use this app", command=host.home_show_help).pack(
            side=tk.LEFT, padx=8
        )

        steps_frame = ttk.LabelFrame(self.frame, text="Quick start (first time?)", padding=10)
        steps_frame.pack(fill=tk.BOTH, expand=True)
        steps_text = tk.Text(steps_frame, wrap=tk.WORD, height=10)
        gui_theme.style_text_widget(steps_text)
        steps_text.pack(fill=tk.BOTH, expand=True)
        for i, step in enumerate(user_help.quick_start_steps(), 1):
            steps_text.insert(tk.END, f"  {i}. {step}\n\n")
        steps_text.configure(state=tk.DISABLED)

        links = ttk.Frame(self.frame)
        links.pack(fill=tk.X, pady=(10, 0))
        ttk.Button(links, text="Pentesting overview", command=host.home_show_overview).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(links, text="Glossary", command=host.home_show_glossary).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(links, text="Check for updates", command=host.home_check_updates).pack(
            side=tk.LEFT
        )

        self.refresh()

    def refresh(self) -> None:
        self.next_step_var.set(user_help.suggest_next_step(self.catalog))
        stats = user_help.dashboard_stats(self.catalog)
        for key, var in self._stat_vars.items():
            var.set(stats.get(key, ""))
