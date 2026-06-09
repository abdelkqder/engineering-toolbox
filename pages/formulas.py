"""
pages/formulas.py
=================
Engineering formula library page.

Renders formulas from models/formulas.py generically:
  • Sidebar list organised by category
  • Formula card with equation, variable definitions, input fields
  • Validated calculation with formatted result cards
  • Result mini-chart (bar chart via utils/charts.py)

Adding a new formula requires zero changes here — just add it to
models/formulas.py.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from models.formulas import FORMULA_CATALOGUE, BY_CATEGORY, CATEGORIES, Formula, VarSpec
from models.converters import fmt_number
from utils.theme import (
    BG, WHITE, BLUE_MID, BLUE_LIGHT, BLUE_PALE, BLUE_BORDER,
    INPUT_BG, TEXT_DARK, TEXT_MID, TEXT_LIGHT,
    GREEN_OK, GREEN_PALE, ERROR_RED, AMBER, AMBER_PALE,
    BLUE_DEEP,
    make_card, make_btn, make_ghost_btn,
)
from utils.charts import EmbeddedChart, draw_formula_result_bar


class FormulasPage(ctk.CTkFrame):
    """
    Three-column layout:
      Left   – category + formula list
      Centre – formula detail, inputs, calculate button
      Right  – result cards + mini chart
    """

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.app       = app
        self._chart:   EmbeddedChart | None = None
        self._inputs:  dict[str, tk.StringVar] = {}
        self._active:  Formula | None = None
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build()

    # ── Build ─────────────────────────────────────────────────────────────────
    def _build(self) -> None:
        root = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        root.grid(row=0, column=0, sticky="nsew")
        root.grid_columnconfigure(0, weight=0)
        root.grid_columnconfigure(1, weight=1)
        root.grid_columnconfigure(2, weight=0)
        root.grid_rowconfigure(0, weight=1)

        self._build_left(root)
        self._build_centre(root)
        self._build_right(root)

        # Load first formula by default
        if FORMULA_CATALOGUE:
            self._load_formula(FORMULA_CATALOGUE[0])

    def _build_left(self, parent) -> None:
        left = ctk.CTkFrame(parent, fg_color=WHITE, corner_radius=0, width=210)
        left.grid(row=0, column=0, sticky="nsew")
        left.grid_propagate(False)
        left.grid_rowconfigure(1, weight=1)
        left.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(left, text="Formulas",
                     font=("Georgia", 16, "bold"), text_color=TEXT_DARK
                     ).grid(row=0, column=0, sticky="w", padx=14, pady=(16, 10))

        scroll = ctk.CTkScrollableFrame(
            left, fg_color="transparent",
            scrollbar_button_color=BLUE_BORDER,
        )
        scroll.grid(row=1, column=0, sticky="nsew", padx=4, pady=(0, 8))

        self._formula_btns: dict[str, ctk.CTkButton] = {}
        for cat in CATEGORIES:
            # Category header
            ctk.CTkLabel(
                scroll, text=cat.upper(),
                font=("Helvetica", 9, "bold"), text_color=TEXT_LIGHT,
            ).pack(anchor="w", padx=10, pady=(10, 2))
            for formula in BY_CATEGORY[cat]:
                btn = ctk.CTkButton(
                    scroll, text=f"  {formula.name}",
                    anchor="w", height=32, corner_radius=8,
                    fg_color="transparent", hover_color=BLUE_PALE,
                    text_color=TEXT_DARK, font=("Helvetica", 11),
                    command=lambda f=formula: self._load_formula(f),
                )
                btn.pack(fill="x", padx=6, pady=1)
                self._formula_btns[formula.name] = btn

    def _build_centre(self, parent) -> None:
        self.centre_scroll = ctk.CTkScrollableFrame(
            parent, fg_color=BG, corner_radius=0,
            scrollbar_button_color=BLUE_MID,
            scrollbar_button_hover_color=BLUE_LIGHT,
        )
        self.centre_scroll.grid(row=0, column=1, sticky="nsew")
        self.centre_scroll.grid_columnconfigure(0, weight=1)

        # Placeholder widgets replaced dynamically in _load_formula
        self.centre_content = ctk.CTkFrame(
            self.centre_scroll, fg_color="transparent"
        )
        self.centre_content.grid(row=0, column=0, sticky="ew")
        self.centre_content.grid_columnconfigure(0, weight=1)

    def _build_right(self, parent) -> None:
        self.right = ctk.CTkFrame(parent, fg_color=WHITE, corner_radius=0, width=260)
        self.right.grid(row=0, column=2, sticky="nsew")
        self.right.grid_propagate(False)
        self.right.grid_rowconfigure(1, weight=1)
        self.right.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self.right, text="Results",
                     font=("Georgia", 16, "bold"), text_color=TEXT_DARK
                     ).grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        self.results_scroll = ctk.CTkScrollableFrame(
            self.right, fg_color="transparent",
            scrollbar_button_color=BLUE_BORDER,
        )
        self.results_scroll.grid(row=1, column=0, sticky="nsew", padx=4, pady=(0, 8))
        self.results_scroll.grid_columnconfigure(0, weight=1)

        self.result_placeholder = ctk.CTkLabel(
            self.results_scroll,
            text="Results will\nappear here",
            font=("Helvetica", 12), text_color=TEXT_LIGHT, justify="center",
        )
        self.result_placeholder.pack(expand=True, pady=40)

    # ── Formula loading ───────────────────────────────────────────────────────
    def _load_formula(self, formula: Formula) -> None:
        self._active = formula
        self._inputs = {}

        # Highlight sidebar button
        for name, btn in self._formula_btns.items():
            btn.configure(
                fg_color=BLUE_PALE if name == formula.name else "transparent",
                text_color=BLUE_MID if name == formula.name else TEXT_DARK,
            )

        # Rebuild centre content
        for w in self.centre_content.winfo_children():
            w.destroy()
        C = self.centre_content

        # Title + category badge
        hdr = ctk.CTkFrame(C, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=28, pady=(22, 4))
        hdr.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(hdr, text=formula.name,
                     font=("Georgia", 22, "bold"), text_color=TEXT_DARK
                     ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(hdr, text=f"  {formula.category}  ",
                     font=("Helvetica", 11), fg_color=BLUE_MID,
                     corner_radius=8, text_color=WHITE, padx=8,
                     ).grid(row=0, column=1, sticky="e")

        # Equation box
        eq_card = ctk.CTkFrame(C, fg_color=BLUE_DEEP, corner_radius=14)
        eq_card.grid(row=1, column=0, sticky="ew", padx=28, pady=(8, 4))
        ctk.CTkLabel(eq_card, text=formula.equation,
                     font=("Courier", 20, "bold"), text_color=WHITE,
                     ).pack(padx=24, pady=18)

        # Notes
        if formula.notes:
            ctk.CTkLabel(C, text=formula.notes,
                         font=("Helvetica", 11), text_color=TEXT_LIGHT,
                         wraplength=500, justify="left",
                         ).grid(row=2, column=0, sticky="w", padx=30, pady=(4, 8))

        # Variable definitions table
        var_card = make_card(C)
        var_card.grid(row=3, column=0, sticky="ew", padx=28, pady=(4, 8))
        var_card.grid_columnconfigure((0, 1, 2, 3), weight=1)
        for ci, h in enumerate(["Symbol", "Variable", "Unit", "Description"]):
            ctk.CTkLabel(var_card, text=h,
                         font=("Helvetica", 10, "bold"), text_color=TEXT_LIGHT
                         ).grid(row=0, column=ci, padx=10, pady=(12, 4))
        for ri, v in enumerate(formula.variables + formula.outputs):
            bg = BLUE_PALE if ri % 2 == 0 else WHITE
            for ci, txt in enumerate([v.key, v.label, v.unit, v.description]):
                ctk.CTkLabel(var_card, text=txt,
                             font=("Helvetica", 11),
                             text_color=BLUE_MID if ci == 0 else TEXT_DARK,
                             fg_color=bg,
                             ).grid(row=ri+1, column=ci, sticky="ew",
                                    padx=10, pady=4)

        # Input fields
        inp_card = make_card(C)
        inp_card.grid(row=4, column=0, sticky="ew", padx=28, pady=(4, 8))
        inp_card.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(inp_card, text="Inputs",
                     font=("Helvetica", 12, "bold"), text_color=TEXT_DARK
                     ).grid(row=0, column=0, columnspan=2, sticky="w",
                            padx=20, pady=(16, 8))

        for ri, var in enumerate(formula.variables):
            r, c = divmod(ri, 2)
            ctk.CTkLabel(
                inp_card,
                text=f"{var.label}  [{var.unit}]",
                font=("Helvetica", 11), text_color=TEXT_MID,
            ).grid(row=(r+1)*2-1, column=c, sticky="w", padx=20, pady=(6, 0))
            sv = tk.StringVar()
            self._inputs[var.key] = sv
            ctk.CTkEntry(
                inp_card, textvariable=sv,
                placeholder_text=var.key,
                height=38, corner_radius=10,
                border_color=BLUE_BORDER, fg_color=INPUT_BG,
                font=("Helvetica", 13), text_color=TEXT_DARK,
            ).grid(row=(r+1)*2, column=c, sticky="ew", padx=20, pady=(0, 4))

        # Error label
        self.form_err = tk.StringVar()
        ctk.CTkLabel(inp_card, textvariable=self.form_err,
                     font=("Helvetica", 11), text_color=ERROR_RED
                     ).grid(row=999, column=0, columnspan=2,
                            sticky="w", padx=20, pady=(4, 0))

        # Calculate button
        make_btn(
            inp_card, "⚙  Calculate", self._calculate,
            width=180, height=42,
        ).grid(row=1000, column=0, columnspan=2, pady=(8, 20))

        # Clear results panel
        for w in self.results_scroll.winfo_children():
            w.destroy()
        self.result_placeholder = ctk.CTkLabel(
            self.results_scroll,
            text="Fill in inputs\nthen click Calculate",
            font=("Helvetica", 12), text_color=TEXT_LIGHT, justify="center",
        )
        self.result_placeholder.pack(expand=True, pady=40)

        # Destroy old chart
        if self._chart is not None:
            self._chart.destroy()
            self._chart = None

    # ── Calculation ───────────────────────────────────────────────────────────
    def _calculate(self) -> None:
        if self._active is None:
            return
        self.form_err.set("")

        # Parse inputs
        inp: dict[str, float] = {}
        for var in self._active.variables:
            raw = self._inputs[var.key].get().strip()
            if not raw:
                self.form_err.set(f"⚠  Please enter a value for '{var.label}'.")
                return
            try:
                inp[var.key] = float(raw)
            except ValueError:
                self.form_err.set(f"⚠  '{var.label}' must be a number.")
                return

        # Run formula
        try:
            results = self._active.calculate(inp)
        except (ValueError, ZeroDivisionError) as e:
            self.form_err.set(f"⚠  {e}")
            return

        # Render result cards
        for w in self.results_scroll.winfo_children():
            w.destroy()

        numeric_results: list[tuple[str, float]] = []
        for out in self._active.outputs:
            val = results.get(out.key)
            card = ctk.CTkFrame(self.results_scroll,
                                fg_color=GREEN_PALE, corner_radius=14)
            card.pack(fill="x", padx=8, pady=6)
            ctk.CTkFrame(card, fg_color=GREEN_OK, height=4, corner_radius=0
                         ).pack(fill="x")
            if isinstance(val, float):
                disp = fmt_number(val)
                unit_str = f"  {out.unit}" if out.unit else ""
                ctk.CTkLabel(
                    card, text=f"{disp}{unit_str}",
                    font=("Helvetica", 20, "bold"), text_color=GREEN_OK,
                ).pack(padx=14, pady=(12, 2))
                numeric_results.append((f"{out.key} [{out.unit}]", val))
            else:
                # String output (e.g. flow regime)
                ctk.CTkLabel(
                    card, text=str(val),
                    font=("Helvetica", 14, "bold"), text_color=GREEN_OK,
                    wraplength=200,
                ).pack(padx=14, pady=(12, 2))
            ctk.CTkLabel(
                card, text=out.label,
                font=("Helvetica", 10), text_color=TEXT_LIGHT,
            ).pack(padx=14, pady=(0, 12))

        # Mini chart (only if we have ≥1 numeric result)
        if numeric_results:
            if self._chart is not None:
                self._chart.destroy()
            chart_frame = ctk.CTkFrame(
                self.results_scroll, fg_color=WHITE, corner_radius=10
            )
            chart_frame.pack(fill="x", padx=8, pady=(4, 8))
            self._chart = EmbeddedChart(chart_frame, figsize=(2.6, 2.0))
            self._chart.widget.pack(fill="both", expand=True)
            labels = [r[0] for r in numeric_results]
            values = [r[1] for r in numeric_results]
            draw_formula_result_bar(
                self._chart, labels, values,
                title=self._active.name,
            )
