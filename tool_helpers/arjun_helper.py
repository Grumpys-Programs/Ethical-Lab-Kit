#!/usr/bin/env python3
"""Interactive command builder for Arjun — HTTP parameter discovery."""

from __future__ import annotations

import os
import shlex
import shutil
import sys
from pathlib import Path
from typing import Callable

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from tool_helpers.common import (
    DISCLAIMER,
    bold,
    confirm_run,
    cyan,
    dim,
    green,
    pause_return,
    prompt,
    prompt_required,
    run_command,
    show_command,
    show_workflow_help,
    yellow,
)

MenuFn = Callable[[], str | None]

METHODS = ("GET", "POST", "JSON", "XML", "HEADERS")


def arjun_bin() -> str:
    return shutil.which("arjun") or "arjun"


def build_arjun(args: str) -> str:
    return f"{arjun_bin()} {args.strip()}".strip()


def url_prompt(default: str = "http://127.0.0.1/") -> str:
    return prompt_required(
        "Target URL (-u) — only sites you own or may test",
        default,
    )


def method_prompt(default: str = "GET") -> str:
    m = prompt_required(f"HTTP method (-m: {', '.join(METHODS)})", default).upper()
    if m not in METHODS:
        print(yellow(f"  Using GET (unrecognized method {m!r})."))
        return "GET"
    return m


# --- Workflows ----------------------------------------------------------------


def cmd_basic_get() -> str:
    url = url_prompt("http://127.0.0.1/")
    return build_arjun(f"-u {shlex.quote(url)}")


def cmd_local_lab() -> str:
    print(dim("  Safe lab: scan a URL on this machine (e.g. DVWA, Juice Shop, or your own app)."))
    url = url_prompt("http://127.0.0.1/")
    return build_arjun(f"-u {shlex.quote(url)} -m GET --stable")


def cmd_method_scan() -> str:
    url = url_prompt()
    method = method_prompt()
    return build_arjun(f"-u {shlex.quote(url)} -m {shlex.quote(method)}")


def cmd_passive() -> str:
    url = url_prompt()
    print(dim("  Passive mode gathers parameter names from archives (no brute force)."))
    return build_arjun(f"-u {shlex.quote(url)} --passive")


def cmd_wordlist() -> str:
    url = url_prompt()
    wordlist = prompt_required(
        "Wordlist (-w)",
        "/usr/share/seclists/Discovery/Web-Content/burp-parameter-names.txt",
    )
    method = method_prompt()
    return build_arjun(
        f"-u {shlex.quote(url)} -m {shlex.quote(method)} -w {shlex.quote(wordlist)}"
    )


def cmd_output_json() -> str:
    url = url_prompt()
    outfile = prompt_required("JSON output (-oJ)", "arjun-results.json")
    return build_arjun(f"-u {shlex.quote(url)} -oJ {shlex.quote(outfile)}")


def cmd_output_text() -> str:
    url = url_prompt()
    outfile = prompt_required("Text output (-oT)", "arjun-params.txt")
    return build_arjun(f"-u {shlex.quote(url)} -oT {shlex.quote(outfile)}")


def cmd_output_burp() -> str:
    url = url_prompt()
    port = prompt("Burp proxy port (-oB)", "8080")
    return build_arjun(f"-u {shlex.quote(url)} -oB {shlex.quote(port)}")


def cmd_import_file() -> str:
    path = prompt_required("URL list file (-i)")
    method = method_prompt()
    return build_arjun(f"-i {shlex.quote(path)} -m {shlex.quote(method)}")


def cmd_threads_delay() -> str:
    url = url_prompt()
    threads = prompt("Threads (-t)", "5")
    delay = prompt("Delay between requests in seconds (-d)", "0")
    return build_arjun(
        f"-u {shlex.quote(url)} -t {shlex.quote(threads)} -d {shlex.quote(delay)}"
    )


def cmd_timeout() -> str:
    url = url_prompt()
    timeout = prompt_required("Request timeout seconds (-T)", "15")
    return build_arjun(f"-u {shlex.quote(url)} -T {shlex.quote(timeout)}")


def cmd_stable() -> str:
    url = url_prompt()
    return build_arjun(f"-u {shlex.quote(url)} --stable")


def cmd_quiet_json() -> str:
    url = url_prompt()
    outfile = prompt_required("JSON output (-oJ)", "arjun-quiet.json")
    return build_arjun(f"-u {shlex.quote(url)} -q -oJ {shlex.quote(outfile)}")


def cmd_headers() -> str:
    url = url_prompt()
    print(dim("  One header per run, or a path to a file with multiple lines."))
    hdr = prompt_required("Header or file path (--headers)", "User-Agent: EthicalLabKit")
    return build_arjun(f"-u {shlex.quote(url)} --headers {shlex.quote(hdr)}")


def cmd_include_data() -> str:
    url = url_prompt()
    data = prompt_required("Include in every request (--include)", "api_key=test")
    method = method_prompt("POST")
    return build_arjun(
        f"-u {shlex.quote(url)} -m {shlex.quote(method)} --include {shlex.quote(data)}"
    )


def cmd_no_redirects() -> str:
    url = url_prompt()
    return build_arjun(f"-u {shlex.quote(url)} --disable-redirects")


def cmd_chunks() -> str:
    url = url_prompt()
    chunks = prompt_required("Parameters per request (-c)", "250")
    return build_arjun(f"-u {shlex.quote(url)} -c {shlex.quote(chunks)}")


def cmd_help() -> str:
    return f"{arjun_bin()} -h"


def cmd_custom_args() -> str:
    args = prompt_required("Arguments (after arjun)")
    return build_arjun(args)


def cmd_full_command() -> str:
    return prompt_required("Full command line")


def cmd_learning_tip() -> str:
    try:
        import beginner_support

        tips = beginner_support.tool_tips("arjun")
        print()
        print(bold("  Learning tip — Arjun"))
        for key, label in (
            ("what", "What"),
            ("when", "When to use"),
            ("helper_tip", "Helper tip"),
            ("prerequisites", "Prerequisites"),
            ("fydeos", "FydeOS / Chrome OS"),
        ):
            val = tips.get(key)
            if not val:
                continue
            if isinstance(val, list):
                print(yellow(f"  {label}:"))
                for item in val:
                    print(dim(f"    • {item}"))
            else:
                print(yellow(f"  {label}:"))
                print(dim(f"    {val}"))
        print()
    except ImportError:
        print(yellow("  No learning tips loaded."))
    pause_return()
    return ""


WORKFLOWS: list[tuple[str, MenuFn, str]] = [
    ("Scan local lab URL (GET, stable)", cmd_local_lab, "Local lab scan"),
    ("Basic GET parameter discovery", cmd_basic_get, "Basic GET scan"),
    ("Choose method (GET/POST/JSON/XML/HEADERS)", cmd_method_scan, ""),
    ("Passive parameter names (--passive)", cmd_passive, "Passive discovery"),
    ("Custom wordlist (-w)", cmd_wordlist, ""),
    ("Save results as JSON (-oJ)", cmd_output_json, ""),
    ("Save results as text (-oT)", cmd_output_text, ""),
    ("Send results to Burp (-oB)", cmd_output_burp, ""),
    ("Scan many URLs from file (-i)", cmd_import_file, ""),
    ("Tune threads and delay (-t -d)", cmd_threads_delay, ""),
    ("Set request timeout (-T)", cmd_timeout, ""),
    ("Stable / slower scan (--stable)", cmd_stable, ""),
    ("Quiet + JSON output (-q -oJ)", cmd_quiet_json, ""),
    ("Custom HTTP headers (--headers)", cmd_headers, ""),
    ("Include data in every request (--include)", cmd_include_data, ""),
    ("Disable redirects", cmd_no_redirects, ""),
    ("Chunked requests (-c)", cmd_chunks, ""),
]

CATEGORIES: dict[str, list[int]] = {
    "Getting started": [0, 1, 2],
    "Discovery modes": [3, 4, 10],
    "Output options": [5, 6, 7, 12],
    "Advanced": [8, 9, 11, 13, 14, 15, 16],
}


def workflow(title: str, builder: MenuFn, meta_key: str = "") -> bool:
    print()
    print(bold(title))
    print(dim("  Only test web applications you own or have written permission to audit."))
    try:
        import beginner_support

        key = meta_key or title
        meta = beginner_support.workflow_meta("arjun", key)
        if meta:
            show_workflow_help(meta, tool_id="arjun", label=key)
    except ImportError:
        pass
    print(dim("  Arjun sends many HTTP requests — go slow on shared networks. Ctrl+C = menu."))
    try:
        cmd = builder()
    except KeyboardInterrupt:
        print(dim("\n  Back to menu."))
        return True
    if not cmd:
        return True
    show_command(cmd)
    if confirm_run():
        run_command(cmd)
    else:
        print(dim("  Copy the command above into your terminal when ready."))
    pause_return()
    return True


def print_header() -> None:
    os.system("clear" if os.name != "nt" else "cls")
    print(bold("Arjun command helper"))
    print(dim("  Ethical Lab Kit — discover hidden HTTP parameters"))
    print(yellow(DISCLAIMER.strip()))


def check_installed() -> None:
    if not shutil.which("arjun"):
        print(yellow("\n  arjun is not on PATH."))
        print(
            dim(
                "  Install from the Tools tab or:\n"
                "  python3 pentest_installer.py --install arjun\n"
            )
        )
        return
    try:
        import subprocess

        r = subprocess.run(
            [arjun_bin(), "-h"],
            capture_output=True,
            text=True,
            timeout=8,
        )
        if r.returncode == 0:
            print(dim("  arjun is installed."))
    except Exception:
        pass


def menu_by_category() -> None:
    while True:
        print()
        print(bold("Categories"))
        names = list(CATEGORIES.keys())
        for i, name in enumerate(names, 1):
            print(f"  {cyan(str(i))}) {name}")
        print(f"  {cyan('0')}) Back")
        try:
            choice = prompt("\nCategory", "").strip()
        except KeyboardInterrupt:
            return
        if choice in ("0", "b", ""):
            return
        try:
            cat = names[int(choice) - 1]
        except (ValueError, IndexError):
            print(yellow("  Invalid choice."))
            continue
        while True:
            print()
            print(bold(cat))
            indices = CATEGORIES[cat]
            for j, idx in enumerate(indices, 1):
                print(f"  {cyan(str(j))}) {WORKFLOWS[idx][0]}")
            print(f"  {cyan('0')}) Back")
            try:
                sub = prompt("\nChoice", "").strip()
            except KeyboardInterrupt:
                break
            if sub in ("0", "b", ""):
                break
            try:
                wi = indices[int(sub) - 1]
                label, builder, meta_key = WORKFLOWS[wi]
            except (ValueError, IndexError):
                print(yellow("  Invalid choice."))
                continue
            workflow(label, builder, meta_key)


def main() -> int:
    try:
        import readline  # noqa: F401
    except ImportError:
        pass

    print_header()
    check_installed()

    quick_menu: list[tuple[str, MenuFn | None, str]] = [
        ("Learning tip", cmd_learning_tip, ""),
        ("---", None, ""),
        ("Local lab URL (GET, stable)", cmd_local_lab, "Local lab scan"),
        ("Basic GET scan (-u URL)", cmd_basic_get, "Basic GET scan"),
        ("POST / JSON / XML scan (-m)", cmd_method_scan, ""),
        ("Passive discovery (--passive)", cmd_passive, "Passive discovery"),
        ("Save JSON results (-oJ)", cmd_output_json, ""),
        ("---", None, ""),
        ("Browse all workflows by category…", None, ""),
        ("Show arjun -h", cmd_help, ""),
        ("Custom arguments", cmd_custom_args, ""),
        ("Enter full command line", cmd_full_command, ""),
    ]

    while True:
        print()
        print(bold("Main menu"))
        index_map: dict[str, tuple[str, MenuFn | None, str]] = {}
        n = 0
        for label, builder, meta_key in quick_menu:
            if label == "---":
                print(dim("  ———"))
                continue
            n += 1
            index_map[str(n)] = (label, builder, meta_key)
            print(f"  {cyan(str(n))}) {label}")
        print(f"  {cyan('0')}) Exit")
        try:
            choice = prompt("\nChoice", "").strip()
        except KeyboardInterrupt:
            print()
            break
        if choice in ("0", "q", "quit", "exit"):
            break
        entry = index_map.get(choice)
        if not entry:
            print(yellow("  Invalid choice."))
            continue
        label, builder, meta_key = entry
        if label == "Browse all workflows by category…":
            menu_by_category()
            continue
        if builder is None:
            continue
        workflow(label, builder, meta_key)

    print(dim("Goodbye."))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print()
        raise SystemExit(0) from None
