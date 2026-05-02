from __future__ import annotations

import argparse
from pathlib import Path

from .app import run_rescue, scan_all_chrome_profiles
from .paths import chrome_user_data_dirs


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="chrome-bookmark-rescue",
        description="Rescue, deduplicate, and organize Chrome bookmarks across profiles.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("profiles", help="Show detected Chrome user data directories.")

    scan_parser = subparsers.add_parser("scan", help="Scan Chrome profiles and print bookmark count.")

    rescue_parser = subparsers.add_parser("rescue", help="Export cleaned bookmark archive.")
    rescue_parser.add_argument(
        "--export-dir",
        type=Path,
        default=None,
        help="Directory where exports should be written. Defaults to ./exports.",
    )

    args = parser.parse_args()

    if args.command == "profiles":
        dirs = chrome_user_data_dirs()

        if not dirs:
            print("No Chrome user data directories found.")
            return

        for directory in dirs:
            print(directory)

    elif args.command == "scan":
        bookmarks = scan_all_chrome_profiles()
        print(f"Found {len(bookmarks)} bookmarks.")

    elif args.command == "rescue":
        run_rescue(export_dir=args.export_dir)


if __name__ == "__main__":
    main()