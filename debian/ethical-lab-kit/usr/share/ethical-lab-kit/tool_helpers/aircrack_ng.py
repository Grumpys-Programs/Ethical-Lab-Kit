#!/usr/bin/env python3
"""Interactive command builder for the full Aircrack-ng wireless auditing suite."""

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

MenuFn = Callable[[], str | None]

# Every binary shipped with the aircrack-ng package (plus common companion).
SUITE: tuple[tuple[str, str], ...] = (
    ("airmon-ng", "Monitor mode — start/stop/check driver conflicts"),
    ("airodump-ng", "Capture packets and list access points / clients"),
    ("aireplay-ng", "Inject frames (deauth, fake auth, replay, etc.)"),
    ("aircrack-ng", "Crack WEP or WPA-PSK from capture files"),
    ("airdecap-ng", "Decrypt captures when you already have the key"),
    ("airdecloak-ng", "Remove WEP cloaking from captures"),
    ("airbase-ng", "Create a soft access point (fake AP)"),
    ("airtun-ng", "Tunnel IP over Wi‑Fi (WDS / tap)"),
    ("packetforge-ng", "Craft custom 802.11 / IP packets"),
    ("airolib-ng", "Precompute WPA PMKs for faster cracking"),
    ("airserv-ng", "Remote wireless capture server"),
    ("besside-ng", "Automated WEP/WPA capture and crack"),
    ("easside-ng", "Auto-connect to open/WEP networks (legacy)"),
    ("tkiptun-ng", "TKIP tunneling (legacy WEP environments)"),
    ("wesside-ng", "Automated WEP cracking (legacy)"),
)

SUITE_NAMES = frozenset(name for name, _ in SUITE)


def which_or_name(name: str) -> str:
    return shutil.which(name) or name


def with_sudo(cmd: str, *, use_sudo: bool = True) -> str:
    cmd = cmd.strip()
    if use_sudo and not cmd.startswith("sudo "):
        return f"sudo {cmd}"
    return cmd


def iface_prompt(default: str = "wlan0mon") -> str:
    return prompt_required("Wireless / monitor interface", default)


# --- Shared / quick paths ----------------------------------------------------


def cmd_list_interfaces() -> str:
    if shutil.which("iw"):
        return "iw dev"
    return "ip link show"


def cmd_monitor_check() -> str:
    return with_sudo(f"{which_or_name('airmon-ng')} check")


def cmd_monitor_start() -> str:
    iface = prompt_required("Wireless interface (e.g. wlan0)")
    return with_sudo(f"{which_or_name('airmon-ng')} start {shlex.quote(iface)}")


def cmd_monitor_stop() -> str:
    iface = prompt_required("Monitor interface (e.g. wlan0mon)")
    return with_sudo(f"{which_or_name('airmon-ng')} stop {shlex.quote(iface)}")


def cmd_airodump_scan() -> str:
    iface = iface_prompt()
    return with_sudo(f"{which_or_name('airodump-ng')} {shlex.quote(iface)}")


def cmd_airodump_target() -> str:
    iface = iface_prompt()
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
    return with_sudo(" ".join(parts))


def cmd_airodump_essid() -> str:
    iface = iface_prompt()
    essid = prompt_required("Network name / ESSID (--essid)")
    channel = prompt("Channel (-c, optional)", "")
    outfile = prompt("Output prefix (-w)", "capture")
    parts = [which_or_name("airodump-ng"), f"--essid {shlex.quote(essid)}"]
    if channel:
        parts.append(f"-c {shlex.quote(channel)}")
    if outfile:
        parts.append(f"-w {shlex.quote(outfile)}")
    parts.append(shlex.quote(iface))
    return with_sudo(" ".join(parts))


def cmd_deauth() -> str:
    iface = iface_prompt()
    bssid = prompt_required("AP BSSID (-a)")
    count = prompt("Deauth count (-0)", "5")
    client = prompt("Client MAC (-c, optional)", "")
    parts = [
        which_or_name("aireplay-ng"),
        f"-0 {shlex.quote(count)}",
        f"-a {shlex.quote(bssid)}",
    ]
    if client:
        parts.append(f"-c {shlex.quote(client)}")
    parts.append(shlex.quote(iface))
    return with_sudo(" ".join(parts))


def cmd_fake_auth() -> str:
    iface = iface_prompt()
    bssid = prompt_required("AP BSSID (-a)")
    parts = [
        which_or_name("aireplay-ng"),
        "-1 0",
        f"-a {shlex.quote(bssid)}",
        shlex.quote(iface),
    ]
    return with_sudo(" ".join(parts))


def cmd_arp_replay() -> str:
    iface = iface_prompt()
    bssid = prompt_required("AP BSSID (-b)")
    parts = [
        which_or_name("aireplay-ng"),
        "-3",
        f"-b {shlex.quote(bssid)}",
        shlex.quote(iface),
    ]
    return with_sudo(" ".join(parts))


def cmd_test_injection() -> str:
    iface = iface_prompt()
    return with_sudo(f"{which_or_name('aireplay-ng')} -9 {shlex.quote(iface)}")


def cmd_crack_wpa() -> str:
    wordlist = prompt_required("Wordlist (-w)", "/usr/share/wordlists/rockyou.txt")
    capture = prompt_required("Capture file (.cap / .pcap)", "capture-01.cap")
    bssid = prompt("AP BSSID (-b, optional)", "")
    essid = prompt("Network name (-e, optional)", "")
    parts = [which_or_name("aircrack-ng"), f"-w {shlex.quote(wordlist)}"]
    if bssid:
        parts.append(f"-b {shlex.quote(bssid)}")
    if essid:
        parts.append(f"-e {shlex.quote(essid)}")
    parts.append(shlex.quote(capture))
    return " ".join(parts)


def cmd_crack_wep() -> str:
    capture = prompt_required("Capture file", "capture-01.cap")
    bssid = prompt("AP BSSID (-b, optional)", "")
    parts = [which_or_name("aircrack-ng"), "-a 1"]
    if bssid:
        parts.append(f"-b {shlex.quote(bssid)}")
    parts.append(shlex.quote(capture))
    return " ".join(parts)


def cmd_airdecap_wpa() -> str:
    capture = prompt_required("Input capture (.cap)")
    passphrase = prompt_required("WPA passphrase (-p)")
    essid = prompt("ESSID (-e, optional)", "")
    parts = [which_or_name("airdecap-ng"), f"-p {shlex.quote(passphrase)}"]
    if essid:
        parts.append(f"-e {shlex.quote(essid)}")
    parts.append(shlex.quote(capture))
    return " ".join(parts)


def cmd_airdecap_wep() -> str:
    capture = prompt_required("Input capture (.cap)")
    key = prompt_required("WEP key in hex (-w)")
    return f"{which_or_name('airdecap-ng')} -w {shlex.quote(key)} {shlex.quote(capture)}"


def cmd_airdecloak() -> str:
    capture = prompt_required("Input capture (-i)")
    essid = prompt("ESSID (--ssid)", "")
    bssid = prompt("BSSID (--bssid)", "")
    if not essid and not bssid:
        print(yellow("  Provide --ssid or --bssid to filter the network."))
        return ""
    parts = [which_or_name("airdecloak-ng"), f"-i {shlex.quote(capture)}"]
    if essid:
        parts.append(f"--ssid {shlex.quote(essid)}")
    if bssid:
        parts.append(f"--bssid {shlex.quote(bssid)}")
    return " ".join(parts)


def cmd_airbase_ap() -> str:
    iface = iface_prompt()
    essid = prompt_required("Fake AP ESSID (-e)", "lab-ap")
    channel = prompt_required("Channel (-c)", "6")
    return with_sudo(
        f"{which_or_name('airbase-ng')} -e {shlex.quote(essid)} -c {shlex.quote(channel)} "
        f"{shlex.quote(iface)}"
    )


def cmd_airtun() -> str:
    iface = iface_prompt("wlan0")
    bssid = prompt_required("AP BSSID (-a)")
    parts = [
        which_or_name("airtun-ng"),
        f"-a {shlex.quote(bssid)}",
        shlex.quote(iface),
    ]
    return with_sudo(" ".join(parts))


def cmd_airolib_stats() -> str:
    db = prompt_required("Database file", "/tmp/airolib.sqlite")
    return f"{which_or_name('airolib-ng')} {shlex.quote(db)} --stats"


def cmd_airolib_import_essid() -> str:
    db = prompt_required("Database file", "/tmp/airolib.sqlite")
    path = prompt_required("ESSID list file")
    return (
        f"{which_or_name('airolib-ng')} {shlex.quote(db)} --import essid "
        f"{shlex.quote(path)}"
    )


def cmd_airolib_import_passwd() -> str:
    db = prompt_required("Database file", "/tmp/airolib.sqlite")
    path = prompt_required("Password list file")
    return (
        f"{which_or_name('airolib-ng')} {shlex.quote(db)} --import passwd "
        f"{shlex.quote(path)}"
    )


def cmd_airolib_batch() -> str:
    db = prompt_required("Database file", "/tmp/airolib.sqlite")
    return f"{which_or_name('airolib-ng')} {shlex.quote(db)} --batch"


def cmd_besside() -> str:
    iface = iface_prompt("wlan0")
    channel = prompt("Optional channel (-c)", "")
    parts = [which_or_name("besside-ng")]
    if channel:
        parts.append(f"-c {shlex.quote(channel)}")
    parts.append(shlex.quote(iface))
    return with_sudo(" ".join(parts))


def cmd_bin_help(bin_name: str) -> str:
    return f"{which_or_name(bin_name)} --help"


def cmd_bin_custom(bin_name: str) -> str:
    args = prompt_required(f"Arguments for {bin_name} (after program name)")
    base = which_or_name(bin_name)
    needs_sudo = bin_name in {
        "airmon-ng",
        "airodump-ng",
        "aireplay-ng",
        "airbase-ng",
        "airtun-ng",
        "besside-ng",
        "easside-ng",
        "tkiptun-ng",
        "wesside-ng",
        "airserv-ng",
    }
    return with_sudo(f"{base} {args}", use_sudo=needs_sudo)


def cmd_full_command() -> str:
    return prompt_required("Full command line")


def cmd_learning_tip() -> str:
    try:
        import beginner_support

        tips = beginner_support.tool_tips("aircrack-ng")
        print()
        print(bold("  Learning tip — Aircrack-ng suite"))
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


# Per-binary guided workflows (browse suite → pick tool).
TOOL_WORKFLOWS: dict[str, list[tuple[str, MenuFn]]] = {
    "airmon-ng": [
        ("Check driver / conflicting processes", cmd_monitor_check),
        ("Start monitor mode", cmd_monitor_start),
        ("Stop monitor mode", cmd_monitor_stop),
    ],
    "airodump-ng": [
        ("Scan all APs (live view)", cmd_airodump_scan),
        ("Capture one AP (channel + BSSID)", cmd_airodump_target),
        ("Capture by ESSID", cmd_airodump_essid),
    ],
    "aireplay-ng": [
        ("Deauthentication (-0)", cmd_deauth),
        ("Fake authentication (-1)", cmd_fake_auth),
        ("ARP replay for WEP (-3)", cmd_arp_replay),
        ("Test packet injection (-9)", cmd_test_injection),
    ],
    "aircrack-ng": [
        ("Crack WPA-PSK with wordlist", cmd_crack_wpa),
        ("Crack WEP from capture", cmd_crack_wep),
    ],
    "airdecap-ng": [
        ("Decrypt WPA capture (passphrase)", cmd_airdecap_wpa),
        ("Decrypt WEP capture (hex key)", cmd_airdecap_wep),
    ],
    "airdecloak-ng": [
        ("Filter cloaked WEP capture", cmd_airdecloak),
    ],
    "airbase-ng": [
        ("Create soft AP (fake AP)", cmd_airbase_ap),
    ],
    "airtun-ng": [
        ("Tunnel via AP BSSID", cmd_airtun),
    ],
    "airolib-ng": [
        ("Database statistics", cmd_airolib_stats),
        ("Import ESSID list", cmd_airolib_import_essid),
        ("Import password list", cmd_airolib_import_passwd),
        ("Batch-compute PMKs", cmd_airolib_batch),
    ],
    "besside-ng": [
        ("Automated capture + crack", cmd_besside),
    ],
}

# Ensure every suite binary has at least help + custom args in the browser.
for _bin_name, _ in SUITE:
    TOOL_WORKFLOWS.setdefault(_bin_name, [])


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
    print(bold("Aircrack-ng suite helper"))
    print(dim("  Ethical Lab Kit — guided commands for every suite tool"))
    print(yellow(DISCLAIMER.strip()))


def check_suite_installed() -> None:
    missing = [name for name, _ in SUITE if not shutil.which(name)]
    if missing:
        print(yellow("\n  Not on PATH yet: " + ", ".join(missing[:8])))
        if len(missing) > 8:
            print(dim(f"  … and {len(missing) - 8} more"))
        print(dim("  Install: python3 pentest_installer.py --install aircrack-ng\n"))


def menu_pick_tool() -> str | None:
    print()
    print(bold("Suite tools"))
    for i, (bin_name, desc) in enumerate(SUITE, 1):
        mark = green("✓") if shutil.which(bin_name) else dim("·")
        print(f"  {cyan(str(i))}) {mark} {bold(bin_name)} — {desc}")
    print(f"  {cyan('0')}) Back")
    try:
        choice = prompt("\nTool", "").strip()
    except KeyboardInterrupt:
        return None
    if choice in ("0", "b", "back", ""):
        return None
    try:
        return SUITE[int(choice) - 1][0]
    except (ValueError, IndexError):
        print(yellow("  Invalid choice."))
        return None


def menu_tool(bin_name: str) -> None:
    while True:
        print()
        print(bold(bin_name))
        actions: list[tuple[str, MenuFn | None]] = list(TOOL_WORKFLOWS.get(bin_name, []))
        actions.append(("Show --help", lambda b=bin_name: cmd_bin_help(b)))
        actions.append(
            ("Custom arguments", lambda b=bin_name: cmd_bin_custom(b)),
        )
        for i, (label, _) in enumerate(actions, 1):
            print(f"  {cyan(str(i))}) {label}")
        print(f"  {cyan('0')}) Back")
        try:
            choice = prompt("\nChoice", "").strip()
        except KeyboardInterrupt:
            return
        if choice in ("0", "q", "back"):
            return
        try:
            label, builder = actions[int(choice) - 1]
        except (ValueError, IndexError):
            print(yellow("  Invalid choice."))
            continue
        if builder is None:
            continue
        workflow(f"{bin_name}: {label}", builder)


def main() -> int:
    try:
        import readline  # noqa: F401
    except ImportError:
        pass

    print_header()
    check_suite_installed()

    quick_actions: list[tuple[str, MenuFn | None]] = [
        ("List wireless interfaces", cmd_list_interfaces),
        ("Learning tip (what / when / FydeOS note)", cmd_learning_tip),
        ("---", None),
        ("Check airmon-ng / drivers", cmd_monitor_check),
        ("Enable monitor mode", cmd_monitor_start),
        ("Disable monitor mode", cmd_monitor_stop),
        ("Scan APs (airodump-ng)", cmd_airodump_scan),
        ("Capture target AP", cmd_airodump_target),
        ("Deauth / handshake aid", cmd_deauth),
        ("Crack WPA-PSK", cmd_crack_wpa),
        ("---", None),
        ("Browse every suite tool…", None),
        ("Enter full command line", cmd_full_command),
    ]

    while True:
        print()
        print(bold("Main menu"))
        shown = 0
        index_map: dict[str, tuple[str, MenuFn | None]] = {}
        for label, builder in quick_actions:
            if label == "---":
                print(dim("  ———"))
                continue
            shown += 1
            index_map[str(shown)] = (label, builder)
            print(f"  {cyan(str(shown))}) {label}")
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
        label, builder = entry
        if label == "Browse every suite tool…":
            picked = menu_pick_tool()
            if picked:
                menu_tool(picked)
            continue
        if builder is None:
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
