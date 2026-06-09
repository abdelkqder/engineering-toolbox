"""
utils/export.py
===============
Export helpers for material data.

Supported formats: CSV, Excel (.xlsx)
PDF export is intentionally omitted — ReportLab adds heavy complexity
for marginal gain at this stage.
"""
from __future__ import annotations

import os
from datetime import datetime


def export_csv(df, path: str) -> str:
    """Save *df* as CSV to *path*.  Returns the resolved path."""
    path = _ensure_ext(path, ".csv")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    df.to_csv(path, index=False)
    return path


def export_excel(df, path: str) -> str:
    """Save *df* as Excel to *path*.  Returns the resolved path."""
    path = _ensure_ext(path, ".xlsx")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    df.to_excel(path, index=False, engine="openpyxl")
    return path


def default_export_path(prefix: str, ext: str) -> str:
    """Return a timestamped default export filename inside the exports/ folder."""
    _root    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    exports  = os.path.join(_root, "exports")
    os.makedirs(exports, exist_ok=True)
    ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(exports, f"{prefix}_{ts}{ext}")


def _ensure_ext(path: str, ext: str) -> str:
    if not path.lower().endswith(ext):
        path += ext
    return path
