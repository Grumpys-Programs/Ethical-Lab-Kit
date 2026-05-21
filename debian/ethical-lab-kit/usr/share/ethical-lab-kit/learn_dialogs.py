"""Quiz, lab, and certificate dialogs for the Learn tab."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import gui_theme
import learn_support


def run_quiz_dialog(parent: Any, tk: Any, ttk: Any, module: dict[str, Any]) -> bool:
    """Show multiple-choice quiz. Returns True if passed."""
    quiz = module.get("quiz") or {}
    questions = list(quiz.get("questions", []))
    if not questions:
        return False

    win = tk.Toplevel(parent)
    win.title(quiz.get("title", "Module quiz"))
    win.geometry("520x420")
    win.transient(parent)
    win.grab_set()
    gui_theme.style_toplevel(win, tk, ttk)

    passed = tk.BooleanVar(value=False)
    state: dict[str, Any] = {"index": 0, "correct": 0}
    var = tk.IntVar(value=-1)

    frame = ttk.Frame(win, padding=12)
    frame.pack(fill=tk.BOTH, expand=True)

    title_lbl = ttk.Label(frame, text="", style="Title.TLabel", wraplength=480)
    title_lbl.pack(anchor=tk.W, pady=(0, 8))

    choices_frame = ttk.Frame(frame)
    choices_frame.pack(fill=tk.BOTH, expand=True)

    feedback = ttk.Label(frame, text="", wraplength=480)
    feedback.pack(anchor=tk.W, pady=8)

    btn_row = ttk.Frame(frame)
    btn_row.pack(fill=tk.X)

    def show_question() -> None:
        for w in choices_frame.winfo_children():
            w.destroy()
        i = state["index"]
        if i >= len(questions):
            finish()
            return
        q = questions[i]
        title_lbl.configure(
            text=f"Question {i + 1} of {len(questions)}\n\n{q.get('prompt', '')}"
        )
        var.set(-1)
        feedback.configure(text="")
        for j, choice in enumerate(q.get("choices", [])):
            ttk.Radiobutton(
                choices_frame,
                text=choice,
                variable=var,
                value=j,
            ).pack(anchor=tk.W, pady=3)
        submit_btn.configure(state=tk.NORMAL)

    def finish() -> None:
        needed = len(questions)
        ok = state["correct"] >= needed
        passed.set(ok)
        if ok:
            learn_support.mark_quiz_passed(module["id"])
            title_lbl.configure(text="Quiz passed!")
            feedback.configure(text="Nice work. The next module is unlocked.")
        else:
            title_lbl.configure(text="Review the lessons")
            feedback.configure(
                text=f"You got {state['correct']} of {needed} correct. Re-read the module and try again."
            )
        submit_btn.configure(text="Close", command=win.destroy)
        submit_btn.configure(state=tk.NORMAL)

    def submit() -> None:
        i = state["index"]
        if i >= len(questions):
            win.destroy()
            return
        pick = var.get()
        if pick < 0:
            feedback.configure(text="Select an answer first.")
            return
        q = questions[i]
        if pick == int(q.get("answer", 0)):
            state["correct"] += 1
            feedback.configure(text="Correct!")
        else:
            correct_idx = int(q.get("answer", 0))
            choices = q.get("choices", [])
            right = choices[correct_idx] if correct_idx < len(choices) else ""
            feedback.configure(text=f"Not quite. Best answer: {right}")
        state["index"] += 1
        win.after(800, show_question)

    submit_btn = ttk.Button(
        btn_row, text="Submit answer", style="Accent.TButton", command=submit
    )
    submit_btn.pack(side=tk.LEFT)
    ttk.Button(btn_row, text="Cancel", command=win.destroy).pack(side=tk.RIGHT)

    show_question()
    win.wait_window()
    return passed.get()


def run_lab_dialog(
    parent: Any,
    tk: Any,
    ttk: Any,
    module: dict[str, Any],
    lesson: dict[str, Any],
    *,
    on_launch_tool: Any = None,
) -> None:
    """Guided lab with steps, hint, optional output check."""
    lab = learn_support.get_lesson_lab(module, lesson)
    if not lab:
        return

    win = tk.Toplevel(parent)
    win.title(f"Lab — {lab.get('title', 'Practice')}")
    win.geometry("560x480")
    win.transient(parent)
    gui_theme.style_toplevel(win, tk, ttk)

    frame = ttk.Frame(win, padding=12)
    frame.pack(fill=tk.BOTH, expand=True)

    ttk.Label(frame, text=lab.get("title", "Lab"), style="Title.TLabel").pack(anchor=tk.W)
    steps = lab.get("steps", [])
    steps_txt = "\n".join(f"  {i + 1}. {s}" for i, s in enumerate(steps))
    box = tk.Text(frame, wrap=tk.WORD, height=8)
    gui_theme.style_text_widget(box)
    box.pack(fill=tk.X, pady=6)
    box.insert("1.0", steps_txt + "\n\nSuccess:\n  " + lab.get("success", ""))
    if lab.get("hint"):
        box.insert(tk.END, "\n\nHint:\n  " + lab["hint"])
    box.configure(state=tk.DISABLED)

    if on_launch_tool and lesson.get("lab_tool"):
        ttk.Button(
            frame,
            text=f"Launch {lesson.get('lab_tool')} helper",
            command=lambda: on_launch_tool(lesson["lab_tool"]),
        ).pack(anchor=tk.W, pady=4)

    ttk.Label(frame, text="Paste command output (optional):").pack(anchor=tk.W, pady=(8, 0))
    output = tk.Text(frame, wrap=tk.WORD, height=6, font=gui_theme.font(9, mono=True))
    gui_theme.style_text_widget(output)
    output.pack(fill=tk.BOTH, expand=True, pady=4)

    result = ttk.Label(frame, text="", wraplength=500)
    result.pack(anchor=tk.W)

    def check() -> None:
        text = output.get("1.0", tk.END)
        ok, msg = learn_support.validate_lab_output(lab, text)
        result.configure(text=msg)

    def complete() -> None:
        learn_support.mark_lesson_complete(module["id"], lesson["id"])
        result.configure(text="Lesson marked complete.")
        win.after(600, win.destroy)

    row = ttk.Frame(frame)
    row.pack(fill=tk.X, pady=8)
    ttk.Button(row, text="Check output", command=check).pack(side=tk.LEFT, padx=(0, 6))
    ttk.Button(
        row, text="Mark lab complete", style="Accent.TButton", command=complete
    ).pack(side=tk.LEFT)
    ttk.Button(row, text="Close", command=win.destroy).pack(side=tk.RIGHT)


def show_certificate(parent: Any, tk: Any, ttk: Any) -> None:
    """Show local completion certificate when course is finished."""
    report = learn_support.certificate_text()
    win = tk.Toplevel(parent)
    win.title("Course complete")
    win.geometry("520x400")
    win.transient(parent)
    gui_theme.style_toplevel(win, tk, ttk)
    frame = ttk.Frame(win, padding=12)
    frame.pack(fill=tk.BOTH, expand=True)
    text = tk.Text(frame, wrap=tk.WORD)
    gui_theme.style_text_widget(text)
    text.pack(fill=tk.BOTH, expand=True)
    text.insert("1.0", report)
    text.configure(state=tk.DISABLED)
    row = ttk.Frame(frame)
    row.pack(fill=tk.X, pady=8)

    def save() -> None:
        path = learn_support.save_certificate_file(report)
        result.configure(text=f"Saved to: {path}")

    result = ttk.Label(frame, text="")
    result.pack(anchor=tk.W)
    ttk.Button(row, text="Save to file", command=save).pack(side=tk.LEFT)
    ttk.Button(row, text="Close", command=win.destroy).pack(side=tk.RIGHT)


def show_progress_report(parent: Any, tk: Any, ttk: Any) -> None:
    report = learn_support.export_progress_report()
    win = tk.Toplevel(parent)
    win.title("Learning progress")
    win.geometry("500x400")
    win.transient(parent)
    gui_theme.style_toplevel(win, tk, ttk)
    frame = ttk.Frame(win, padding=12)
    frame.pack(fill=tk.BOTH, expand=True)
    text = tk.Text(frame, wrap=tk.WORD)
    gui_theme.style_text_widget(text)
    text.pack(fill=tk.BOTH, expand=True)
    text.insert("1.0", report)
    ttk.Button(frame, text="Close", command=win.destroy).pack(pady=8)
