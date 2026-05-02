from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import Bookmark
from .normalize import chrome_time_to_iso, canonicalize_url
from .categorize import categorize


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_profile_metadata(user_data_dir: Path) -> dict[str, dict[str, str | None]]:
    """
    Reads Chrome's 'Local State' file to map profile directories to display names
    and account emails when available.

    This is best-effort. Some profiles may only show as 'Person 1' or 'Default'.
    """
    local_state = user_data_dir / "Local State"

    if not local_state.exists():
        return {}

    try:
        data = load_json(local_state)
    except Exception:
        return {}

    info_cache = (
        data.get("profile", {})
        .get("info_cache", {})
    )

    result: dict[str, dict[str, str | None]] = {}

    for profile_dir_name, info in info_cache.items():
        result[profile_dir_name] = {
            "profile_name": info.get("name") or profile_dir_name,
            "account_email": info.get("user_name") or info.get("gaia_name"),
        }

    return result


def discover_bookmark_files(user_data_dir: Path) -> list[Path]:
    """
    Finds all Chrome profile Bookmarks files under the user data directory.
    Typical profile folders:
      Default
      Profile 1
      Profile 2
      Guest Profile
      System Profile
    """
    bookmark_files: list[Path] = []

    for child in user_data_dir.iterdir():
        if not child.is_dir():
            continue

        bookmark_file = child / "Bookmarks"
        if bookmark_file.exists():
            bookmark_files.append(bookmark_file)

    return sorted(bookmark_files)


def parse_bookmarks_file(bookmarks_path: Path, profile_name: str, account_email: str | None) -> list[Bookmark]:
    data = load_json(bookmarks_path)
    roots = data.get("roots", {})

    bookmarks: list[Bookmark] = []

    for root_name, root_node in roots.items():
        if not isinstance(root_node, dict):
            continue

        walk_node(
            node=root_node,
            bookmarks=bookmarks,
            source_profile_dir=str(bookmarks_path.parent),
            profile_name=profile_name,
            account_email=account_email,
            root=root_name,
            folder_parts=[],
        )

    return bookmarks


def walk_node(
    node: dict[str, Any],
    bookmarks: list[Bookmark],
    source_profile_dir: str,
    profile_name: str,
    account_email: str | None,
    root: str,
    folder_parts: list[str],
) -> None:
    node_type = node.get("type")

    if node_type == "url":
        title = node.get("name", "").strip()
        url = node.get("url", "").strip()

        if not url:
            return

        folder_path = " / ".join(folder_parts)
        canonical_url = canonicalize_url(url)
        category = categorize(title=title, url=url, folder_path=folder_path)

        bookmarks.append(
            Bookmark(
                source_profile_dir=source_profile_dir,
                profile_name=profile_name,
                account_email=account_email,
                root=root,
                folder_path=folder_path,
                title=title,
                url=url,
                canonical_url=canonical_url,
                category=category,
                date_added_iso=chrome_time_to_iso(node.get("date_added")),
            )
        )

        return

    if node_type == "folder" or "children" in node:
        folder_name = node.get("name", "").strip()

        next_folder_parts = folder_parts
        if folder_name:
            next_folder_parts = folder_parts + [folder_name]

        for child in node.get("children", []):
            if isinstance(child, dict):
                walk_node(
                    node=child,
                    bookmarks=bookmarks,
                    source_profile_dir=source_profile_dir,
                    profile_name=profile_name,
                    account_email=account_email,
                    root=root,
                    folder_parts=next_folder_parts,
                )