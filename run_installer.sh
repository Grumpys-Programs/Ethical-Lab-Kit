#!/usr/bin/env bash
# Launch Ethical Lab Kit (GUI when desktop available, else CLI menu)
cd "$(dirname "$0")"
exec python3 pentest_installer.py "$@"
