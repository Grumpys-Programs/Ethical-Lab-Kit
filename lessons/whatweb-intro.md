# Fingerprint a website

**WhatWeb** identifies technologies behind a website (server, CMS, frameworks).

## Legal target

Use only:

- `http://127.0.0.1` if you run a local web server, or
- A VM you control (DVWA, Juice Shop), or
- A URL you own.

## Install & run

1. Install **whatweb** from the Tools tab.
2. Open the **command helper**.
3. Run against your lab URL, e.g. `whatweb http://127.0.0.1`

## Read the output

Look for lines mentioning:

- Web server (Apache, nginx, …)
- CMS (WordPress, …)
- Programming language hints

## Why it matters

Before attacking a web app, you **fingerprint** it to pick the right tools and CVEs.

Mark complete when you have fingerprinted a **lab** URL you control.
