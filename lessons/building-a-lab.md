# Building a safe lab

You need targets you are **allowed** to test. Start here:

## On this computer

- **localhost** — `127.0.0.1` always refers to your own machine.
- Scanning localhost is a safe way to learn tool output.

## Virtual machines (recommended)

Install **VirtualBox** or similar, then:

- **Metasploitable** — intentionally vulnerable Linux VM.
- **DVWA** (Damn Vulnerable Web Application) — web hacking practice.
- **OWASP Juice Shop** — modern vulnerable web app.

Keep VMs on a **host-only** or isolated network when possible.

## Online (follow their rules)

- **TryHackMe** / **Hack The Box Academy** — guided rooms with legal targets.
- Only attack machines inside those platforms.

## FydeOS / Chrome OS Linux note

Many advanced tools (wireless, some exploits) **do not work** in the Linux container. You can still learn **nmap**, **web tools**, and workflows — for full wireless or exploit labs, use Kali on a USB boot or a dedicated PC.

## Install starter tools

Click **Install starter pack** — you will find it in three places:

1. **Top of the window** (below the title) — blue button next to “New? Start here”
2. **Learn** tab — blue button in the row with “Continue learning”
3. **This lesson** — blue **Install starter pack** button under the lesson text

That installs: **nmap**, **whatweb**, **nikto**, **tcpdump**, and **searchsploit** (beginner recon tools).

On **FydeOS / plain Debian**, `nikto` and `searchsploit` are not in apt — the installer will automatically try a **Git download** after apt fails (needs `git` installed). The first exploit-db clone can take a few minutes.

If you closed the welcome popup, use option 1 or 2 — the starter pack is not a separate menu item on the **Tools** tab.

Next lesson: your first **nmap** scan on localhost.
