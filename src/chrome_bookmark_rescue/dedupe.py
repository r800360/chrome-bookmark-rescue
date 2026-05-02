from __future__ import annotations

from collections import defaultdict

from .models import Bookmark


def group_duplicates(bookmarks: list[Bookmark]) -> dict[str, list[Bookmark]]:
    groups: dict[str, list[Bookmark]] = defaultdict(list)

    for bookmark in bookmarks:
        groups[bookmark.canonical_url].append(bookmark)

    return {
        canonical_url: group
        for canonical_url, group in groups.items()
        if len(group) > 1
    }


def unique_bookmarks(bookmarks: list[Bookmark]) -> list[Bookmark]:
    """
    Keeps the first occurrence of each canonical URL.

    Later versions can choose smarter rules:
      - prefer bookmark with better title
      - prefer school/work profile
      - prefer newest
      - prefer shortest folder path
    """
    seen: set[str] = set()
    result: list[Bookmark] = []

    for bookmark in bookmarks:
        if bookmark.canonical_url in seen:
            continue

        seen.add(bookmark.canonical_url)
        result.append(bookmark)

    return result