"""Environment helpers shared by notebooks, tests, and container checks."""

from __future__ import annotations

import os
from pathlib import Path


def configured_data_dirs() -> dict[str, Path]:
    """Return the data directories configured for the project environment."""

    data_dir = Path(os.getenv("PROJECT_DATA_DIR", "/workspace/data"))
    return {
        "data": data_dir,
        "raw": Path(os.getenv("PROJECT_RAW_DATA_DIR", str(data_dir / "raw"))),
        "processed": Path(
            os.getenv("PROJECT_PROCESSED_DATA_DIR", str(data_dir / "processed"))
        ),
    }


def smoke_status() -> dict[str, object]:
    """Return a notebook-friendly status snapshot for the project setup."""

    data_dirs = configured_data_dirs()
    return {
        "package_importable": True,
        "data_dirs_exist": all(path.exists() for path in data_dirs.values()),
        "data_dirs": {name: str(path) for name, path in data_dirs.items()},
    }
