from __future__ import annotations

from pathlib import Path

from .chrome_reader import (
    discover_bookmark_files,
    load_profile_metadata,
    parse_bookmarks_file,
)
from .dedupe import unique_bookmarks
from .exporters import (
    export_bookmarks_html,
    export_csv,
    export_duplicate_report,
    export_json,
    export_markdown,
    export_summary_report,
    export_uncategorized_report,
)
from .paths import chrome_user_data_dirs, default_export_dir


def scan_all_chrome_profiles() -> list:
    all_bookmarks = []

    for user_data_dir in chrome_user_data_dirs():
        metadata = load_profile_metadata(user_data_dir)
        bookmark_files = discover_bookmark_files(user_data_dir)

        for bookmarks_path in bookmark_files:
            profile_dir_name = bookmarks_path.parent.name
            profile_meta = metadata.get(profile_dir_name, {})

            profile_name = profile_meta.get("profile_name") or profile_dir_name
            account_email = profile_meta.get("account_email")

            try:
                bookmarks = parse_bookmarks_file(
                    bookmarks_path=bookmarks_path,
                    profile_name=profile_name,
                    account_email=account_email,
                )
            except Exception as exc:
                print(f"[WARN] Could not read {bookmarks_path}: {exc}")
                continue

            all_bookmarks.extend(bookmarks)

    return all_bookmarks


def run_rescue(export_dir: Path | None = None) -> None:
    export_dir = export_dir or default_export_dir()
    export_dir.mkdir(parents=True, exist_ok=True)

    print("[chrome-bookmark-rescue] Scanning Chrome profiles...")
    bookmarks = scan_all_chrome_profiles()

    if not bookmarks:
        print("[chrome-bookmark-rescue] No bookmarks found.")
        return

    unique = unique_bookmarks(bookmarks)

    print(f"[chrome-bookmark-rescue] Found {len(bookmarks)} total bookmarks.")
    print(f"[chrome-bookmark-rescue] Found {len(unique)} unique bookmarks after dedupe.")
    print(f"[chrome-bookmark-rescue] Exporting to {export_dir.resolve()}")

    export_json(bookmarks, export_dir / "all_bookmarks_raw.json")
    export_csv(bookmarks, export_dir / "all_bookmarks_raw.csv")

    export_json(unique, export_dir / "bookmarks_unique.json")
    export_csv(unique, export_dir / "bookmarks_unique.csv")
    export_markdown(unique, export_dir / "bookmarks_unique.md")
    export_bookmarks_html(unique, export_dir / "bookmarks_importable.html")

    export_duplicate_report(bookmarks, export_dir / "duplicate_report.md")
    export_summary_report(bookmarks, export_dir / "summary_report.md")
    export_uncategorized_report(bookmarks, export_dir / "uncategorized_report.md")

    print("[chrome-bookmark-rescue] Done.")
    print("")
    print("Important files:")
    print(f"  {export_dir / 'summary_report.md'}")
    print(f"  {export_dir / 'duplicate_report.md'}")
    print(f"  {export_dir / 'bookmarks_unique.md'}")
    print(f"  {export_dir / 'bookmarks_importable.html'}")