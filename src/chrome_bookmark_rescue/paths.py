from __future__ import annotations

import os
from pathlib import Path


def chrome_user_data_dirs() -> list[Path]:
    """
    Finds likely Chrome user data directories on Windows.

    Main target:
      C:\\Users\\<you>\\AppData\\Local\\Google\\Chrome\\User Data
    """
    local_app_data = os.environ.get("LOCALAPPDATA")
    candidates: list[Path] = []

    if local_app_data:
        candidates.append(Path(local_app_data) / "Google" / "Chrome" / "User Data")
        candidates.append(Path(local_app_data) / "Google" / "Chrome Beta" / "User Data")
        candidates.append(Path(local_app_data) / "Google" / "Chrome SxS" / "User Data")

    return [p for p in candidates if p.exists()]


def default_export_dir() -> Path:
    return Path.cwd() / "exports"