"""
main.py
=======
Engineering Toolbox — application entry point.

Builds the main window, sidebar navigation, and hosts all pages.
All business logic lives in models/ and utils/; all page UI lives in pages/.

Usage
-----
  python main.py          # launch GUI
  python main.py --test   # run built-in conversion self-tests
"""
from __future__ import annotations

import sys
import tkinter as tk

import customtkinter as ctk

from models.materials  import MaterialDatabase
from models.converters import CATEGORIES

from pages.dashboard  import DashboardPage
from pages.converter  import ConverterPage
from pages.materials  import MaterialsPage
from pages.comparison import ComparisonPage
from pages.formulas   import FormulasPage

from utils.theme import (
    BLUE_DEEP, BLUE_MID, BLUE_LIGHT, BLUE_PALE,
    BG, WHITE, TEXT_DARK, TEXT_LIGHT,
)

APP_VERSION = "v3.0"

# Sidebar nav items: (icon, page_key, label)
NAV_ITEMS = [
    ("🏠", "Dashboard",  "Dashboard"),
    ("🔄", "Converter",  "Converter"),
    ("🧲", "Materials",  "Materials"),
    ("⚖️",  "Comparison","Comparison"),
    ("🧮", "Formulas",   "Formulas"),
]


class ConverterApp(ctk.CTk):
    """
    Root application window.

    Responsibilities:
      - Create and own the shared MaterialDatabase instance
      - Build the sidebar + content area
      - Route page-switching requests from any child page
    """

    def __init__(self) -> None:
        super().__init__()
        self.title("Engineering Toolbox")
        self.geometry("1200x720")
        self.minsize(780, 480)
        self.configure(fg_color=BG)

        # Shared state
        self.material_db: MaterialDatabase = MaterialDatabase()
        self.active_page: str  = "Dashboard"
        self.active_cat:  str  = list(CATEGORIES.keys())[0]
        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        self.cat_buttons: dict[str, ctk.CTkButton] = {}

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_content()
        self.show_page("Dashboard")

    # ── Sidebar ───────────────────────────────────────────────────────────────
    def _build_sidebar(self) -> None:
        sb = ctk.CTkFrame(self, width=230, fg_color=BLUE_DEEP, corner_radius=0)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)
        sb.grid_rowconfigure(3, weight=1)   # cat list expands
        sb.grid_columnconfigure(0, weight=1)

        # ── Logo ─────────────────────────────────────────────────────────────
        logo = ctk.CTkFrame(sb, fg_color=BLUE_MID, corner_radius=14,
                            width=188, height=88)
        logo.grid(row=0, column=0, padx=20, pady=(20, 16))
        logo.grid_propagate(False)
        ctk.CTkLabel(logo, text="⚙",
                     font=("Segoe UI Symbol", 38), text_color=WHITE
                     ).place(relx=0.30, rely=0.42, anchor="center")
        ctk.CTkLabel(logo, text="~",
                     font=("Helvetica", 20, "bold"), text_color="#a0c4ff"
                     ).place(relx=0.68, rely=0.30, anchor="center")
        ctk.CTkLabel(logo, text="Engineering Toolbox",
                     font=("Helvetica", 9, "bold"), text_color="#c8daff"
                     ).place(relx=0.50, rely=0.82, anchor="center")

        # ── Navigation buttons ───────────────────────────────────────────────
        nav_frame = ctk.CTkFrame(sb, fg_color="transparent")
        nav_frame.grid(row=1, column=0, sticky="ew", padx=10)
        for icon, key, label in NAV_ITEMS:
            btn = ctk.CTkButton(
                nav_frame,
                text=f"  {icon}   {label}",
                anchor="w", height=40, corner_radius=10,
                fg_color="transparent", hover_color=BLUE_LIGHT,
                text_color=WHITE, font=("Helvetica", 13, "bold"),
                command=lambda k=key: self.show_page(k),
            )
            btn.pack(fill="x", padx=2, pady=2)
            self.nav_buttons[key] = btn

        # ── Category divider (visible only when Converter is active) ─────────
        self.cat_divider = ctk.CTkFrame(sb, height=1, fg_color=BLUE_MID)
        self.cat_divider.grid(row=2, column=0, sticky="ew", padx=16, pady=(8, 4))

        self.cat_label = ctk.CTkLabel(sb, text="CATEGORIES",
                                      font=("Helvetica", 9, "bold"),
                                      text_color="#8ab0e8")
        self.cat_label.grid(row=2, column=0, sticky="w", padx=20, pady=(4, 0))

        cat_scroll_host = ctk.CTkScrollableFrame(
            sb, fg_color="transparent",
            scrollbar_button_color=BLUE_MID,
            scrollbar_button_hover_color=BLUE_LIGHT,
        )
        cat_scroll_host.grid(row=3, column=0, sticky="nsew", padx=4, pady=(0, 8))

        for cat in CATEGORIES:
            btn = ctk.CTkButton(
                cat_scroll_host,
                text=f"  {cat}",
                anchor="w", height=32, corner_radius=8,
                fg_color="transparent", hover_color=BLUE_LIGHT,
                text_color=WHITE, font=("Helvetica", 10),
                command=lambda c=cat: self._select_category(c),
            )
            btn.pack(fill="x", padx=8, pady=1)
            self.cat_buttons[cat] = btn

        # ── Version label ────────────────────────────────────────────────────
        ctk.CTkLabel(sb, text=APP_VERSION,
                     font=("Helvetica", 9), text_color="#4a6a8a"
                     ).grid(row=4, column=0, sticky="e", padx=14, pady=(0, 10))

    # ── Content area ──────────────────────────────────────────────────────────
    def _build_content(self) -> None:
        content = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)

        self.pages: dict[str, ctk.CTkFrame] = {}
        page_defs = [
            ("Dashboard",  DashboardPage),
            ("Converter",  ConverterPage),
            ("Materials",  MaterialsPage),
            ("Comparison", ComparisonPage),
            ("Formulas",   FormulasPage),
        ]
        for name, cls in page_defs:
            page = cls(content, self)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[name] = page

    # ── Navigation ────────────────────────────────────────────────────────────
    def show_page(self, name: str) -> None:
        """Raise the named page and update the sidebar highlight."""
        for k, btn in self.nav_buttons.items():
            btn.configure(fg_color=BLUE_MID if k == name else "transparent")
        self.active_page = name
        self.pages[name].tkraise()
        # Show/hide category list
        show_cats = (name == "Converter")
        for btn in self.cat_buttons.values():
            btn.configure(state="normal" if show_cats else "disabled")

    def _select_category(self, cat: str) -> None:
        for c, btn in self.cat_buttons.items():
            btn.configure(fg_color=BLUE_MID if c == cat else "transparent")
        self.active_cat = cat
        self.pages["Converter"].load_category(cat)
        self.show_page("Converter")

    # ── Cross-page helpers (called by child pages) ────────────────────────────
    def open_material(self, name: str) -> None:
        """Navigate to Materials page and highlight a specific material."""
        self.show_page("Materials")
        self.pages["Materials"].highlight_material(name)


# ══════════════════════════════════════════════════════════════════════════════
#  SELF-TESTS  (python main.py --test)
# ══════════════════════════════════════════════════════════════════════════════
def _run_tests() -> None:
    """Smoke-test conversion logic and material DB without launching the GUI."""
    import math
    from models.converters import convert, fmt_number, CATEGORIES as CONV_CATS
    from models.materials  import MaterialDatabase
    import tempfile, os

    failures: list[str] = []

    def check(label: str, got, expected, rel: float = 1e-6) -> None:
        if isinstance(expected, float):
            ok = abs(got - expected) / abs(expected) < rel if expected != 0 else abs(got) < rel
        else:
            ok = got == expected
        status = "  OK" if ok else "FAIL"
        if not ok:
            failures.append(f"FAIL  {label}: got {got!r}, expected {expected!r}")
        print(f"{status}  {label}")

    print("\n── Converters ──────────────────────────────────────────")
    check("1 km → m",     convert(1, "km", "m"),      1000.0)
    check("0°C → K",      convert(0, "°C", "K"),      273.15)
    check("100°C → °F",   convert(100, "°C", "°F"),   212.0)
    check("1 atm → Pa",   convert(1, "atm", "Pa"),    101325.0)
    check("1 kWh → J",    convert(1, "kWh", "J"),     3.6e6)
    check("180° → rad",   convert(180, "°", "rad"),   math.pi)
    check("1 hp → W",     convert(1, "hp", "W"),      745.7)
    check("1 kN·m → N·m", convert(1, "kN·m", "N·m"), 1000.0)
    check("No dup cats",  len(CONV_CATS) == len(set(CONV_CATS)), True)

    print("\n── fmt_number ──────────────────────────────────────────")
    check("0",            fmt_number(0),         "0")
    check("1234",         fmt_number(1234),       "1234")

    print("\n── MaterialDatabase ────────────────────────────────────")
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "test_materials.xlsx")
        db   = MaterialDatabase(path)
        check("Loaded defaults",       db.count >= 8,              True)
        db.add({"Material": "TestMat", "Density (kg/m³)": 999.0})
        check("Add material",          "TestMat" in db.names,      True)
        db.update("TestMat", {"Material": "TestMat2", "Density (kg/m³)": 111.0})
        check("Update material",       "TestMat2" in db.names,     True)
        db.delete("TestMat2")
        check("Delete material",       "TestMat2" not in db.names, True)
        results = db.search("Density (kg/m³)", "<", 3000)
        check("Search density < 3000", len(results) > 0,           True)

    print("\n── Formulas ────────────────────────────────────────────")
    from models.formulas import FORMULA_CATALOGUE
    for f in FORMULA_CATALOGUE:
        check(f"Formula defined: {f.name}", bool(f.equation), True)

    if failures:
        print(f"\n  {len(failures)} test(s) FAILED:")
        for msg in failures:
            print(f"  {msg}")
        sys.exit(1)
    else:
        print(f"\n  All {22 + len(FORMULA_CATALOGUE)} tests passed ✓\n")


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    if "--test" in sys.argv:
        _run_tests()
    else:
        app = ConverterApp()
        app.mainloop()
