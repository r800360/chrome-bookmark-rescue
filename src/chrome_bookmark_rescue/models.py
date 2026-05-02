from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Optional


@dataclass(frozen=True)
class Bookmark:
    source_profile_dir: str
    profile_name: str
    account_email: Optional[str]
    root: str
    folder_path: str
    title: str
    url: str
    canonical_url: str
    category: str
    date_added_iso: Optional[str]

    def to_dict(self) -> dict:
        return asdict(self)