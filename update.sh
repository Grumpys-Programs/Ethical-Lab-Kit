#!/usr/bin/env bash
# Update Ethical Lab Kit from Git (run after you publish on GitHub)
set -euo pipefail
cd "$(dirname "$0")"

if [[ ! -d .git ]]; then
  echo "This folder is not a git clone."
  echo ""
  echo "First-time setup:"
  echo "  1. Create a repo on GitHub and push this project."
  echo "  2. On this machine: git clone https://github.com/YOU/REPO.git"
  echo "  3. Later updates: run ./update.sh inside that folder"
  echo ""
  echo "Or download the newest ZIP from GitHub Releases and replace these files."
  exit 1
fi

echo "Fetching latest changes…"
git fetch --quiet

behind="$(git rev-list --count HEAD.."@{u}" 2>/dev/null || echo 0)"
if [[ "${behind}" == "0" ]]; then
  echo "Already up to date ($(cat VERSION 2>/dev/null || echo unknown))."
  exit 0
fi

echo "Updating (${behind} commit(s))…"
git pull --ff-only
echo "Done. Version: $(cat VERSION 2>/dev/null || echo unknown)"
echo "Restart the app: python3 pentest_installer.py --gui"
