import os
import sys
from pathlib import Path


APP_NAME = "MVP"


def app_data_dir() -> Path:
    """Return %APPDATA%\\MVP and create it when needed."""
    roaming = os.getenv("APPDATA")
    if roaming:
        path = Path(roaming) / APP_NAME
    else:
        path = Path.home() / ".mvp"

    path.mkdir(parents=True, exist_ok=True)
    return path


def logs_dir() -> Path:
    path = app_data_dir() / "logs"
    path.mkdir(parents=True, exist_ok=True)
    return path


def resource_path(relative_path: str) -> Path:
    """
    Resolve resources both from source code and from a PyInstaller bundle.
    """
    if hasattr(sys, "_MEIPASS"):
        base = Path(getattr(sys, "_MEIPASS"))
    else:
        base = Path(__file__).resolve().parents[2]

    return base / relative_path
