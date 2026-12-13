"""Run with: python3 -m unittest"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent


def url(name, address):
    return {"type": "url", "name": name, "url": address}


def folder(name, *children):
    return {"type": "folder", "name": name, "children": list(children)}


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.chrome = Path(temp.name) / "Chrome Dir"
        self.data = Path(temp.name) / "Workflow Data" / "bookmarks"  # not created, as in Alfred
        self.write_profile(
            "Default",
            "Personal",
            folder("Bookmarks bar",
                   url("GitHub", "https://github.com/"),
                   folder("Food", url("Café menu", "https://example.com/menu")),
                   url('Say "hi" $HOME', "https://example.com/quotes")),
        )
        self.write_profile("Profile 1", "Work", folder("Bookmarks bar", url("Jira board", "https://jira.example.com/")))

    def write_profile(self, dir_name, name, bar, file_name="Bookmarks"):
        profile = self.chrome / dir_name
        profile.mkdir(parents=True, exist_ok=True)
        roots = {"bookmark_bar": bar, "sync_transaction_version": "12"}
        (profile / file_name).write_text(json.dumps({"roots": roots}), encoding="utf-8")
        (profile / "Preferences").write_text(json.dumps({"profile": {"name": name}}), encoding="utf-8")

    def run_script(self, *args):
        env = dict(os.environ, CHROME_DIR=str(self.chrome), alfred_workflow_data=str(self.data))
        return subprocess.run([sys.executable, *args], cwd=HERE, env=env, check=True,
                              stdout=subprocess.PIPE, encoding="utf-8").stdout

    def titles(self, *args):
        return [item["title"] for item in json.loads(self.run_script(*args))["items"]]

    def test_empty_query_lists_default_profile_shortest_url_first(self):
        self.assertEqual(self.titles("bookmarks.py", ""), ["GitHub", "Café menu", 'Say "hi" $HOME'])

    def test_result_has_url_and_folder(self):
        item = json.loads(self.run_script("bookmarks.py", "menu"))["items"][0]
        self.assertEqual(item["arg"], "https://example.com/menu")
        self.assertEqual(item["subtitle"], "in Food (https://example.com/menu)")

    def test_accents_case_folder_and_url_match(self):
        self.assertEqual(self.titles("bookmarks.py", "CAFE"), ["Café menu"])
        self.assertEqual(self.titles("bookmarks.py", "food menu"), ["Café menu"])
        self.assertEqual(self.titles("bookmarks.py", "github.com"), ["GitHub"])

    def test_special_characters_in_query(self):
        self.assertEqual(self.titles("bookmarks.py", '"hi" $HOME'), ['Say "hi" $HOME'])
        self.assertEqual(self.titles("bookmarks.py", "(["), ["No bookmarks found"])

    def test_title_match_ranks_above_url_match(self):
        self.write_profile("Default", "Personal", folder(
            "Bookmarks bar", url("Other", "https://a.io/java"), url("Java docs", "https://docs.example.com/long")))
        self.assertEqual(self.titles("bookmarks.py", "java"), ["Java docs", "Other"])

    def test_account_bookmarks_are_included_without_duplicates(self):
        self.write_profile("Default", "Personal", folder(
            "Bookmarks bar", url("GitHub", "https://github.com/"), url("Synced", "https://synced.example.com/")),
            "AccountBookmarks")
        self.assertEqual(self.titles("bookmarks.py", "github"), ["GitHub"])
        self.assertEqual(self.titles("bookmarks.py", "synced"), ["Synced"])

    def test_add_then_remove_profile(self):
        self.assertEqual(self.titles("profiles.py", "list-add", ""), ["Work"])
        self.assertEqual(self.run_script("profiles.py", "add", "Profile 1"), "Work will be searched")
        self.run_script("profiles.py", "add", "Profile 1")  # adding twice keeps one entry
        self.assertEqual(self.titles("profiles.py", "list-remove", ""), ["Personal", "Work"])
        self.assertEqual(self.titles("bookmarks.py", "jira"), ["Jira board"])
        self.assertEqual(self.run_script("profiles.py", "remove", "Profile 1"), "Work is no longer searched")
        self.assertEqual(self.titles("bookmarks.py", "jira"), ["No bookmarks found"])

    def test_settings_from_version_1_are_kept(self):
        self.data.mkdir(parents=True)
        path = self.data / "settings.json"
        path.write_text(json.dumps({"profiles": ["Profile 1"], "currentIndex": "blue"}))
        self.assertEqual(self.titles("bookmarks.py", ""), ["Jira board"])
        self.run_script("profiles.py", "add", "Default")
        self.assertEqual(json.loads(path.read_text()),
                         {"profiles": ["Profile 1", "Default"], "currentIndex": "blue"})


if __name__ == "__main__":
    unittest.main()
