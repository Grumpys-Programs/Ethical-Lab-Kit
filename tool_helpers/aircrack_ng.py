#!/usr/bin/env python3
"""Interactive command builder for the Aircrack-ng wireless auditing suite."""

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
    yellow,
)

SUITE = (
    ("airmon-ng", "Enable / disable monitor mode on interfaces"),
    ("airodump-ng", "Capture Wi-Fi traffic and list access points"),
    ("aireplay-ng", "Inject frames (e.g. deauth to capture handshakes)"),
    ("aircrack-ng", "Crack WEP / WPA-PSK using captures"),
    ("airdecap-ng", "Decrypt capture files with known keys"),
)

MenuFn = Callable[[], str | None]


def which_or_name(name: str) -> str:
    return shutil.which(name) or name


def cmd_list_interfaces() -> str:
    if shutil.which("iw"):
        return "iw dev"
    return "ip link show"


def cmd_monitor_start() -> str:
    iface = prompt_required("Wireless interface (e.g. wlan0)")
    return f"sudo {which_or_name('airmon-ng')} start {shlex.quote(iface)}"


def cmd_monitor_stop() -> str:
    iface = prompt_required("Monitor interface (e.g. wlan0mon)")
    return f"sudo {which_or_name('airmon-ng')} stop {shlex.quote(iface)}"


def cmd_airodump_scan() -> str:
    iface = prompt_required("Monitor interface (e.g. wlan0mon)")
    return f"sudo {which_or_name('airodump-ng')} {shlex.quote(iface)}"


def cmd_airodump_target() -> str:
    iface = prompt_required("Monitor interface", "wlan0mon")
    channel = prompt_required("Channel (-c)", "6")
    bssid = prompt_required("Target BSSID (--bssid)")
    outfile = prompt("Output file prefix (-w)", "capture")
    parts = [
        which_or_name("airodump-ng"),
        f"-c {shlex.quote(channel)}",
        f"--bssid {shlex.quote(bssid)}",
        f"-w {shlex.quote(outfile)}",
        shlex.quote(iface),
    ]
    return "sudo " + " ".join(parts)


def cmd_deauth() -> str:
    iface = prompt_required("Monitor interface", "wlan0mon")
    bssid = prompt_required("AP BSSID (-a)")
    count = prompt("Deauth count (-0)", "5")
    client = prompt("Client MAC (-c, optional for directed deauth)", "")
    parts = [
        which_or_name("aireplay-ng"),
        f"-0 {shlex.quote(count)}",
        f"-a {shlex.quote(bssid)}",
    ]
    if client:
        parts.append(f"-c {shlex.quote(client)}")
    parts.append(shlex.quote(iface))
    return "sudo " + " ".join(parts)


def cmd_crack_wpa() -> str:
    wordlist = prompt_required("Wordlist path (-w)", "/usr/share/wordlists/rockyou.txt")
    capture = prompt_required("Capture file (.cap / .pcap)", "capture-01.cap")
    bssid = prompt("Optional AP BSSID (-b)", "")
    parts = [which_or_name("aircrack-ng"), f"-w {shlex.quote(wordlist)}"]
    if bssid:
        parts.append(f"-b {shlex.quote(bssid)}")
    parts.append(shlex.quote(capture))
    return " ".join(parts)


def cmd_tool_help() -> str:
    print()
    for i, (bin_name, desc) in enumerate(SUITE, 1):
        print(f"  {i}) {bold(bin_name)} — {desc}")
    print(f"  0) {dim('Back')}")
    choice = prompt_required("Tool number")
    if choice == "0":
        return ""
    try:
        bin_name = SUITE[int(choice) - 1][0]
    except (ValueError, IndexError):
        print(yellow("  Invalid choice."))
        return ""
    return f"{which_or_name(bin_name)} --help"


def workflow(title: str, builder: MenuFn) -> bool:
    print()
    print(bold(title))
    print(dim("  Leave fields blank only where noted. Ctrl+C returns to menu."))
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
    print(bold("Aircrack-ng command helper"))
    print(dim("  Ethical Lab Kit — builds commands for the Aircrack-ng suite"))
    print(yellow(DISCLAIMER.strip()))


def check_suite_installed() -> None:
    missing = [name for name, _ in SUITE if not shutil.which(name)]
    if missing:
        print(yellow("\n  Warning: not on PATH: " + ", ".join(missing)))
        print(dim("  Install via: python3 pentest_installer.py --install aircrack-ng\n"))


def main() -> int:
    try:
        import readline  # noqa: F401
    except ImportError:
        pass

    print_header()
    check_suite_installed()

    actions: list[tuple[str, MenuFn]] = [
        ("List wireless interfaces", cmd_list_interfaces),
        ("Enable monitor mode (airmon-ng start)", cmd_monitor_start),
        ("Disable monitor mode (airmon-ng stop)", cmd_monitor_stop),
        ("Scan all APs (airodump-ng)", cmd_airodump_scan),
        ("Capture one AP (channel + BSSID)", cmd_airodump_target),
        ("Deauth / handshake aid (aireplay-ng)", cmd_deauth),
        ("Crack WPA-PSK (aircrack-ng + wordlist)", cmd_crack_wpa),
        ("Show --help for a suite tool", cmd_tool_help),
    ]

    while True:
        print()
        print(bold("Workflows"))
        for i, (label, _) in enumerate(actions, 1):
            print(f"  {cyan(str(i))}) {label}")
        print(f"  {cyan('0')}) Exit")
        try:
            choice = prompt("\nChoice", "").strip()
        except KeyboardInterrupt:
            print()
            break
        if choice in ("0", "q", "quit", "exit"):
            break
        try:
            label, builder = actions[int(choice) - 1]
        except (ValueError, IndexError):
            print(yellow("  Invalid choice."))
            continue
        workflow(label, builder)

    print(dim("Goodbye."))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print()
        raise SystemExit(0) from None
