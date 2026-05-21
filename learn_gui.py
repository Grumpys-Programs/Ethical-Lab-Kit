"""Learn tab — curriculum browser, lessons, labs, and quizzes."""

from __future__ import annotations

from typing import Any, Protocol

import gui_theme
import learn_support
import user_help
from learn_dialogs import (
    run_lab_dialog,
    run_quiz_dialog,
    show_certificate,
    show_progress_report,
)

# Theme (shared gui_theme)
BG = gui_theme.BG
BG_PANEL = gui_theme.BG_PANEL
FG = gui_theme.FG
FG_DIM = gui_theme.FG_DIM
ACCENT = gui_theme.ACCENT
SELECT = gui_theme.SELECT
WARN = gui_theme.WARN
DONE = gui_theme.SUCCESS


class LearnHost(Protocol):
    """Methods the main app provides to the Learn tab."""

    def learn_install_tools(self, tool_ids: list[str]) -> None: ...
    def learn_launch_tool(self, tool_id: str) -> None: ...
    def learn_show_lab(self, tool_id: str) -> None: ...
    def learn_go_tools_tab(self, tool_id: str | None = None) -> None: ...
    def learn_install_starter_pack(self) -> None: ...


def _split_markdown_checklist(md: str) -> tuple[str, list[str]]:
    """Pull `- [ ]` items out of markdown for interactive checkboxes in the GUI."""
    body_lines: list[str] = []
    items: list[str] = []
    for line in md.splitlines():
        if line.startswith("- [ ]") or line.startswith("- [x]") or line.startswith("- [X]"):
            items.append(line[5:].strip())
        else:
            body_lines.append(line)
    return "\n".join(body_lines), items


def _simple_markdown_to_text(md: str) -> str:
    """Light formatting for tk.Text (no full markdown renderer)."""
    lines: list[str] = []
    for line in md.splitlines():
        if line.startswith("### "):
            lines.append(line[4:].upper())
            lines.append("")
        elif line.startswith("## "):
            lines.append(line[3:])
            lines.append("-" * min(40, len(line)))
        elif line.startswith("# "):
            lines.append(line[2:])
            lines.append("=" * min(40, len(line)))
        elif line.startswith("- [ ]"):
            lines.append("  ☐ " + line[5:].strip())
        elif line.startswith("- [x]") or line.startswith("- [X]"):
            lines.append("  ☑ " + line[5:].strip())
        elif line.startswith("- "):
            lines.append("  • " + line[2:])
        elif line.startswith("|") and "---" not in line:
            lines.append(line)
        else:
            lines.append(line)
    return "\n".join(lines)


class LearnPanel:
    """Build the Learn tab inside a parent frame."""

    def __init__(
        self,
        parent: Any,
        tk: Any,
        ttk: Any,
        messagebox: Any,
        host: LearnHost,
        catalog_tools: list[dict[str, Any]],
    ) -> None:
        self.parent = parent
        self.tk = tk
        self.ttk = ttk
        self.messagebox = messagebox
        self.host = host
        self.catalog_tools = catalog_tools
        self.curriculum = learn_support.load_curriculum()
        self._current_module: dict[str, Any] | None = None
        self._current_lesson: dict[str, Any] | None = None

        self.frame = ttk.Frame(parent, style="Panel.TFrame", padding=8)
        self.frame.pack(fill=tk.BOTH, expand=True)

        top = ttk.Frame(self.frame)
        top.pack(fill=tk.X, pady=(0, 8))
        title = self.curriculum.get("title", "Learn")
        ttk.Label(top, text=title, style="Header.TLabel").pack(anchor=tk.W)
        ttk.Label(
            top,
            text=self.curriculum.get("subtitle", ""),
            style="Dim.TLabel",
        ).pack(anchor=tk.W)
        ttk.Label(
            top,
            text=user_help.learn_tab_intro(),
            style="Dim.TLabel",
            wraplength=680,
        ).pack(anchor=tk.W, pady=(6, 0))
        self.progress_var = tk.StringVar()
        ttk.Label(top, textvariable=self.progress_var, style="Dim.TLabel").pack(
            anchor=tk.W, pady=(4, 0)
        )
        top_btns = ttk.Frame(top)
        top_btns.pack(anchor=tk.W, pady=(6, 0))
        self.btn_continue = ttk.Button(
            top_btns,
            text="Continue learning",
            style="Accent.TButton",
            command=self._continue,
        )
        self.btn_continue.pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            top_btns,
            text="Install starter pack",
            style="Accent.TButton",
            command=self._install_starter_pack,
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(top_btns, text="Progress report", command=self._show_progress).pack(
            side=tk.LEFT, padx=4
        )
        self.btn_cert = ttk.Button(
            top_btns, text="Certificate", command=self._show_certificate, state=tk.DISABLED
        )
        self.btn_cert.pack(side=tk.LEFT, padx=4)
        ttk.Button(top_btns, text="Refresh", command=self._refresh_all).pack(side=tk.LEFT)

        self._learn_paned = tk.PanedWindow(self.frame, orient=tk.HORIZONTAL)
        gui_theme.style_paned_window(self._learn_paned, tk)
        self._learn_paned.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        # Modules
        self._mod_frame = ttk.Frame(self._learn_paned, style="Panel.TFrame", padding=4)
        self._learn_paned.add(self._mod_frame, minsize=200, width=240, stretch="never")
        ttk.Label(self._mod_frame, text="Modules").pack(anchor=tk.W)
        mod_box = ttk.Frame(self._mod_frame)
        mod_box.pack(fill=tk.BOTH, expand=True, pady=4)
        mod_box.columnconfigure(0, weight=1)
        mod_box.rowconfigure(0, weight=1)
        mod_scroll_y = ttk.Scrollbar(mod_box, orient=tk.VERTICAL)
        mod_scroll_x = ttk.Scrollbar(mod_box, orient=tk.HORIZONTAL)
        self.module_list = tk.Listbox(
            mod_box,
            height=14,
            yscrollcommand=mod_scroll_y.set,
            xscrollcommand=mod_scroll_x.set,
            exportselection=False,
        )
        gui_theme.style_listbox(self.module_list)
        mod_scroll_y.config(command=self.module_list.yview)
        mod_scroll_x.config(command=self.module_list.xview)
        self.module_list.grid(row=0, column=0, sticky="nsew")
        mod_scroll_y.grid(row=0, column=1, sticky="ns")
        mod_scroll_x.grid(row=1, column=0, sticky="ew")
        self.module_list.bind("<<ListboxSelect>>", self._on_module_select)

        # Lessons
        self._les_frame = ttk.Frame(self._learn_paned, style="Panel.TFrame", padding=4)
        self._learn_paned.add(self._les_frame, minsize=180, width=220, stretch="never")
        ttk.Label(self._les_frame, text="Lessons").pack(anchor=tk.W)
        les_box = ttk.Frame(self._les_frame)
        les_box.pack(fill=tk.BOTH, expand=True, pady=4)
        les_box.columnconfigure(0, weight=1)
        les_box.rowconfigure(0, weight=1)
        les_scroll_y = ttk.Scrollbar(les_box, orient=tk.VERTICAL)
        les_scroll_x = ttk.Scrollbar(les_box, orient=tk.HORIZONTAL)
        self.lesson_list = tk.Listbox(
            les_box,
            height=14,
            yscrollcommand=les_scroll_y.set,
            xscrollcommand=les_scroll_x.set,
            exportselection=False,
        )
        gui_theme.style_listbox(self.lesson_list)
        les_scroll_y.config(command=self.lesson_list.yview)
        les_scroll_x.config(command=self.lesson_list.xview)
        self.lesson_list.grid(row=0, column=0, sticky="nsew")
        les_scroll_y.grid(row=0, column=1, sticky="ns")
        les_scroll_x.grid(row=1, column=0, sticky="ew")
        self.lesson_list.bind("<<ListboxSelect>>", self._on_lesson_select)

        # Content
        content_frame = ttk.Frame(self._learn_paned, style="Panel.TFrame", padding=4)
        self._learn_paned.add(content_frame, minsize=320, stretch="always")
        ttk.Label(content_frame, text="Lesson").pack(anchor=tk.W)
        self.lesson_title_var = tk.StringVar(value="Select a lesson")
        ttk.Label(
            content_frame,
            textvariable=self.lesson_title_var,
            style="PanelTitle.TLabel",
        ).pack(anchor=tk.W, pady=(2, 4))
        self.lesson_status_var = tk.StringVar(
            value="Select a lesson. Progress is saved when you click Mark complete."
        )
        ttk.Label(
            content_frame,
            textvariable=self.lesson_status_var,
            style="CardDim.TLabel",
            wraplength=520,
        ).pack(anchor=tk.W, pady=(0, 6))

        self.text_frame = ttk.Frame(content_frame)
        self.text_frame.pack(fill=tk.BOTH, expand=True)
        text_frame = self.text_frame
        yscroll = ttk.Scrollbar(text_frame, orient=tk.VERTICAL)
        self.lesson_text = tk.Text(text_frame, wrap=tk.WORD, yscrollcommand=yscroll.set)
        gui_theme.style_text_widget(self.lesson_text)
        yscroll.config(command=self.lesson_text.yview)
        self.lesson_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        yscroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.lesson_text.configure(state=tk.DISABLED)

        self.checklist_frame = ttk.LabelFrame(
            content_frame, text="Lab checklist", padding=6
        )
        self._checklist_vars: list[Any] = []

        self.btn_row = ttk.Frame(content_frame)
        self.btn_row.pack(fill=tk.X, pady=(8, 0))
        btn_row = self.btn_row
        self.btn_complete = ttk.Button(
            btn_row,
            text="Mark complete",
            style="Accent.TButton",
            command=self._mark_complete,
            state=tk.DISABLED,
        )
        self.btn_complete.grid(row=0, column=0, padx=(0, 4), sticky=tk.W)
        self.btn_install = ttk.Button(
            btn_row, text="Install tools", command=self._install_lesson_tools, state=tk.DISABLED
        )
        self.btn_install.grid(row=0, column=1, padx=4, sticky=tk.W)
        self.btn_launch = ttk.Button(
            btn_row, text="Launch helper", command=self._launch_lesson_tool, state=tk.DISABLED
        )
        self.btn_launch.grid(row=0, column=2, padx=4, sticky=tk.W)
        self.btn_lab = ttk.Button(
            btn_row, text="Practice lab", command=self._practice_lab, state=tk.DISABLED
        )
        self.btn_lab.grid(row=0, column=3, padx=4, sticky=tk.W)
        self.btn_quiz = ttk.Button(
            btn_row, text="Module quiz", command=self._run_quiz, state=tk.DISABLED
        )
        self.btn_quiz.grid(row=0, column=4, padx=4, sticky=tk.W)
        ttk.Button(
            btn_row, text="Open in Tools tab", command=self._open_tools_tab
        ).grid(row=0, column=5, padx=4, sticky=tk.W)

        self._populate_modules()
        self._update_progress_label()
        self.frame.after(150, self._sync_learn_pane_widths)
        gui_theme.add_tooltip(
            self.btn_continue, user_help.button_tooltip("continue_learning"), tk
        )
        gui_theme.add_tooltip(
            self.btn_complete, user_help.button_tooltip("mark_complete"), tk
        )

    def _fit_listbox(self, lb: Any) -> None:
        """Size listbox and its pane so full row text is visible without manual resize."""
        chars = gui_theme.listbox_measure_width(lb)
        lb.configure(width=chars)
        lb.xview_moveto(0)

    def _sync_learn_pane_widths(self) -> None:
        """Widen module/lesson panes to fit titles; cap so lesson content keeps space."""
        self.frame.update_idletasks()
        total = max(self.frame.winfo_width(), 900)
        cap_each = max(260, int(total * 0.32))
        mod_px = min(gui_theme.listbox_pixel_width(self.module_list), cap_each)
        les_px = min(gui_theme.listbox_pixel_width(self.lesson_list), cap_each)
        mod_px = max(mod_px, 220)
        les_px = max(les_px, 200)
        try:
            self._learn_paned.paneconfigure(self._mod_frame, width=mod_px, minsize=mod_px)
            self._learn_paned.paneconfigure(self._les_frame, width=les_px, minsize=les_px)
        except self.tk.TclError:
            pass

    def _update_progress_label(self) -> None:
        pct = learn_support.course_progress_percent()
        badges = learn_support.badges_earned()
        badge_txt = f" | Badges: {len(badges)}" if badges else ""
        self.progress_var.set(f"Overall progress: {pct}%{badge_txt}")
        if learn_support.course_complete():
            self.btn_cert.configure(state=self.tk.NORMAL)
        else:
            self.btn_cert.configure(state=self.tk.DISABLED)

    def _populate_modules(self) -> None:
        self.module_list.delete(0, self.tk.END)
        self._module_indices: list[dict[str, Any]] = []
        for mod in self.curriculum.get("modules", []):
            if not learn_support.module_unlocked(mod):
                label = f"🔒 {mod.get('title', '')}"
            else:
                pct = learn_support.module_progress_percent(mod)
                label = f"{mod.get('title', '')}  ({pct}%)"
            self.module_list.insert(self.tk.END, label)
            self._module_indices.append(mod)
        self._fit_listbox(self.module_list)
        self._sync_learn_pane_widths()

    def _on_module_select(self, _evt: object = None) -> None:
        sel = self.module_list.curselection()
        if not sel:
            return
        mod = self._module_indices[sel[0]]
        if not learn_support.module_unlocked(mod):
            self.messagebox.showinfo(
                "Locked",
                "Finish the previous module's lessons and pass its quiz to unlock this module.",
            )
            return
        self._current_module = mod
        self._populate_lessons(mod)

    def _populate_lessons(self, mod: dict[str, Any]) -> None:
        self.lesson_list.delete(0, self.tk.END)
        self._lesson_indices: list[dict[str, Any]] = []
        mid = mod.get("id", "")
        for les in mod.get("lessons", []):
            lid = les.get("id", "")
            mark = "✓ " if learn_support.is_lesson_complete(mid, lid) else "   "
            self.lesson_list.insert(self.tk.END, f"{mark}{les.get('title', lid)}")
            self._lesson_indices.append(les)
        if mod.get("quiz"):
            qmark = "✓ " if learn_support.is_quiz_passed(mid) else "   "
            self.lesson_list.insert(self.tk.END, f"{qmark}[Quiz] {mod['quiz'].get('title', 'Review')}")
            self._lesson_indices.append({"id": "__quiz__", "title": "Quiz"})
        self._fit_listbox(self.lesson_list)
        self._sync_learn_pane_widths()

    def _on_lesson_select(self, _evt: object = None) -> None:
        if not self._current_module:
            return
        sel = self.lesson_list.curselection()
        if not sel:
            return
        les = self._lesson_indices[sel[0]]
        if les.get("id") == "__quiz__":
            self._run_quiz()
            return
        self._current_lesson = les
        mid = self._current_module["id"]
        lid = les["id"]
        learn_support.set_last_lesson(mid, lid)
        self._show_lesson_content(self._current_module, les)

    def _show_lesson_content(self, mod: dict[str, Any], les: dict[str, Any]) -> None:
        mid, lid = mod["id"], les["id"]
        done = learn_support.is_lesson_complete(mid, lid)
        title = les.get("title", "")
        if done:
            title += "  ✓"
        self.lesson_title_var.set(title)
        raw_md = learn_support.load_lesson_markdown(les)
        raw_md, checklist_items = _split_markdown_checklist(raw_md)
        self._build_checklist_ui(mid, lid, checklist_items)
        body = _simple_markdown_to_text(raw_md)
        lab = learn_support.get_lesson_lab(mod, les)
        if lab:
            body += "\n\n── Lab ──\n"
            for i, step in enumerate(lab.get("steps", []), 1):
                body += f"  {i}. {step}\n"
            body += f"\nSuccess: {lab.get('success', '')}\n"
            if lab.get("hint"):
                body += f"Hint: {lab['hint']}\n"
        self.lesson_text.configure(state=self.tk.NORMAL)
        self.lesson_text.delete("1.0", self.tk.END)
        self.lesson_text.insert(self.tk.END, body)
        self.lesson_text.configure(state=self.tk.DISABLED)

        self.btn_complete.configure(state=self.tk.NORMAL)
        tools = les.get("tools", [])
        lab = les.get("lab_tool")
        if les.get("install_starter"):
            self.btn_install.configure(
                text="Install starter pack",
                command=self._install_starter_pack,
                style="Accent.TButton",
                state=self.tk.NORMAL,
            )
        else:
            self.btn_install.configure(
                text="Install tools",
                command=self._install_lesson_tools,
                style="TButton",
                state=self.tk.NORMAL if tools else self.tk.DISABLED,
            )
        self.btn_launch.configure(
            state=self.tk.NORMAL if (lab or tools) else self.tk.DISABLED
        )
        self.btn_lab.configure(state=self.tk.NORMAL if lab else self.tk.DISABLED)
        mod = self._current_module
        self.btn_quiz.configure(
            state=self.tk.NORMAL if mod and mod.get("quiz") else self.tk.DISABLED
        )
        self._update_lesson_status(done, checklist_items)

    def _clear_checklist_ui(self) -> None:
        for w in self.checklist_frame.winfo_children():
            w.destroy()
        self._checklist_vars = []

    def _build_checklist_ui(
        self, module_id: str, lesson_id: str, items: list[str]
    ) -> None:
        self._clear_checklist_ui()
        if not items:
            self.checklist_frame.pack_forget()
            return
        saved = learn_support.get_checklist_state(module_id, lesson_id, len(items))
        for i, label in enumerate(items):
            var = self.tk.BooleanVar(value=saved[i])
            self._checklist_vars.append(var)

            def _toggle(idx: int = i, v: Any = var) -> None:
                if not self._current_module or not self._current_lesson:
                    return
                states = [bv.get() for bv in self._checklist_vars]
                learn_support.set_checklist_state(
                    self._current_module["id"], self._current_lesson["id"], states
                )
                done = learn_support.is_lesson_complete(
                    self._current_module["id"], self._current_lesson["id"]
                )
                self._update_lesson_status(done, items)

            self.ttk.Checkbutton(
                self.checklist_frame,
                text=label,
                variable=var,
                command=_toggle,
            ).pack(anchor=self.tk.W, pady=2)
        self.checklist_frame.pack(
            fill=self.tk.X, pady=(6, 0), after=self.text_frame, before=self.btn_row
        )

    def _update_lesson_status(self, done: bool, checklist_items: list[str]) -> None:
        if done:
            self.lesson_status_var.set(
                "This lesson is marked complete — it counts toward your module % "
                "and overall course progress."
            )
            return
        if checklist_items:
            n = sum(1 for v in self._checklist_vars if v.get())
            total = len(checklist_items)
            self.lesson_status_var.set(
                f"Check each step below ({n}/{total}), then click Mark complete. "
                "Checklist progress is saved on this device; only Mark complete "
                "updates the lesson list and module %."
            )
        else:
            self.lesson_status_var.set(
                "When you finish the lesson, click Mark complete. "
                "That updates the lesson list (✓) and your module progress."
            )

    def _mark_complete(self) -> None:
        if not self._current_module or not self._current_lesson:
            return
        learn_support.mark_lesson_complete(
            self._current_module["id"], self._current_lesson["id"]
        )
        self._refresh_all()
        self._show_lesson_content(self._current_module, self._current_lesson)

    def _install_starter_pack(self) -> None:
        self.host.learn_install_starter_pack()

    def _install_lesson_tools(self) -> None:
        if not self._current_lesson:
            return
        ids = self._current_lesson.get("tools", [])
        if ids:
            self.host.learn_install_tools(ids)

    def _launch_lesson_tool(self) -> None:
        if not self._current_lesson:
            return
        tid = self._current_lesson.get("lab_tool") or (
            self._current_lesson.get("tools", [None])[0]
        )
        if tid:
            self.host.learn_launch_tool(tid)

    def _practice_lab(self) -> None:
        if not self._current_module or not self._current_lesson:
            return
        run_lab_dialog(
            self.parent,
            self.tk,
            self.ttk,
            self._current_module,
            self._current_lesson,
            on_launch_tool=self.host.learn_launch_tool,
        )
        self._refresh_all()

    def _show_progress(self) -> None:
        show_progress_report(self.parent, self.tk, self.ttk)

    def _show_certificate(self) -> None:
        if learn_support.course_complete():
            show_certificate(self.parent, self.tk, self.ttk)
        else:
            self.messagebox.showinfo(
                "Certificate",
                f"Complete all modules and quizzes first.\n"
                f"Current progress: {learn_support.course_progress_percent()}%",
            )

    def _open_tools_tab(self) -> None:
        tid = None
        if self._current_lesson:
            tools = self._current_lesson.get("tools", [])
            tid = self._current_lesson.get("lab_tool") or (tools[0] if tools else None)
        self.host.learn_go_tools_tab(tid)

    def _run_quiz(self) -> None:
        if not self._current_module:
            return
        if run_quiz_dialog(self.parent, self.tk, self.ttk, self._current_module):
            self.messagebox.showinfo(
                "Quiz passed",
                "Module quiz complete! The next module is unlocked if available.",
            )
        self._refresh_all()

    def _continue(self) -> None:
        cont = learn_support.find_continue_lesson()
        if not cont:
            if learn_support.course_complete():
                self._show_certificate()
            else:
                self.messagebox.showinfo("Learn", "You have completed all lessons!")
            return
        mid, lid = cont
        mod = learn_support.module_by_id(mid)
        if not mod:
            return
        self._current_module = mod
        self._populate_modules()
        for i, m in enumerate(self._module_indices):
            if m.get("id") == mid:
                self.module_list.selection_clear(0, self.tk.END)
                self.module_list.selection_set(i)
                self.module_list.see(i)
                break
        self._populate_lessons(mod)
        if lid == "__quiz__":
            self._run_quiz()
            return
        for j, les in enumerate(self._lesson_indices):
            if les.get("id") == lid:
                self.lesson_list.selection_clear(0, self.tk.END)
                self.lesson_list.selection_set(j)
                self.lesson_list.see(j)
                self._current_lesson = les
                self._show_lesson_content(mod, les)
                break

    def _refresh_all(self) -> None:
        mod = self._current_module
        les = self._current_lesson
        self._populate_modules()
        if mod and learn_support.module_unlocked(mod):
            for i, m in enumerate(self._module_indices):
                if m.get("id") == mod.get("id"):
                    self.module_list.selection_set(i)
                    break
            self._populate_lessons(mod)
            if les:
                for j, l in enumerate(self._lesson_indices):
                    if l.get("id") == les.get("id"):
                        self.lesson_list.selection_set(j)
                        break
                self._show_lesson_content(mod, les)
        self._update_progress_label()
