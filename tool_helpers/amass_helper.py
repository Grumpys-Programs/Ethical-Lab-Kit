#!/usr/bin/env python3
"""Interactive command builder for OWASP Amass v5 — subdomain enumeration and OSINT."""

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

SUBCOMMANDS: tuple[tuple[str, str], ...] = (
    ("enum", "Run an enumeration against a domain (main workflow)"),
    ("subs", "View subdomains saved from a previous enum"),
    ("track", "See new assets since your last scan"),
    ("viz", "Export graph files (DOT, GEXF, D3)"),
    ("engine", "Background collector (usually already running in v5)"),
    ("assoc", "Advanced OAM graph queries (triples)"),
)


def amass_bin() -> str:
    return shutil.which("amass") or "amass"


def build_amass(subcommand: str, args: str) -> str:
    sub = subcommand.strip()
    rest = args.strip()
    if sub:
        return f"{amass_bin()} {sub} {rest}".strip()
    return f"{amass_bin()} {rest}".strip()


def domain_prompt(default: str = "example.com") -> str:
    return prompt_required(
        "Root domain (-d) — only domains you own or may test",
        default,
    )


def dir_prompt(default: str = "./amass-output") -> str:
    return prompt_required("Database / output directory (-dir)", default)


def custom_args_for(sub: str) -> MenuFn:
    def _run() -> str:
        args = prompt_required(f"Arguments for amass {sub} (after subcommand name)")
        return build_amass(sub, args)

    return _run


# --- enum ---------------------------------------------------------------------


def cmd_enum_basic() -> str:
    domain = domain_prompt()
    outdir = prompt("Output directory (-dir, optional)", "")
    parts = [f"-d {shlex.quote(domain)}"]
    if outdir:
        parts.insert(0, f"-dir {shlex.quote(outdir)}")
    return build_amass("enum", " ".join(parts))


def cmd_enum_passive() -> str:
    domain = domain_prompt()
    print(dim("  Passive is the default in Amass v5; -passive is still accepted."))
    return build_amass("enum", f"-passive -d {shlex.quote(domain)}")


def cmd_enum_active() -> str:
    domain = domain_prompt()
    ports = prompt("Ports for active checks (-p)", "80,443")
    return build_amass(
        "enum",
        f"-active -p {shlex.quote(ports)} -d {shlex.quote(domain)}",
    )


def cmd_enum_brute() -> str:
    domain = domain_prompt()
    return build_amass("enum", f"-brute -d {shlex.quote(domain)}")


def cmd_enum_brute_recursive() -> str:
    domain = domain_prompt()
    min_rec = prompt("Min labels before recursive brute (-min-for-recursive)", "2")
    return build_amass(
        "enum",
        f"-brute -min-for-recursive {shlex.quote(min_rec)} -d {shlex.quote(domain)}",
    )


def cmd_enum_with_ips() -> str:
    domain = domain_prompt()
    return build_amass("enum", f"-ip -d {shlex.quote(domain)}")


def cmd_enum_output_all() -> str:
    domain = domain_prompt()
    prefix = prompt_required("Output file prefix (-oA)", "amass_scan")
    return build_amass("enum", f"-oA {shlex.quote(prefix)} -d {shlex.quote(domain)}")


def cmd_enum_timeout() -> str:
    domain = domain_prompt()
    minutes = prompt_required("Timeout in minutes (-timeout)", "30")
    return build_amass(
        "enum",
        f"-timeout {shlex.quote(minutes)} -d {shlex.quote(domain)}",
    )


def cmd_enum_domains_file() -> str:
    path = prompt_required("Domains file (-df)")
    return build_amass("enum", f"-df {shlex.quote(path)}")


def cmd_enum_wordlist() -> str:
    domain = domain_prompt()
    wordlist = prompt_required(
        "Wordlist (-w)",
        "/usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt",
    )
    return build_amass(
        "enum",
        f"-brute -w {shlex.quote(wordlist)} -d {shlex.quote(domain)}",
    )


def cmd_enum_list_sources() -> str:
    return build_amass("enum", "-list")


def cmd_enum_include_source() -> str:
    domain = domain_prompt()
    source = prompt_required("Data source to include (-include)", "crtsh")
    return build_amass(
        "enum",
        f"-include {shlex.quote(source)} -d {shlex.quote(domain)}",
    )


def cmd_enum_exclude_source() -> str:
    domain = domain_prompt()
    source = prompt_required("Data source to exclude (-exclude)", "crtsh")
    return build_amass(
        "enum",
        f"-exclude {shlex.quote(source)} -d {shlex.quote(domain)}",
    )


def cmd_enum_verbose() -> str:
    domain = domain_prompt()
    return build_amass("enum", f"-v -d {shlex.quote(domain)}")


def cmd_enum_silent() -> str:
    domain = domain_prompt()
    prefix = prompt_required("Output prefix (-oA)", "amass_scan")
    return build_amass(
        "enum",
        f"-silent -oA {shlex.quote(prefix)} -d {shlex.quote(domain)}",
    )


def cmd_enum_demo() -> str:
    domain = domain_prompt()
    return build_amass("enum", f"-demo -d {shlex.quote(domain)}")


def cmd_enum_config() -> str:
    domain = domain_prompt()
    cfg = prompt_required("Config file (-config)", "~/.config/amass/config.yaml")
    return build_amass(
        "enum",
        f"-config {shlex.quote(cfg)} -d {shlex.quote(domain)}",
    )


def cmd_enum_work_dir() -> str:
    domain = domain_prompt()
    outdir = dir_prompt()
    return build_amass(
        "enum",
        f"-dir {shlex.quote(outdir)} -d {shlex.quote(domain)}",
    )


def cmd_enum_asn() -> str:
    asn = prompt_required("ASN (-asn)", "13335")
    return build_amass("enum", f"-asn {shlex.quote(asn)}")


def cmd_enum_cidr() -> str:
    cidr = prompt_required("CIDR (-cidr)", "10.0.0.0/24")
    return build_amass("enum", f"-cidr {shlex.quote(cidr)}")


def cmd_enum_addr() -> str:
    addr = prompt_required("Address range (-addr)", "192.168.1.1-254")
    return build_amass("enum", f"-addr {shlex.quote(addr)}")


# --- subs / track / viz (Amass v5) --------------------------------------------


def cmd_subs_show() -> str:
    domain = domain_prompt()
    outdir = prompt("Database directory (-dir, optional)", "")
    parts = [f"-show -d {shlex.quote(domain)}"]
    if outdir:
        parts.insert(0, f"-dir {shlex.quote(outdir)}")
    return build_amass("subs", " ".join(parts))


def cmd_subs_summary() -> str:
    domain = domain_prompt()
    return build_amass("subs", f"-summary -d {shlex.quote(domain)}")


def cmd_subs_names() -> str:
    domain = domain_prompt()
    return build_amass("subs", f"-names -d {shlex.quote(domain)}")


def cmd_subs_names_ips() -> str:
    domain = domain_prompt()
    return build_amass("subs", f"-names -ip -d {shlex.quote(domain)}")


def cmd_subs_output() -> str:
    domain = domain_prompt()
    outfile = prompt_required("Output file (-o)", "amass-subs.txt")
    return build_amass("subs", f"-o {shlex.quote(outfile)} -d {shlex.quote(domain)}")


def cmd_track_domain() -> str:
    domain = domain_prompt()
    since = prompt("Only changes since (RFC3339 -since, optional)", "")
    parts = [f"-d {shlex.quote(domain)}"]
    if since:
        parts.append(f"-since {shlex.quote(since)}")
    return build_amass("track", " ".join(parts))


def cmd_viz_dot() -> str:
    domain = domain_prompt()
    outfile = prompt_required("Graph output (-o)", "amass.dot")
    return build_amass("viz", f"-dot -o {shlex.quote(outfile)} -d {shlex.quote(domain)}")


def cmd_viz_gexf() -> str:
    domain = domain_prompt()
    outfile = prompt_required("Graph output (-o)", "amass.gexf")
    return build_amass("viz", f"-gexf -o {shlex.quote(outfile)} -d {shlex.quote(domain)}")


def cmd_viz_d3() -> str:
    domain = domain_prompt()
    prefix = prompt_required("Output prefix (-oA)", "amass_viz")
    return build_amass("viz", f"-d3 -oA {shlex.quote(prefix)} -d {shlex.quote(domain)}")


def cmd_assoc_triple() -> str:
    print(dim("  Query the asset graph with subject-predicate-object triples."))
    t1 = prompt_required("Triple 1 (-t1)", "domain")
    t2 = prompt("Triple 2 (-t2, optional)", "")
    t3 = prompt("Triple 3 (-t3, optional)", "")
    parts = [f"-t1 {shlex.quote(t1)}"]
    if t2:
        parts.append(f"-t2 {shlex.quote(t2)}")
    if t3:
        parts.append(f"-t3 {shlex.quote(t3)}")
    outdir = prompt("Database directory (-dir, optional)", "")
    if outdir:
        parts.insert(0, f"-dir {shlex.quote(outdir)}")
    return build_amass("assoc", " ".join(parts))


def cmd_engine_info() -> str:
    print()
    print(bold("  Amass v5 engine"))
    print(dim("  The engine often runs in the background automatically."))
    print(dim("  For most labs, use enum -d yourdomain.com — not engine directly."))
    print(dim("  If you see 'engine is already running', enum should still work."))
    print()
    pause_return()
    return ""


# --- general ------------------------------------------------------------------


def cmd_version() -> str:
    return f"{amass_bin()} -version"


def cmd_subcommand_help(sub: str) -> str:
    if sub:
        return build_amass(sub, "-help")
    return f"{amass_bin()} -help"


def cmd_full_command() -> str:
    return prompt_required("Full command line")


def cmd_learning_tip() -> str:
    try:
        import beginner_support

        tips = beginner_support.tool_tips("amass")
        print()
        print(bold("  Learning tip — Amass v5"))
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
        print(dim("  Typical lab flow: 1) enum -d domain  2) subs -show -d domain"))
        print()
    except ImportError:
        print(yellow("  No learning tips loaded."))
    pause_return()
    return ""


def cmd_lab_two_step() -> str:
    domain = domain_prompt("example.com")
    outdir = dir_prompt("./amass-output")
    print()
    print(bold("  Lab workflow (two commands)"))
    print(dim("  1) Enumerate and store results"))
    print(dim("  2) After enum finishes, view subdomains with subs -show"))
    print()
    print(yellow("  Step 1 — run this first:"))
    cmd1 = build_amass(
        "enum",
        f"-dir {shlex.quote(outdir)} -oA {shlex.quote('amass_' + domain.replace('.', '_'))} "
        f"-d {shlex.quote(domain)}",
    )
    print(green(f"  {cmd1}"))
    print()
    print(yellow("  Step 2 — after step 1 completes:"))
    cmd2 = build_amass(
        "subs",
        f"-dir {shlex.quote(outdir)} -show -d {shlex.quote(domain)}",
    )
    print(green(f"  {cmd2}"))
    print()
    run = prompt("Run step 1 now? [y/N]", "n").lower()
    if run in ("y", "yes"):
        return cmd1
    pause_return()
    return ""


ENUM_WORKFLOWS: list[tuple[str, MenuFn, str]] = [
    ("Basic subdomain enum (-d)", cmd_enum_basic, "Basic subdomain enum"),
    ("Passive enum (--passive)", cmd_enum_passive, "Passive enum"),
    ("Active enum (-active + ports)", cmd_enum_active, ""),
    ("Brute force subdomains (-brute)", cmd_enum_brute, ""),
    ("Brute + recursive discovery", cmd_enum_brute_recursive, ""),
    ("Show IPs in output (-ip)", cmd_enum_with_ips, ""),
    ("Save all output types (-oA)", cmd_enum_output_all, ""),
    ("Quiet run with files (-silent -oA)", cmd_enum_silent, ""),
    ("Demo mode (censored output)", cmd_enum_demo, ""),
    ("Limit runtime (-timeout minutes)", cmd_enum_timeout, ""),
    ("Domains from file (-df)", cmd_enum_domains_file, ""),
    ("Brute with wordlist (-brute -w)", cmd_enum_wordlist, ""),
    ("List data sources (-list)", cmd_enum_list_sources, ""),
    ("Include one data source", cmd_enum_include_source, ""),
    ("Exclude one data source", cmd_enum_exclude_source, ""),
    ("Verbose status (-v)", cmd_enum_verbose, ""),
    ("Custom config file (-config)", cmd_enum_config, ""),
    ("Custom database directory (-dir)", cmd_enum_work_dir, ""),
    ("Seed from ASN (-asn)", cmd_enum_asn, ""),
    ("Seed from CIDR (-cidr)", cmd_enum_cidr, ""),
    ("Seed from address range (-addr)", cmd_enum_addr, ""),
]

SUBS_WORKFLOWS: list[tuple[str, MenuFn, str]] = [
    ("Show discovered assets (-show)", cmd_subs_show, "View subs results"),
    ("Summary for domain (-summary)", cmd_subs_summary, ""),
    ("List subdomain names (-names)", cmd_subs_names, ""),
    ("Names with IP addresses (-names -ip)", cmd_subs_names_ips, ""),
    ("Save names to text file (-o)", cmd_subs_output, ""),
]

TRACK_WORKFLOWS: list[tuple[str, MenuFn, str]] = [
    ("Track new assets for domain", cmd_track_domain, ""),
]

VIZ_WORKFLOWS: list[tuple[str, MenuFn, str]] = [
    ("Export DOT graph (-dot -o)", cmd_viz_dot, ""),
    ("Export GEXF graph (-gexf -o)", cmd_viz_gexf, ""),
    ("Export D3 bundle (-d3 -oA)", cmd_viz_d3, ""),
]

ENGINE_WORKFLOWS: list[tuple[str, MenuFn, str]] = [
    ("About the v5 engine (read me)", cmd_engine_info, ""),
]

ASSOC_WORKFLOWS: list[tuple[str, MenuFn, str]] = [
    ("Query with triples (-t1 -t2 -t3)", cmd_assoc_triple, ""),
]

SUBCOMMAND_WORKFLOWS: dict[str, list[tuple[str, MenuFn, str]]] = {
    "enum": ENUM_WORKFLOWS,
    "subs": SUBS_WORKFLOWS,
    "track": TRACK_WORKFLOWS,
    "viz": VIZ_WORKFLOWS,
    "engine": ENGINE_WORKFLOWS,
    "assoc": ASSOC_WORKFLOWS,
}


def workflow(title: str, builder: MenuFn, meta_key: str = "") -> bool:
    print()
    print(bold(title))
    print(dim("  Only enumerate domains and networks you own or have written permission to test."))
    try:
        import beginner_support

        key = meta_key or title
        meta = beginner_support.workflow_meta("amass", key)
        if meta:
            show_workflow_help(meta, tool_id="amass", label=key)
    except ImportError:
        pass
    print(dim("  Scans can take several minutes. Ctrl+C returns to menu."))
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
    print(bold("Amass v5 command helper"))
    print(dim("  Ethical Lab Kit — subdomain enumeration & OSINT"))
    print(yellow(DISCLAIMER.strip()))


def check_installed() -> None:
    if not shutil.which("amass"):
        print(yellow("\n  amass is not on PATH."))
        print(
            dim(
                "  Install from the Tools tab or:\n"
                "  python3 pentest_installer.py --install amass\n"
                "  Ensure ~/.local/bin is on your PATH if you used the GitHub installer.\n"
            )
        )
        return
    try:
        import subprocess

        r = subprocess.run(
            [amass_bin(), "-version"],
            capture_output=True,
            text=True,
            timeout=8,
        )
        line = (r.stdout or r.stderr or "").strip().split("\n", 1)[0]
        if line:
            print(dim(f"  {line}"))
    except Exception:
        pass


def menu_subcommand(sub: str) -> None:
    desc = next((d for name, d in SUBCOMMANDS if name == sub), sub)
    workflows: list[tuple[str, MenuFn, str]] = list(SUBCOMMAND_WORKFLOWS.get(sub, []))
    workflows.append((f"Show amass {sub} -help", lambda s=sub: cmd_subcommand_help(s), ""))
    workflows.append((f"Custom amass {sub} arguments", custom_args_for(sub), ""))

    while True:
        print()
        print(bold(f"amass {sub} — {desc}"))
        for i, (label, _, _) in enumerate(workflows, 1):
            print(f"  {cyan(str(i))}) {label}")
        print(f"  {cyan('0')}) Back")
        try:
            choice = prompt("\nChoice", "").strip()
        except KeyboardInterrupt:
            return
        if choice in ("0", "b", ""):
            return
        try:
            label, builder, meta_key = workflows[int(choice) - 1]
        except (ValueError, IndexError):
            print(yellow("  Invalid choice."))
            continue
        workflow(label, builder, meta_key)


def menu_pick_subcommand() -> None:
    while True:
        print()
        print(bold("Amass subcommands"))
        for i, (name, desc) in enumerate(SUBCOMMANDS, 1):
            print(f"  {cyan(str(i))}) {bold(name)} — {desc}")
        print(f"  {cyan('0')}) Back")
        try:
            choice = prompt("\nSubcommand", "").strip()
        except KeyboardInterrupt:
            return
        if choice in ("0", "b", ""):
            return
        try:
            sub = SUBCOMMANDS[int(choice) - 1][0]
        except (ValueError, IndexError):
            print(yellow("  Invalid choice."))
            continue
        menu_subcommand(sub)


def main() -> int:
    try:
        import readline  # noqa: F401
    except ImportError:
        pass

    print_header()
    check_installed()

    quick_menu: list[tuple[str, MenuFn | None, str]] = [
        ("Learning tip", cmd_learning_tip, ""),
        ("Guided lab: enum then subs (2 steps)", cmd_lab_two_step, ""),
        ("---", None, ""),
        ("enum — basic subdomain scan (-d)", cmd_enum_basic, "Basic subdomain enum"),
        ("enum — passive (--passive)", cmd_enum_passive, "Passive enum"),
        ("enum — save output files (-oA)", cmd_enum_output_all, ""),
        ("subs — show saved subdomains (-show)", cmd_subs_show, "View subs results"),
        ("track — new assets since last run", cmd_track_domain, ""),
        ("viz — export DOT graph", cmd_viz_dot, ""),
        ("---", None, ""),
        ("Browse all workflows by subcommand…", None, ""),
        ("Show amass version", cmd_version, ""),
        ("Show amass -help", lambda: cmd_subcommand_help(""), ""),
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
        if label == "Browse all workflows by subcommand…":
            menu_pick_subcommand()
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
