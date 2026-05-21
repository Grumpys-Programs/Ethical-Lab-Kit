"""User-facing guidance, next-step hints, and help text for the GUI."""

from __future__ import annotations

from typing import Any

import beginner_support


def ui_config() -> dict[str, Any]:
    return beginner_support.load_beginner_content().get("ui", {})


def quick_start_steps() -> list[str]:
    steps = ui_config().get("quick_start", [])
    if steps:
        return list(steps)
    return [
        "Read the safety note — only test systems you own or have permission to audit.",
        "Open the Learn tab and click Continue learning (Module 1 walks you through setup).",
        "Click Install starter pack to add nmap, whatweb, and other beginner tools.",
        "On the Tools tab, select a tool and click Launch — helpers guide each command.",
        "Mark lessons complete in Learn and pass each module quiz to unlock the next module.",
    ]


def how_to_use_text() -> str:
    sections = ui_config().get("how_to_use", {})
    if not sections:
        return _builtin_how_to_use()
    parts: list[str] = ["How to use this program", ""]
    for title, lines in sections.items():
        parts.append(title)
        parts.append("─" * min(40, len(title)))
        for line in lines:
            parts.append(f"  • {line}")
        parts.append("")
    return "\n".join(parts).rstrip()


def _builtin_how_to_use() -> str:
    return """How to use this program

Start here (Home tab)
  • Your dashboard shows progress and suggested next steps.
  • Use the big buttons to jump to Learn, install tools, or browse the catalog.

Learn tab
  • Follow modules in order — each has short lessons, checklists, and a quiz.
  • Use Install starter pack or Install tools on a lesson when prompted.
  • Click Mark complete when you finish a lesson (checklists are for your notes).

Tools tab
  • ✓ in the list means the tool is installed. Double-click to launch.
  • Beginner mode hides advanced tools until you are ready.
  • Installed tools filters the list to only what you have set up.
  • Launch opens a guided helper — read the command before you run it.

Getting help
  • Glossary — security words explained in plain language.
  • Overview — what pentesting is in five minutes.
  • Learning paths — suggested tool order for self-study.

Safety
  • Practice on localhost (127.0.0.1), your own VMs, or training platforms.
  • Sensitive tools ask for permission before launch."""


def button_tooltip(key: str) -> str:
    tips = ui_config().get("button_tips", {})
    return str(tips.get(key, ""))


def tools_list_hint(*, installed_only: bool, beginner: bool, count: int) -> str:
    if count == 0:
        if installed_only:
            return (
                "No installed tools match your filters. Install the starter pack "
                "or turn off “Installed tools” to see the full catalog."
            )
        if beginner:
            return (
                "No beginner tools match your search. Turn off Beginner mode "
                "or clear the search box."
            )
        return "No tools match — clear search or pick category “All”."
    parts = [
        "✓ = installed",
        "Click a name for details",
        "Check box to install",
        "Double-click name to launch",
    ]
    if installed_only:
        parts.insert(0, "Showing installed tools only")
    if beginner:
        parts.append("Beginner mode hides advanced tools")
    return " · ".join(parts)


def tools_detail_placeholder() -> str:
    return ui_config().get(
        "tools_detail_placeholder",
        "Select a tool on the left to see what it does and how to install it.\n\n"
        "New here? Open the Home tab or Learn → Continue learning.",
    )


def learn_tab_intro() -> str:
    return ui_config().get(
        "learn_intro",
        "Pick a module → pick a lesson → read it → use the buttons below the text "
        "(install, launch, practice lab). Mark complete when done, then take the module quiz.",
    )


def suggest_next_step(catalog: dict[str, Any]) -> str:
    """One-line friendly hint for the Home dashboard."""
    try:
        from pentest_installer import installed_tools
        import learn_support

        n = len(installed_tools(catalog))
        pct = learn_support.course_progress_percent()
        cont = learn_support.find_continue_lesson()
    except ImportError:
        return "Open the Learn tab to start the course."

    if pct >= 100:
        return "You finished the course — explore Tools, try Practice exercises, or revisit any lesson."
    if cont:
        mid, lid = cont
        mod = learn_support.module_by_id(mid)
        mod_title = (mod or {}).get("title", mid)
        if lid == "__quiz__":
            les_title = ((mod or {}).get("quiz") or {}).get("title", "Module quiz")
        else:
            les = learn_support.lesson_in_module(mod, lid) if mod else None
            les_title = (les or {}).get("title", lid)
        return f"Continue: {mod_title} → “{les_title}” ({pct}% course progress)."
    if n == 0:
        return "Install the starter pack, then open Learn and click Continue learning."
    if n < 3:
        return f"You have {n} tool(s) ready — finish Module 1 in Learn and install more tools as lessons ask."
    return f"{n} tools installed, {pct}% through the course — keep going in Learn."


def dashboard_stats(catalog: dict[str, Any]) -> dict[str, str]:
    try:
        from pentest_installer import installed_tools
        import learn_support

        installed = len(installed_tools(catalog))
        total = len(catalog.get("tools", []))
        pct = learn_support.course_progress_percent()
        badges = len(learn_support.badges_earned())
    except ImportError:
        installed, total, pct, badges = 0, 0, 0, 0
    return {
        "installed": f"{installed} installed",
        "catalog": f"{total} tools in catalog",
        "course": f"{pct}% course complete",
        "badges": f"{badges} badge(s)" if badges else "No badges yet",
    }
