#!/bin/bash
# Self-update for this Alfred workflow. The script filters start it in the background.
# At most once a day it asks GitHub for the latest release. If that release is newer than the
# installed version, it downloads the .alfredworkflow file and opens it, so Alfred offers to update.
# Alfred keeps your hotkeys and settings when you accept. Set the workflow variable
# AUTO_UPDATE=0 to turn this off.
REPO="duanemay/alfred-workflow-chrome-bookmarks"

[ "${AUTO_UPDATE:-1}" = "0" ] && exit 0
cache="${alfred_workflow_cache:-$HOME/Library/Caches/com.runningwithcrayons.Alfred/Workflow Data/${alfred_workflow_bundleid:-$REPO}}"
mkdir -p "$cache" || exit 0
stamp="$cache/last-update-check"
if [ -n "$(find "$stamp" -mmin -1440 2>/dev/null)" ]; then
  exit 0
fi
touch "$stamp"

current="${alfred_workflow_version:-$(/usr/libexec/PlistBuddy -c 'Print :version' info.plist 2>/dev/null)}"
json=$(curl -fsSL -m 15 -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$REPO/releases/latest") || exit 0
latest=$(printf '%s' "$json" | plutil -extract tag_name raw -o - - 2>/dev/null) || exit 0
latest="${latest#v}"

# newer A B: true when version A is above version B (numbers compared part by part).
newer() {
  awk -v a="$1" -v b="$2" 'BEGIN {
    n = split(a, x, "."); m = split(b, y, "."); if (m > n) n = m
    for (i = 1; i <= n; i++) { if (x[i] + 0 > y[i] + 0) exit 0; if (x[i] + 0 < y[i] + 0) exit 1 }
    exit 1 }'
}
newer "$latest" "$current" || exit 0

url=""
i=0
while asset=$(printf '%s' "$json" | plutil -extract "assets.$i.browser_download_url" raw -o - - 2>/dev/null); do
  case "$asset" in *.alfredworkflow) url="$asset"; break ;; esac
  i=$((i + 1))
done
[ -n "$url" ] || exit 0

file="$cache/update-$latest.alfredworkflow"
curl -fsSL -m 300 -o "$file.part" "$url" && mv "$file.part" "$file" && open "$file"
