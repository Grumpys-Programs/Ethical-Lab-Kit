#!/usr/bin/env bash
# Install Ethical Lab Kit from a local .deb (works on all Debian-based systems).
set -euo pipefail

DEB="${1:-}"
if [ -z "$DEB" ]; then
	here="$(cd "$(dirname "$0")" && pwd)"
	for candidate in \
		"$here/../ethical-lab-kit_"*"_all.deb" \
		"$here"/ethical-lab-kit_*_all.deb \
		"$HOME/ethical-lab-kit_"*"_all.deb"; do
		if [ -f "$candidate" ]; then
			DEB="$candidate"
			break
		fi
	done
fi

if [ -z "$DEB" ] || [ ! -f "$DEB" ]; then
	echo "Usage: $0 [path/to/ethical-lab-kit_VERSION_all.deb]" >&2
	echo >&2
	echo "Build first: ./build-deb.sh" >&2
	exit 1
fi

DEB="$(readlink -f "$DEB")"
echo "Installing: $DEB"
echo

if command -v apt-get >/dev/null 2>&1; then
	sudo dpkg -i "$DEB"
	sudo apt-get install -f -y
else
	sudo dpkg -i "$DEB"
fi

echo
echo "Done. Run: ethical-lab-kit"
echo "Or open Ethical Lab Kit from your application menu."
