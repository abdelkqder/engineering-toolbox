"""
models/materials.py
===================
Excel-backed material database.

• Loads from  data/materials.xlsx  on first access.
• Creates a default file with 8 built-in materials if none exists.
• Exposes a clean API used by every page that needs material data.
"""
from __future__ import annotations

import os
from datetime import datetime
from typing import Optional

import pandas as pd

# ── Path resolution ─────────────────────────────────────────────────────────
_HERE      = os.path.dirname(os.path.abspath(__file__))
_ROOT      = os.path.dirname(_HERE)
EXCEL_PATH = os.path.join(_ROOT, "data", "materials.xlsx")

# ── Column schema ────────────────────────────────────────────────────────────
COLUMNS = [
    "Material",
    "Density (kg/m³)",
    "Young Modulus (GPa)",
    "Yield Strength (MPa)",
    "Ultimate Strength (MPa)",
    "Poisson Ratio",
    "Thermal Expansion (µm/m·K)",
    "Added",          # ISO-8601 timestamp — set automatically
]

# Columns used in the comparison radar chart (must be numeric)
RADAR_COLS = [
    "Density (kg/m³)",
    "Young Modulus (GPa)",
    "Yield Strength (MPa)",
    "Ultimate Strength (MPa)",
]

# ── Built-in seed data ───────────────────────────────────────────────────────
_DEFAULTS: list[dict] = [
    {"Material":"Steel AISI 1020",   "Density (kg/m³)":7850,  "Young Modulus (GPa)":200, "Yield Strength (MPa)":210,  "Ultimate Strength (MPa)":380,  "Poisson Ratio":0.29, "Thermal Expansion (µm/m·K)":11.7},
    {"Material":"Aluminium 6061-T6", "Density (kg/m³)":2700,  "Young Modulus (GPa)":69,  "Yield Strength (MPa)":276,  "Ultimate Strength (MPa)":310,  "Poisson Ratio":0.33, "Thermal Expansion (µm/m·K)":23.6},
    {"Material":"Titanium Ti-6Al-4V","Density (kg/m³)":4430,  "Young Modulus (GPa)":114, "Yield Strength (MPa)":880,  "Ultimate Strength (MPa)":950,  "Poisson Ratio":0.34, "Thermal Expansion (µm/m·K)":8.6},
    {"Material":"Brass C26000",      "Density (kg/m³)":8530,  "Young Modulus (GPa)":110, "Yield Strength (MPa)":200,  "Ultimate Strength (MPa)":525,  "Poisson Ratio":0.37, "Thermal Expansion (µm/m·K)":20.3},
    {"Material":"Grey Cast Iron",    "Density (kg/m³)":7200,  "Young Modulus (GPa)":100, "Yield Strength (MPa)":None, "Ultimate Strength (MPa)":200,  "Poisson Ratio":0.26, "Thermal Expansion (µm/m·K)":10.5},
    {"Material":"Copper C11000",     "Density (kg/m³)":8960,  "Young Modulus (GPa)":117, "Yield Strength (MPa)":70,   "Ultimate Strength (MPa)":220,  "Poisson Ratio":0.34, "Thermal Expansion (µm/m·K)":17.0},
    {"Material":"Stainless 316L",    "Density (kg/m³)":7990,  "Young Modulus (GPa)":193, "Yield Strength (MPa)":170,  "Ultimate Strength (MPa)":485,  "Poisson Ratio":0.27, "Thermal Expansion (µm/m·K)":16.0},
    {"Material":"CFRP Composite",    "Density (kg/m³)":1600,  "Young Modulus (GPa)":95,  "Yield Strength (MPa)":600,  "Ultimate Strength (MPa)":900,  "Poisson Ratio":0.30, "Thermal Expansion (µm/m·K)":3.5},
    {"Material":"Magnesium AZ31B",   "Density (kg/m³)":1770,  "Young Modulus (GPa)":45,  "Yield Strength (MPa)":200,  "Ultimate Strength (MPa)":260,  "Poisson Ratio":0.35, "Thermal Expansion (µm/m·K)":26.0},
    {"Material":"Inconel 718",       "Density (kg/m³)":8190,  "Young Modulus (GPa)":200, "Yield Strength (MPa)":1100, "Ultimate Strength (MPa)":1375, "Poisson Ratio":0.29, "Thermal Expansion (µm/m·K)":13.0},
    {"Material":"Nylon PA66",        "Density (kg/m³)":1140,  "Young Modulus (GPa)":3,   "Yield Strength (MPa)":60,   "Ultimate Strength (MPa)":85,   "Poisson Ratio":0.40, "Thermal Expansion (µm/m·K)":80.0},
    {"Material":"Polycarbonate",     "Density (kg/m³)":1200,  "Young Modulus (GPa)":2.4, "Yield Strength (MPa)":55,   "Ultimate Strength (MPa)":65,   "Poisson Ratio":0.37, "Thermal Expansion (µm/m·K)":65.0},
]


class MaterialDatabase:
    """
    Thin wrapper around a pandas DataFrame backed by an Excel file.

    All mutation methods call ``save()`` automatically.
    """

    def __init__(self, path: str = EXCEL_PATH) -> None:
        self.path = path
        self._df: pd.DataFrame = self._load()

    # ── I/O ─────────────────────────────────────────────────────────────────
    def _load(self) -> pd.DataFrame:
        """Load from Excel, or create the file from defaults if missing."""
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        if os.path.exists(self.path):
            try:
                df = pd.read_excel(self.path, engine="openpyxl")
                # Ensure all schema columns exist
                for col in COLUMNS:
                    if col not in df.columns:
                        df[col] = None
                return df[COLUMNS].copy()
            except Exception:
                pass   # Fall through to defaults on corrupt file
        return self._create_default()

    def _create_default(self) -> pd.DataFrame:
        """Build the default DataFrame and persist it."""
        rows = []
        ts = datetime.now().isoformat(timespec="seconds")
        for d in _DEFAULTS:
            row = {c: None for c in COLUMNS}
            row.update(d)
            row["Added"] = ts
            rows.append(row)
        df = pd.DataFrame(rows, columns=COLUMNS)
        self._save_df(df)
        return df

    def _save_df(self, df: pd.DataFrame) -> None:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        df.to_excel(self.path, index=False, engine="openpyxl")

    def save(self) -> None:
        """Persist the current in-memory DataFrame to disk."""
        self._save_df(self._df)

    # ── Read API ─────────────────────────────────────────────────────────────
    @property
    def df(self) -> pd.DataFrame:
        """Return a copy of the full DataFrame."""
        return self._df.copy()

    @property
    def names(self) -> list[str]:
        return self._df["Material"].dropna().tolist()

    @property
    def count(self) -> int:
        return len(self._df)

    def get(self, name: str) -> Optional[pd.Series]:
        """Return the row for *name*, or None if not found."""
        mask = self._df["Material"] == name
        if not mask.any():
            return None
        return self._df[mask].iloc[0]

    def recent(self, n: int = 5) -> list[str]:
        """Return the *n* most recently added material names."""
        tmp = self._df.copy()
        tmp["_ts"] = pd.to_datetime(tmp["Added"], errors="coerce")
        return tmp.sort_values("_ts", ascending=False).head(n)["Material"].tolist()

    def search(self, col: str, op: str, value: float) -> pd.DataFrame:
        """
        Filter materials by a numeric property.

        Parameters
        ----------
        col   : column name, e.g. "Density (kg/m³)"
        op    : one of  "<"  ">"  "="
        value : numeric threshold
        """
        series = pd.to_numeric(self._df[col], errors="coerce")
        if op == "<":
            mask = series < value
        elif op == ">":
            mask = series > value
        else:
            mask = (series - value).abs() < 1e-9
        return self._df[mask].copy()

    # ── Write API ────────────────────────────────────────────────────────────
    def add(self, row: dict) -> None:
        """Append a new material row.  Raises ValueError if name already exists."""
        name = row.get("Material", "").strip()
        if not name:
            raise ValueError("Material name cannot be empty.")
        if name in self.names:
            raise ValueError(f"'{name}' already exists.")
        row["Added"] = datetime.now().isoformat(timespec="seconds")
        new_row = {c: row.get(c) for c in COLUMNS}
        self._df = pd.concat(
            [self._df, pd.DataFrame([new_row], columns=COLUMNS)],
            ignore_index=True,
        )
        self.save()

    def update(self, original_name: str, row: dict) -> None:
        """Replace the row whose Material == *original_name*."""
        mask = self._df["Material"] == original_name
        if not mask.any():
            raise ValueError(f"'{original_name}' not found.")
        new_name = row.get("Material", original_name).strip()
        if new_name != original_name and new_name in self.names:
            raise ValueError(f"'{new_name}' already exists.")
        for col in COLUMNS:
            if col != "Added" and col in row:
                self._df.loc[mask, col] = row[col]
        if new_name != original_name:
            self._df.loc[mask, "Material"] = new_name
        self.save()

    def delete(self, name: str) -> None:
        """Remove the material with the given name."""
        mask = self._df["Material"] == name
        if not mask.any():
            raise ValueError(f"'{name}' not found.")
        self._df = self._df[~mask].reset_index(drop=True)
        self.save()

    def export_csv(self, path: str) -> None:
        self._df.to_csv(path, index=False)

    def export_excel(self, path: str) -> None:
        self._save_df(self._df)
        import shutil
        shutil.copy2(self.path, path)
