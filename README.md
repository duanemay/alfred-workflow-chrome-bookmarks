# Chrome Bookmarks Alfred Workflow

This Alfred workflow can search your Chrome Bookmarks across multiple Chrome Profiles.

## Features

1. Shows matching Chrome Bookmarks.
2. Matches and Displays the Title of bookmark, URL, and Folder name.
3. Reads Chrome's bookmark files directly, so new bookmarks show up right away
4. Add and remove your chrome profiles to control which accounts are shown in search results  
5. Displays the icon for the Chrome Profile that owns the bookmark. 

## How to Use

Type `bm` to see your bookmarks

Start typing a query and the bookmarks get filtered.
 
Type `bm-add` or `bm-remove` then select a listed profile to customize profiles that are searched.

**Note:** `bm-remove` will show the profiles that are currently being searched.
`bm-add` will show the profiles that can still be added

## Requirements

- Alfred with the Powerpack
- `/usr/bin/python3`, which comes with Apple's Command Line Tools (`xcode-select --install`)

There are no Python packages to install.

## Install

```bash
./build.sh
open "Chrome Bookmarks.alfredworkflow"
```

If version 1 is installed, choose to replace it. Your list of searched profiles is kept.

## Test

```bash
python3 -m unittest
```

## Changes in 2.0

- Runs on Python 3. Version 1 needed `/usr/bin/python` (Python 2), which macOS 12.3 removed.
- No longer needs Alfred-Workflow or Whoosh, and no longer keeps a search index.
- Every word in the query must match. Version 1 also returned near matches, such as misspellings.
- Includes bookmarks that Chrome saves to a signed-in account (`AccountBookmarks`).

## Todo

1. Icon in results, show a small chrome icon in corner of the Profile icon
2. Ensure launch in correct profile in Chrome

## Updates

The workflow updates itself. Once a day, when you use it, it checks this repo's latest GitHub release. If there is a newer version it downloads it and Alfred asks whether to update; your hotkeys and settings are kept. To turn this off, add a workflow variable `AUTO_UPDATE` set to `0`.

Every change pushed to `master` is released automatically as the next patch version (Actions > Release). Run that workflow by hand for a minor or major version.
