# Basic web server scan

**Nikto** checks a web server for common misconfigurations and known issues. It is noisy and for **authorized** targets only.

## Target

Same rules as WhatWeb: **localhost**, your VM, or owned sites only.

Example: `http://127.0.0.1` or your DVWA URL.

## Install & helper

1. Install **nikto**.
2. Launch the helper → **Scan web server**.
3. Enter your lab host.

## Output

Nikto prints a long list of "OSVDB" / check items. You do not need to understand every line yet — notice:

- Server version leaks
- Default files
- Outdated software warnings

## Caution

Nikto generates many requests. **Never** point it at third-party sites without permission.

Complete this lab on a local target, then continue to **Where to go next**.
