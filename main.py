#!/usr/bin/env python3

import os
import json
from pathlib import Path


TARGET_KEYS = {
    "Name",
    "GenericName",
    "Comment",
    "Exec",
    "NoDisplay",
}

LIST_KEYS = {
    "Keywords",
    "Categories",
}


def split_semicolon_list(value):
    return [v for v in value.split(";") if v]


def get_xdg_application_dirs():
    xdg_data_home = os.environ.get(
        "XDG_DATA_HOME",
        os.path.expanduser("~/.local/share")
    )

    xdg_data_dirs = os.environ.get(
        "XDG_DATA_DIRS",
        "/usr/local/share:/usr/share"
    )

    dirs = [Path(xdg_data_home) / "applications"]

    for d in xdg_data_dirs.split(":"):
        dirs.append(Path(d) / "applications")

    return dirs


def parse_desktop_file(path):
    result = {}
    in_desktop_entry = False

    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()

                if not line or line.startswith("#"):
                    continue

                if line.startswith("["):
                    in_desktop_entry = line == "[Desktop Entry]"
                    continue

                if not in_desktop_entry or "=" not in line:
                    continue

                key, value = line.split("=", 1)

                if key in TARGET_KEYS:
                    result[key] = value
                    continue

                if key in LIST_KEYS:
                    result[key] = split_semicolon_list(value)
                    continue

                if key.startswith("Name[") or key.startswith("Comment["):
                    result[key] = value
                    continue

                if key.startswith("Keywords["):
                    result[key] = split_semicolon_list(value)

    except Exception:
        return None

    return result if result else None


def scan_desktop_entries():
    results = {}

    for directory in get_xdg_application_dirs():
        if not directory.exists():
            continue

        for path in directory.rglob("*.desktop"):
            parsed = parse_desktop_file(path)
            if parsed:
                results[str(path)] = parsed

    return results


def main():
    data = scan_desktop_entries()
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()