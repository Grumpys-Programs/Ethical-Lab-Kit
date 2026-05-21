#!/usr/bin/env bash
# Build a .deb package for Ethical Lab Kit (Debian, Ubuntu, Kali, Mint, etc.)
set -euo pipefail
cd "$(dirname "$0")"

PKG=ethical-lab-kit
VERSION="$(tr -d '\r\n' < VERSION 2>/dev/null || echo 1.0.0)"

echo "==> Ethical Lab Kit .deb builder"
echo "    Version: ${VERSION}"
echo

if ! command -v dpkg-buildpackage >/dev/null 2>&1; then
	echo "Installing build tools (needs sudo)…"
	sudo apt-get update -qq
	sudo apt-get install -y debhelper build-essential
fi

# Sync changelog version with VERSION (optional convenience)
if [ -f debian/changelog ]; then
	current="$(dpkg-parsechangelog -SVersion 2>/dev/null || true)"
	want="${VERSION}-1"
	if [ -n "$current" ] && [ "$current" != "$want" ]; then
		echo "Note: debian/changelog is ${current}; VERSION is ${VERSION}."
		echo "      Edit debian/changelog if you need ${want} on the .deb filename."
	fi
fi

echo "==> Building package…"
export DEB_BUILD_OPTIONS=nocheck
dpkg-buildpackage -us -uc -b

DEB="../${PKG}_${VERSION}-1_all.deb"
if [ ! -f "$DEB" ]; then
	# dpkg-buildpackage names from changelog, not VERSION file
	DEB="$(ls -1t ../*.deb 2>/dev/null | head -1)"
fi

echo
echo "==> Done."
if [ -f "$DEB" ]; then
	echo "    Package: $DEB"
	echo
	echo "Install:"
	echo "    sudo dpkg -i $(basename "$DEB")"
	echo "    sudo apt-get install -f -y"
	echo "Or: ./install-deb.sh $(basename "$DEB")"
	echo
	echo "Then run from the app menu or:"
	echo "    ethical-lab-kit"
else
	echo "    Look for ../*.deb in the parent directory."
fi
