from __future__ import annotations

import csv
import html
import json
from collections import Counter
from pathlib import Path

from .models import Bookmark
from .dedupe import group_duplicates, unique_bookmarks


def export_json(bookmarks: list[Bookmark], path: Path) -> None:
    data = [bookmark.to_dict() for bookmark in bookmarks]

    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def export_csv(bookmarks: list[Bookmark], path: Path) -> None:
    fieldnames = [
        "category",
        "title",
        "url",
        "canonical_url",
        "profile_name",
        "account_email",
        "root",
        "folder_path",
        "date_added_iso",
        "source_profile_dir",
    ]

    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for bookmark in bookmarks:
            row = bookmark.to_dict()
            writer.writerow(row)


def export_markdown(bookmarks: list[Bookmark], path: Path) -> None:
    by_category: dict[str, list[Bookmark]] = {}

    for bookmark in bookmarks:
        by_category.setdefault(bookmark.category, []).append(bookmark)

    lines: list[str] = []
    lines.append("# Rescued Chrome Bookmarks")
    lines.append("")
    lines.append(f"Total unique bookmarks: {len(bookmarks)}")
    lines.append("")

    for category in sorted(by_category):
        lines.append(f"## {category}")
        lines.append("")

        for bookmark in sorted(by_category[category], key=lambda b: (b.title.lower(), b.url.lower())):
            title = bookmark.title or bookmark.url
            folder = f" — `{bookmark.folder_path}`" if bookmark.folder_path else ""
            profile = bookmark.account_email or bookmark.profile_name
            lines.append(f"- [{title}]({bookmark.url}){folder} — {profile}")

        lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")


def export_bookmarks_html(bookmarks: list[Bookmark], path: Path) -> None:
    """
    Creates a Chrome-importable bookmarks HTML file.

    Chrome can import this from:
      chrome://bookmarks > three-dot menu > Import bookmarks
    """
    by_category: dict[str, list[Bookmark]] = {}

    for bookmark in bookmarks:
        by_category.setdefault(bookmark.category, []).append(bookmark)

    lines: list[str] = []
    lines.append("<!DOCTYPE NETSCAPE-Bookmark-file-1>")
    lines.append('<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">')
    lines.append("<TITLE>Chrome Bookmark Rescue</TITLE>")
    lines.append("<H1>Chrome Bookmark Rescue</H1>")
    lines.append("<DL><p>")

    for category in sorted(by_category):
        lines.append(f"    <DT><H3>{html.escape(category)}</H3>")
        lines.append("    <DL><p>")

        for bookmark in sorted(by_category[category], key=lambda b: (b.title.lower(), b.url.lower())):
            title = html.escape(bookmark.title or bookmark.url)
            url = html.escape(bookmark.url, quote=True)
            lines.append(f'        <DT><A HREF="{url}">{title}</A>')

        lines.append("    </DL><p>")

    lines.append("</DL><p>")

    path.write_text("\n".join(lines), encoding="utf-8")


def export_duplicate_report(bookmarks: list[Bookmark], path: Path) -> None:
    duplicates = group_duplicates(bookmarks)

    lines: list[str] = []
    lines.append("# Duplicate Bookmark Report")
    lines.append("")
    lines.append(f"Duplicate URL groups: {len(duplicates)}")
    lines.append("")

    for canonical_url, group in sorted(duplicates.items(), key=lambda item: len(item[1]), reverse=True):
        lines.append(f"## {canonical_url}")
        lines.append("")
        lines.append(f"Copies: {len(group)}")
        lines.append("")

        for bookmark in group:
            profile = bookmark.account_email or bookmark.profile_name
            folder = bookmark.folder_path or "(no folder)"
            lines.append(f"- **{bookmark.title or bookmark.url}**")
            lines.append(f"  - Profile: `{profile}`")
            lines.append(f"  - Folder: `{folder}`")
            lines.append(f"  - URL: {bookmark.url}")

        lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")


def export_summary_report(bookmarks: list[Bookmark], path: Path) -> None:
    unique = unique_bookmarks(bookmarks)
    duplicates = group_duplicates(bookmarks)

    category_counts = Counter(bookmark.category for bookmark in bookmarks)
    profile_counts = Counter(bookmark.account_email or bookmark.profile_name for bookmark in bookmarks)
    folder_counts = Counter(bookmark.folder_path for bookmark in bookmarks if bookmark.folder_path)

    lines: list[str] = []
    lines.append("# Chrome Bookmark Rescue Summary")
    lines.append("")
    lines.append(f"Total bookmarks found: {len(bookmarks)}")
    lines.append(f"Unique bookmarks after URL dedupe: {len(unique)}")
    lines.append(f"Duplicate URL groups: {len(duplicates)}")
    lines.append("")

    lines.append("## Bookmarks by category")
    lines.append("")
    for category, count in category_counts.most_common():
        lines.append(f"- {category}: {count}")
    lines.append("")

    lines.append("## Bookmarks by profile/account")
    lines.append("")
    for profile, count in profile_counts.most_common():
        lines.append(f"- {profile}: {count}")
    lines.append("")

    lines.append("## Most common folder paths")
    lines.append("")
    for folder, count in folder_counts.most_common(30):
        lines.append(f"- `{folder}`: {count}")
    lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")

def export_uncategorized_report(bookmarks: list[Bookmark], path: Path) -> None:
    uncategorized = [
        bookmark for bookmark in bookmarks
        if bookmark.category == "Uncategorized"
    ]

    lines: list[str] = []
    lines.append("# Uncategorized Bookmark Report")
    lines.append("")
    lines.append(f"Uncategorized bookmarks: {len(uncategorized)}")
    lines.append("")

    for bookmark in sorted(uncategorized, key=lambda b: b.url.lower()):
        profile = bookmark.account_email or bookmark.profile_name
        folder = bookmark.folder_path or "(no folder)"
        lines.append(f"- **{bookmark.title or bookmark.url}**")
        lines.append(f"  - URL: {bookmark.url}")
        lines.append(f"  - Profile: `{profile}`")
        lines.append(f"  - Folder: `{folder}`")
        lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")