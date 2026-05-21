#!/usr/bin/env python3
"""Interactive command builder for Nmap — network discovery and port scanning."""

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


def nmap_bin() -> str:
    return shutil.which("nmap") or "nmap"


def target_prompt(default: str = "127.0.0.1") -> str:
    return prompt_required("Target (IP, hostname, or CIDR)", default)


def build_nmap(args: str, *, use_sudo: bool = False) -> str:
    parts = [nmap_bin(), args.strip()]
    cmd = " ".join(p for p in parts if p)
    if use_sudo and not cmd.startswith("sudo "):
        return f"sudo {cmd}"
    return cmd


# --- Scan builders -----------------------------------------------------------


def cmd_local_quick() -> str:
    """Safe first scan — only this machine."""
    return build_nmap(f"-F {shlex.quote('127.0.0.1')}")


def cmd_ping_sweep() -> str:
    target = target_prompt("192.168.1.0/24")
    return build_nmap(f"-sn {shlex.quote(target)}")


def cmd_list_scan() -> str:
    target = target_prompt("192.168.1.0/24")
    return build_nmap(f"-sL {shlex.quote(target)}")


def cmd_skip_discovery() -> str:
    target = target_prompt("192.168.1.1")
    ports = prompt("Ports (-p)", "80,443")
    return build_nmap(f"-Pn -p {shlex.quote(ports)} {shlex.quote(target)}")


def cmd_top_ports() -> str:
    target = target_prompt()
    n = prompt("How many top ports (--top-ports)", "100")
    return build_nmap(f"--top-ports {shlex.quote(n)} {shlex.quote(target)}")


def cmd_fast_scan() -> str:
    target = target_prompt()
    return build_nmap(f"-F {shlex.quote(target)}")


def cmd_syn_scan() -> str:
    target = target_prompt()
    ports = prompt("Ports (-p, optional)", "")
    extra = f"-p {shlex.quote(ports)} " if ports else ""
    return build_nmap(f"-sS {extra}{shlex.quote(target)}".strip(), use_sudo=True)


def cmd_connect_scan() -> str:
    target = target_prompt()
    ports = prompt("Ports (-p, optional)", "1-1000")
    return build_nmap(f"-sT -p {shlex.quote(ports)} {shlex.quote(target)}")


def cmd_udp_scan() -> str:
    target = target_prompt()
    ports = prompt("UDP ports (-p)", "53,67,68,123,161")
    return build_nmap(f"-sU -p {shlex.quote(ports)} {shlex.quote(target)}", use_sudo=True)


def cmd_all_tcp_ports() -> str:
    target = target_prompt()
    print(dim("  Full TCP scan can take a long time."))
    return build_nmap(f"-p- {shlex.quote(target)}", use_sudo=True)


def cmd_specific_ports() -> str:
    target = target_prompt()
    ports = prompt_required("Ports (-p)", "22,80,443")
    return build_nmap(f"-p {shlex.quote(ports)} {shlex.quote(target)}")


def cmd_service_version() -> str:
    target = target_prompt()
    return build_nmap(f"-sV {shlex.quote(target)}", use_sudo=True)


def cmd_aggressive() -> str:
    target = target_prompt()
    print(dim("  -A enables OS detection, version scan, scripts, and traceroute."))
    return build_nmap(f"-A {shlex.quote(target)}", use_sudo=True)


def cmd_os_detect() -> str:
    target = target_prompt()
    return build_nmap(f"-O {shlex.quote(target)}", use_sudo=True)


def cmd_default_scripts() -> str:
    target = target_prompt()
    return build_nmap(f"-sC {shlex.quote(target)}", use_sudo=True)


def cmd_custom_script() -> str:
    target = target_prompt()
    script = prompt_required("NSE script (--script)", "http-title")
    return build_nmap(f"--script {shlex.quote(script)} {shlex.quote(target)}", use_sudo=True)


def cmd_traceroute() -> str:
    target = target_prompt()
    return build_nmap(f"--traceroute {shlex.quote(target)}", use_sudo=True)


def cmd_save_output() -> str:
    target = target_prompt()
    outfile = prompt_required("Output file (-oN)", "nmap-scan.txt")
    extra = prompt("Extra flags (e.g. -sV)", "-sV")
    return build_nmap(f"{extra} -oN {shlex.quote(outfile)} {shlex.quote(target)}".strip())


def cmd_timing_template() -> str:
    target = target_prompt()
    print(dim("  T0=paranoid … T4=insane (default ~T3)"))
    timing = prompt_required("Timing (-T0 to -T4)", "T3")
    return build_nmap(f"-{shlex.quote(timing)} {shlex.quote(target)}")


def cmd_ipv6() -> str:
    target = prompt_required("IPv6 target", "::1")
    return build_nmap(f"-6 {shlex.quote(target)}")


def cmd_input_list() -> str:
    path = prompt_required("Host list file (-iL)")
    return build_nmap(f"-iL {shlex.quote(path)}")


def cmd_help() -> str:
    return f"{nmap_bin()} --help"


def cmd_custom_args() -> str:
    args = prompt_required("Arguments (after nmap)")
    sudo_ans = prompt("Needs sudo for raw scans? [y/N]", "n").lower()
    return build_nmap(args, use_sudo=sudo_ans in ("y", "yes"))


def cmd_full_command() -> str:
    return prompt_required("Full command line")


def cmd_learning_tip() -> str:
    try:
        import beginner_support

        tips = beginner_support.tool_tips("nmap")
        print()
        print(bold("  Learning tip — Nmap"))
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


# (label, builder, workflow_meta_key for help text)
WORKFLOW: list[tuple[str, MenuFn, str]] = [
    ("Scan this machine only (127.0.0.1, safe)", cmd_local_quick, ""),
    ("Ping sweep — find live hosts (-sn)", cmd_ping_sweep, "Ping sweep (discover hosts)"),
    ("List targets without port scan (-sL)", cmd_list_scan, ""),
    ("Skip ping, scan ports anyway (-Pn)", cmd_skip_discovery, ""),
    ("Quick top N ports (--top-ports)", cmd_top_ports, ""),
    ("Fast scan, top ports (-F)", cmd_fast_scan, ""),
    ("SYN scan — stealth (-sS, needs sudo)", cmd_syn_scan, ""),
    ("TCP connect scan (-sT)", cmd_connect_scan, ""),
    ("UDP scan (-sU, needs sudo)", cmd_udp_scan, ""),
    ("All TCP ports (-p-, slow)", cmd_all_tcp_ports, ""),
    ("Specific ports (-p 22,80,443)", cmd_specific_ports, ""),
    ("Service / version detection (-sV)", cmd_service_version, "Service version scan"),
    ("Aggressive scan (-A)", cmd_aggressive, ""),
    ("OS detection (-O)", cmd_os_detect, ""),
    ("Default safe scripts (-sC)", cmd_default_scripts, ""),
    ("Custom NSE script (--script)", cmd_custom_script, ""),
    ("Traceroute (--traceroute)", cmd_traceroute, ""),
    ("Save normal output (-oN file)", cmd_save_output, ""),
    ("Timing template (-T0 … -T4)", cmd_timing_template, ""),
    ("IPv6 target (-6)", cmd_ipv6, ""),
    ("Scan hosts from file (-iL)", cmd_input_list, ""),
]

CATEGORIES: dict[str, list[int]] = {
    "Safe & discovery": [0, 1, 2, 3],
    "Port scanning": [4, 5, 6, 7, 8, 9, 10, 11],
    "Services & scripts": [12, 13, 14, 15, 16, 17],
    "Output & advanced": [18, 19, 20],
}


def workflow(title: str, builder: MenuFn, meta_key: str = "") -> bool:
    print()
    print(bold(title))
    print(dim("  Only scan networks you own or have written permission to test."))
    try:
        import beginner_support

        key = meta_key or title
        meta = beginner_support.workflow_meta("nmap", key)
        if meta:
            show_workflow_help(meta, tool_id="nmap", label=key)
    except ImportError:
        pass
    print(dim("  Ctrl+C returns to menu."))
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
    print(bold("Nmap command helper"))
    print(dim("  Ethical Lab Kit — guided network scans"))
    print(yellow(DISCLAIMER.strip()))


def check_installed() -> None:
    if not shutil.which("nmap"):
        print(yellow("\n  nmap is not on PATH."))
        print(dim("  Install from the Tools tab or: python3 pentest_installer.py --install nmap\n"))
    else:
        try:
            import subprocess

            r = subprocess.run(
                [nmap_bin(), "--version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            line = (r.stdout or r.stderr or "").strip().split("\n", 1)[0]
            if line:
                print(dim(f"  {line}"))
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
                label = WORKFLOW[idx][0]
                print(f"  {cyan(str(j))}) {label}")
            print(f"  {cyan('0')}) Back")
            try:
                sub = prompt("\nScan type", "").strip()
            except KeyboardInterrupt:
                break
            if sub in ("0", "b", ""):
                break
            try:
                wi = indices[int(sub) - 1]
                label, builder, meta_key = WORKFLOW[wi]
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
        ("Scan this machine only (127.0.0.1)", cmd_local_quick, ""),
        ("Ping sweep (-sn)", cmd_ping_sweep, "Ping sweep (discover hosts)"),
        ("Service version scan (-sV)", cmd_service_version, "Service version scan"),
        (
            "Quick top 100 ports",
            lambda: build_nmap(f"--top-ports 100 {shlex.quote(target_prompt())}"),
            "",
        ),
        ("---", None, ""),
        ("Browse all scan types by category…", None, ""),
        ("Show nmap --help", cmd_help, ""),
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
        if label == "Browse all scan types by category…":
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
