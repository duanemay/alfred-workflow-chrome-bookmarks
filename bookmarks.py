#!/usr/bin/python3
"""Alfred Script Filter: search Chrome bookmarks."""

import json
import re
import sys

import chrome

MAX_RESULTS = 20


def score(bookmark, words):
    """Rank a match, or return None if any word is missing.

    A word at the start of a title word counts most, then elsewhere in the
    title, then in the folder or URL.
    """
    title = chrome.fold(bookmark["name"])
    rest = chrome.fold(bookmark["folder"] + " " + bookmark["url"])
    total = 0
    for word in words:
        if re.search(r"(?<!\w)" + re.escape(word), title):
            total += 3
        elif word in title:
            total += 2
        elif word in rest:
            total += 1
        else:
            return None
    return total


def search(bookmarks, query):
    words = chrome.fold(query).split()
    matches = []
    for bookmark in bookmarks:
        points = score(bookmark, words)
        if points is not None:
            matches.append((-points, len(bookmark["url"]), bookmark["name"], bookmark))
    matches.sort(key=lambda match: match[:3])
    return [match[3] for match in matches[:MAX_RESULTS]]


def to_item(bookmark):
    folder = "in " + bookmark["folder"] + " " if bookmark["folder"] else ""
    return {
        "title": bookmark["name"] or bookmark["url"],
        "subtitle": folder + "(" + bookmark["url"] + ")",
        "arg": bookmark["url"],
        "icon": {"path": bookmark["icon"]},
    }


def message(title, subtitle):
    return {"title": title, "subtitle": subtitle, "valid": False}


def main():
    query = sys.argv[1] if len(sys.argv) > 1 else ""
    bookmarks = chrome.bookmarks(chrome.searched_profiles())
    if not bookmarks:
        items = [message("No bookmarks found", "Use bm-add to add Chrome profiles")]
    else:
        items = [to_item(b) for b in search(bookmarks, query)]
        if not items:
            items = [message("No bookmarks found", "Try a different query")]
    print(json.dumps({"items": items}))


if __name__ == "__main__":
    main()
