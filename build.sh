#!/bin/bash
# Build "Chrome Bookmarks.alfredworkflow" in this folder. Double-click it to install.
set -euo pipefail
cd "$(dirname "$0")"
out="Chrome Bookmarks.alfredworkflow"
rm -f "$out"
zip -q "$out" info.plist ./*.png bookmarks.py profiles.py chrome.py update.sh
echo "Built $out"
