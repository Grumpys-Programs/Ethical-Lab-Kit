"""Curriculum loading and learning progress for the pentest learning program."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from beginner_support import load_settings, save_settings

SCRIPT_DIR = Path(__file__).resolve().parent
CURRICULUM_PATH = SCRIPT_DIR / "curriculum.json"
LESSONS_DIR = SCRIPT_DIR / "lessons"

_curriculum_cache: dict[str, Any] | None = None


def reload_curriculum() -> dict[str, Any]:
    global _curriculum_cache
    _curriculum_cache = None
    return load_curriculum()


def load_curriculum() -> dict[str, Any]:
    global _curriculum_cache
    if _curriculum_cache is not None:
        return _curriculum_cache
    if not CURRICULUM_PATH.is_file():
        _curriculum_cache = {"title": "Learn", "modules": []}
        return _curriculum_cache
    with CURRICULUM_PATH.open(encoding="utf-8") as f:
        _curriculum_cache = json.load(f)
    return _curriculum_cache


def _lesson_key(module_id: str, lesson_id: str) -> str:
    return f"{module_id}/{lesson_id}"


def get_progress() -> dict[str, Any]:
    s = load_settings()
    learn = s.get("learn_progress")
    if not isinstance(learn, dict):
        learn = {
            "completed_lessons": [],
            "quiz_passed": [],
            "checklists": {},
            "last_module": "",
            "last_lesson": "",
        }
    learn.setdefault("completed_lessons", [])
    learn.setdefault("quiz_passed", [])
    learn.setdefault("checklists", {})
    return learn


def _save_progress(learn: dict[str, Any]) -> None:
    s = load_settings()
    s["learn_progress"] = learn
    save_settings(s)


def is_lesson_complete(module_id: str, lesson_id: str) -> bool:
    key = _lesson_key(module_id, lesson_id)
    return key in get_progress().get("completed_lessons", [])


def is_quiz_passed(module_id: str) -> bool:
    return module_id in get_progress().get("quiz_passed", [])


def get_checklist_state(module_id: str, lesson_id: str, count: int) -> list[bool]:
    """Saved checkbox states for a lesson's lab checklist (length matches item count)."""
    key = _lesson_key(module_id, lesson_id)
    raw = get_progress().get("checklists", {}).get(key, [])
    if not isinstance(raw, list):
        return [False] * count
    out = [bool(x) for x in raw[:count]]
    while len(out) < count:
        out.append(False)
    return out


def set_checklist_state(module_id: str, lesson_id: str, states: list[bool]) -> None:
    learn = get_progress()
    learn.setdefault("checklists", {})
    learn["checklists"][_lesson_key(module_id, lesson_id)] = [bool(x) for x in states]
    _save_progress(learn)


def mark_lesson_complete(module_id: str, lesson_id: str) -> None:
    learn = get_progress()
    key = _lesson_key(module_id, lesson_id)
    if key not in learn["completed_lessons"]:
        learn["completed_lessons"].append(key)
    learn["last_module"] = module_id
    learn["last_lesson"] = lesson_id
    _save_progress(learn)


def mark_quiz_passed(module_id: str) -> None:
    learn = get_progress()
    if module_id not in learn["quiz_passed"]:
        learn["quiz_passed"].append(module_id)
    _save_progress(learn)


def set_last_lesson(module_id: str, lesson_id: str) -> None:
    learn = get_progress()
    learn["last_module"] = module_id
    learn["last_lesson"] = lesson_id
    _save_progress(learn)


def module_by_id(module_id: str) -> dict[str, Any] | None:
    for mod in load_curriculum().get("modules", []):
        if mod.get("id") == module_id:
            return mod
    return None


def lesson_in_module(module: dict[str, Any], lesson_id: str) -> dict[str, Any] | None:
    for les in module.get("lessons", []):
        if les.get("id") == lesson_id:
            return les
    return None


def module_unlocked(module: dict[str, Any]) -> bool:
    req = module.get("requires_module")
    if not req:
        return True
    mod = module_by_id(req)
    if not mod:
        return True
    return module_all_lessons_complete(mod) and is_quiz_passed(req)


def module_all_lessons_complete(module: dict[str, Any]) -> bool:
    mid = module.get("id", "")
    for les in module.get("lessons", []):
        if not is_lesson_complete(mid, les.get("id", "")):
            return False
    return bool(module.get("lessons"))


def module_progress_percent(module: dict[str, Any]) -> int:
    lessons = module.get("lessons", [])
    if not lessons:
        return 0
    mid = module.get("id", "")
    done = sum(1 for les in lessons if is_lesson_complete(mid, les.get("id", "")))
    total = len(lessons) + (1 if module.get("quiz") else 0)
    if module.get("quiz") and is_quiz_passed(mid):
        done += 1
    return int(100 * done / total) if total else 0


def course_progress_percent() -> int:
    modules = load_curriculum().get("modules", [])
    if not modules:
        return 0
    return int(sum(module_progress_percent(m) for m in modules) / len(modules))


def load_lesson_markdown(lesson: dict[str, Any]) -> str:
    fname = lesson.get("lesson_file", "")
    if not fname:
        return "(No lesson content file configured.)"
    path = LESSONS_DIR / fname
    if not path.is_file():
        return f"(Lesson file not found: {path})"
    return path.read_text(encoding="utf-8")


def find_continue_lesson() -> tuple[str, str] | None:
    """Return (module_id, lesson_id) for resume, or first incomplete."""
    learn = get_progress()
    if learn.get("last_module") and learn.get("last_lesson"):
        mod = module_by_id(learn["last_module"])
        if mod and module_unlocked(mod):
            if lesson_in_module(mod, learn["last_lesson"]):
                return learn["last_module"], learn["last_lesson"]
    for mod in load_curriculum().get("modules", []):
        if not module_unlocked(mod):
            continue
        mid = mod.get("id", "")
        for les in mod.get("lessons", []):
            lid = les.get("id", "")
            if not is_lesson_complete(mid, lid):
                return mid, lid
        if mod.get("quiz") and not is_quiz_passed(mid):
            return mid, "__quiz__"
    return None


def iter_lessons() -> list[tuple[dict[str, Any], dict[str, Any]]]:
    out: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for mod in load_curriculum().get("modules", []):
        for les in mod.get("lessons", []):
            out.append((mod, les))
    return out


def get_lesson_lab(module: dict[str, Any], lesson: dict[str, Any]) -> dict[str, Any] | None:
    """Merge curriculum lab block with beginner_content exercise for lab_tool."""
    lab = lesson.get("lab")
    if isinstance(lab, dict) and lab:
        merged = dict(lab)
    else:
        tid = lesson.get("lab_tool")
        if not tid:
            return None
        merged = {"title": f"Practice with {tid}", "steps": [], "success": ""}
    tid = lesson.get("lab_tool") or merged.get("tool")
    if tid:
        try:
            import beginner_support

            ex = beginner_support.tool_exercise(tid)
            if ex:
                merged.setdefault("title", ex.get("title", merged.get("title", "Lab")))
                merged.setdefault("steps", ex.get("steps", []))
                merged.setdefault("success", ex.get("success", ""))
            tips = beginner_support.tool_tips(tid)
            if tips.get("when") and not merged.get("hint"):
                merged["hint"] = tips["when"]
        except ImportError:
            pass
    patterns = merged.get("success_patterns") or merged.get("success_pattern")
    if isinstance(patterns, str):
        merged["success_patterns"] = [patterns]
    return merged if merged.get("steps") or merged.get("title") else None


def validate_lab_output(lab: dict[str, Any], output: str) -> tuple[bool, str]:
    """Check pasted output against optional success_patterns (any match = pass)."""
    patterns = lab.get("success_patterns", [])
    if not patterns:
        return False, "No automatic check — review the success criteria above."
    low = output.lower()
    matched = [p for p in patterns if p.lower() in low]
    if matched:
        return True, f"Looks good — found expected output ({matched[0]!r})."
    return (
        False,
        "Output does not match expected patterns yet. "
        f"Look for: {', '.join(repr(p) for p in patterns[:3])}",
    )


def course_complete() -> bool:
    for mod in load_curriculum().get("modules", []):
        if not module_unlocked(mod):
            return False
        if not module_all_lessons_complete(mod):
            return False
        if mod.get("quiz") and not is_quiz_passed(mod.get("id", "")):
            return False
    return bool(load_curriculum().get("modules"))


def badges_earned() -> list[str]:
    badges: list[str] = []
    for mod in load_curriculum().get("modules", []):
        mid = mod.get("id", "")
        if is_quiz_passed(mid):
            badges.append(mod.get("title", mid))
    if course_complete():
        badges.append("Course graduate")
    return badges


def export_progress_report() -> str:
    cur = load_curriculum()
    lines = [
        cur.get("title", "Course"),
        cur.get("subtitle", ""),
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"Overall progress: {course_progress_percent()}%",
        "",
    ]
    for mod in cur.get("modules", []):
        mid = mod.get("id", "")
        lock = " [locked]" if not module_unlocked(mod) else ""
        lines.append(f"{mod.get('title', mid)} — {module_progress_percent(mod)}%{lock}")
        for les in mod.get("lessons", []):
            lid = les.get("id", "")
            mark = "✓" if is_lesson_complete(mid, lid) else " "
            lines.append(f"  {mark} {les.get('title', lid)}")
        if mod.get("quiz"):
            qm = "✓" if is_quiz_passed(mid) else " "
            lines.append(f"  {qm} Quiz: {mod['quiz'].get('title', 'Review')}")
        lines.append("")
    lines.append("Badges: " + (", ".join(badges_earned()) or "none yet"))
    cont = find_continue_lesson()
    if cont:
        lines.append(f"Continue: module {cont[0]}, lesson {cont[1]}")
    return "\n".join(lines)


def certificate_text() -> str:
    cur = load_curriculum()
    name = Path.home().name
    date = datetime.now().strftime("%B %d, %Y")
    return f"""
═══════════════════════════════════════════════════════════
  CERTIFICATE OF COMPLETION
  {cur.get('title', 'Ethical Lab Kit')}
═══════════════════════════════════════════════════════════

  This certifies that

       {name}

  has completed all modules and quizzes in the
  Ethical Lab Kit learning program on

       {date}

  Modules completed:
{chr(10).join('    • ' + b for b in badges_earned() if b != 'Course graduate')}

  Reminder: Only use these skills on systems you are
  authorized to test. This is a local practice certificate.

═══════════════════════════════════════════════════════════
"""


def save_certificate_file(text: str) -> str:
    folder = Path.home() / ".pentest-installer"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = folder / f"certificate-{datetime.now().strftime('%Y%m%d')}.txt"
    path.write_text(text.strip() + "\n", encoding="utf-8")
    learn = get_progress()
    learn["certificate_earned"] = datetime.now().isoformat()
    _save_progress(learn)
    return str(path)
