#!/usr/bin/python3
"""List, add and remove the Chrome profiles that are searched.

    profiles.py list-add [query]      Script Filter: profiles that can be added
    profiles.py list-remove [query]   Script Filter: profiles now searched
    profiles.py add <folder>          prints the text for the notification
    profiles.py remove <folder>       prints the text for the notification
"""

import json
import sys

import chrome


def list_items(profiles, query):
    words = chrome.fold(query).split()
    items = []
    for dir_name in profiles:
        info = chrome.profile_info(dir_name)
        text = chrome.fold(info["name"] + " " + dir_name)
        if all(word in text for word in words):
            items.append(
                {
                    "title": info["name"],
                    "subtitle": dir_name,
                    "arg": dir_name,
                    "icon": {"path": info["icon"]},
                }
            )
    return items or [{"title": "No profiles found", "valid": False}]


def main():
    command = sys.argv[1]
    value = sys.argv[2] if len(sys.argv) > 2 else ""
    searched = chrome.searched_profiles()

    if command == "list-add":
        choices = [p for p in chrome.available_profiles() if p not in searched]
        print(json.dumps({"items": list_items(choices, value)}))
    elif command == "list-remove":
        print(json.dumps({"items": list_items(searched, value)}))
    elif command in ("add", "remove"):
        if not value:
            print("No profile specified", end="")
            return
        kept = [p for p in searched if p != value]
        chrome.save_searched_profiles(kept + [value] if command == "add" else kept)
        name = chrome.profile_info(value)["name"]
        outcome = "will be searched" if command == "add" else "is no longer searched"
        print("%s %s" % (name, outcome), end="")
    else:
        sys.exit("Unknown command: " + command)


if __name__ == "__main__":
    main()
