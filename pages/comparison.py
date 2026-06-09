"""
pages/comparison.py
===================
Side-by-side material comparison page.

  • Dropdowns to pick Material A and Material B
  • Scrollable property table showing all common properties
  • Embedded grouped bar chart (matplotlib) comparing RADAR_COLS
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from models.materials import MaterialDatabase, COLUMNS, RADAR_COLS
from utils.theme import (
    BG, WHITE, BLUE_MID, BLUE_LIGHT, BLUE_PALE, BLUE_BORDER,
    INPUT_BG, TEXT_DARK, TEXT_MID, TEXT_LIGHT,
    GREEN_OK, GREEN_PALE, ERROR_RED, AMBER,
    apply_treeview_style, make_card, make_btn,
)
from utils.charts import EmbeddedChart, draw_comparison_bars


class ComparisonPage(ctk.CTkFrame):
    """
    Lets the user pick two materials and compares them via a table
    and a grouped bar chart.
    """

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.app = app
        self.db: MaterialDatabase = app.material_db
        self._chart: EmbeddedChart | None = None
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build()

    # ── Build ────────────────────────────────────────────────────────────────
    def _build(self) -> None:
        scroll = ctk.CTkScrollableFrame(
            self, fg_color=BG, corner_radius=0,
            scrollbar_button_color=BLUE_MID,
            scrollbar_button_hover_color=BLUE_LIGHT,
        )
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        # ── Header ───────────────────────────────────────────────────────────
        ctk.CTkLabel(scroll, text="Material Comparison",
                     font=("Georgia", 24, "bold"), text_color=TEXT_DARK
                     ).grid(row=0, column=0, sticky="w", padx=28, pady=(22, 4))
        ctk.CTkLabel(scroll, text="Select two materials to compare properties and view a chart.",
                     font=("Helvetica", 12), text_color=TEXT_LIGHT
                     ).grid(row=1, column=0, sticky="w", padx=28, pady=(0, 16))

        # ── Selector card ────────────────────────────────────────────────────
        sel = make_card(scroll)
        sel.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 12))
        sel.grid_columnconfigure((0, 1, 2), weight=1)

        names = self.db.names

        ctk.CTkLabel(sel, text="Material A",
                     font=("Helvetica", 12, "bold"), text_color=BLUE_MID
                     ).grid(row=0, column=0, padx=24, pady=(20, 4), sticky="w")
        self.mat_a_var = tk.StringVar(value=names[0] if names else "")
        self.cb_a = ctk.CTkOptionMenu(
            sel, variable=self.mat_a_var, values=names,
            height=38, corner_radius=10,
            fg_color=INPUT_BG, text_color=TEXT_DARK,
            button_color=BLUE_MID, button_hover_color=BLUE_LIGHT,
            font=("Helvetica", 12),
            command=lambda _: self._compare(),
        )
        self.cb_a.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 20))

        ctk.CTkLabel(sel, text="vs",
                     font=("Georgia", 22, "bold"), text_color=TEXT_LIGHT
                     ).grid(row=0, column=1, rowspan=2, padx=10)

        ctk.CTkLabel(sel, text="Material B",
                     font=("Helvetica", 12, "bold"), text_color=AMBER
                     ).grid(row=0, column=2, padx=24, pady=(20, 4), sticky="w")
        self.mat_b_var = tk.StringVar(value=names[1] if len(names) > 1 else names[0] if names else "")
        self.cb_b = ctk.CTkOptionMenu(
            sel, variable=self.mat_b_var, values=names,
            height=38, corner_radius=10,
            fg_color=INPUT_BG, text_color=TEXT_DARK,
            button_color=AMBER, button_hover_color="#d35400",
            font=("Helvetica", 12),
            command=lambda _: self._compare(),
        )
        self.cb_b.grid(row=1, column=2, sticky="ew", padx=24, pady=(0, 20))

        # ── Chart frame ──────────────────────────────────────────────────────
        self.chart_card = make_card(scroll)
        self.chart_card.grid(row=3, column=0, sticky="ew", padx=28, pady=(0, 12))
        self.chart_card.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self.chart_card, text="Property Chart",
                     font=("Helvetica", 12, "bold"), text_color=TEXT_LIGHT
                     ).grid(row=0, column=0, sticky="w", padx=20, pady=(14, 0))
        self.chart_host = ctk.CTkFrame(self.chart_card, fg_color=WHITE, corner_radius=0)
        self.chart_host.grid(row=1, column=0, sticky="ew", padx=12, pady=(4, 16))

        # ── Comparison table ─────────────────────────────────────────────────
        tbl_card = make_card(scroll)
        tbl_card.grid(row=4, column=0, sticky="ew", padx=28, pady=(0, 28))
        tbl_card.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(tbl_card, text="Full Property Table",
                     font=("Helvetica", 12, "bold"), text_color=TEXT_LIGHT
                     ).grid(row=0, column=0, sticky="w", padx=20, pady=(14, 4))
        apply_treeview_style()
        self.table = ttk.Treeview(
            tbl_card,
            columns=("Property", "A", "B", "Diff"),
            show="headings", style="Blue.Treeview", height=10,
        )
        for col, w, label in [
            ("Property", 220, "Property"),
            ("A",        160, "Material A"),
            ("B",        160, "Material B"),
            ("Diff",     120, "Δ (A − B)"),
        ]:
            self.table.heading(col, text=label)
            self.table.column(col, width=w, anchor="center")
        self.table.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 16))

        self._compare()

    # ── Logic ────────────────────────────────────────────────────────────────
    def _compare(self) -> None:
        name_a = self.mat_a_var.get()
        name_b = self.mat_b_var.get()
        row_a  = self.db.get(name_a)
        row_b  = self.db.get(name_b)

        # Update table
        for item in self.table.get_children():
            self.table.delete(item)

        props  = [c for c in COLUMNS if c not in ("Material", "Added")]
        for i, prop in enumerate(props):
            va = row_a[prop] if row_a is not None else None
            vb = row_b[prop] if row_b is not None else None
            sa = f"{va:g}" if isinstance(va, float) else (str(va) if va is not None else "—")
            sb = f"{vb:g}" if isinstance(vb, float) else (str(vb) if vb is not None else "—")
            if isinstance(va, float) and isinstance(vb, float):
                diff = va - vb
                sd   = f"{diff:+g}"
                tag  = "pos" if diff >= 0 else "neg"
            else:
                sd  = "—"
                tag = ""
            self.table.insert("", "end", values=(prop, sa, sb, sd),
                              tags=("even" if i % 2 == 0 else "odd", tag))

        self.table.tag_configure("even", background=BLUE_PALE)
        self.table.tag_configure("odd",  background=WHITE)
        self.table.tag_configure("pos",  foreground=GREEN_OK)
        self.table.tag_configure("neg",  foreground="#c62828")

        # Update chart
        if self._chart is not None:
            self._chart.destroy()
            self._chart = None

        chart_props = RADAR_COLS
        vals_a: list[float | None] = []
        vals_b: list[float | None] = []
        for c in chart_props:
            va = row_a[c] if row_a is not None else None
            vb = row_b[c] if row_b is not None else None
            vals_a.append(float(va) if isinstance(va, (int, float)) else None)
            vals_b.append(float(vb) if isinstance(vb, (int, float)) else None)

        self._chart = EmbeddedChart(self.chart_host, figsize=(8, 3.6))
        self._chart.widget.pack(fill="both", expand=True)
        draw_comparison_bars(
            self._chart, chart_props, vals_a, vals_b, name_a, name_b,
        )

    def refresh_materials(self) -> None:
        """Called by the app when the material list changes."""
        names = self.db.names
        self.cb_a.configure(values=names)
        self.cb_b.configure(values=names)
        self._compare()
