"""Read Chrome profiles and bookmarks, and the list of profiles to search.

Standard library only, so the workflow runs on the python3 that ships with
Apple's Command Line Tools.
"""

import json
import os
import unicodedata
from pathlib import Path

CHROME_DIR = Path(
    os.environ.get("CHROME_DIR")
    or Path.home() / "Library/Application Support/Google/Chrome"
)
# Chrome keeps bookmarks saved to a signed-in account in their own file.
BOOKMARK_FILES = ("Bookmarks", "AccountBookmarks")
DEFAULT_PROFILES = ["Default"]
FALLBACK_ICON = "icon.png"


def settings_file():
    """Alfred sets alfred_workflow_data, but doesn't create the folder."""
    data_dir = os.environ.get("alfred_workflow_data")
    if not data_dir:
        raise RuntimeError("alfred_workflow_data is not set; run this from Alfred")
    return Path(data_dir) / "settings.json"


def _load_settings():
    path = settings_file()
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def searched_profiles():
    """Folder names of the profiles to search, such as "Default"."""
    return list(_load_settings().get("profiles", DEFAULT_PROFILES))


def save_searched_profiles(profiles):
    settings = _load_settings()
    settings["profiles"] = profiles
    path = settings_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(settings, indent=2), encoding="utf-8")
    temp.replace(path)


def profile_info(dir_name):
    """Display name and icon for one profile folder."""
    profile_dir = CHROME_DIR / dir_name
    name = dir_name
    try:
        prefs = json.loads((profile_dir / "Preferences").read_text(encoding="utf-8"))
        name = prefs["profile"]["name"]
    except (OSError, ValueError, KeyError):
        pass  # no readable Preferences: show the folder name
    icon = profile_dir / "Google Profile Picture.png"
    return {
        "dir": dir_name,
        "name": name,
        "icon": str(icon) if icon.is_file() else FALLBACK_ICON,
    }


def available_profiles():
    """Folder names of every Chrome profile that has bookmarks."""
    return sorted(
        {path.parent.name for name in BOOKMARK_FILES for path in CHROME_DIR.glob("*/" + name)}
    )


def _walk(node, folder):
    for item in node.get("children", []):
        name = item.get("name", "")
        if "children" in item:
            yield from _walk(item, folder + " : " + name if folder else name)
        elif item.get("url"):
            yield {"name": name, "url": item["url"], "folder": folder}


def bookmarks(profiles):
    """Every bookmark in the given profiles, once per profile."""
    found = []
    for dir_name in profiles:
        icon = profile_info(dir_name)["icon"]
        seen = set()
        for file_name in BOOKMARK_FILES:
            path = CHROME_DIR / dir_name / file_name
            if not path.is_file():
                continue
            roots = json.loads(path.read_text(encoding="utf-8")).get("roots", {})
            for root in roots.values():
                if not isinstance(root, dict):
                    continue
                for bookmark in _walk(root, ""):
                    key = (bookmark["name"], bookmark["url"], bookmark["folder"])
                    if key not in seen:
                        seen.add(key)
                        found.append(dict(bookmark, icon=icon))
    return found


def fold(text):
    """Lower-case and strip accents, so "cafe" finds "Café"."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()
