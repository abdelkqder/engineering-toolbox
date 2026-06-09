"""
pages/converter.py
==================
Unit converter page.  All conversion logic lives in models/converters.py;
this module is pure GUI.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from models.converters import CATEGORIES, CAT_INFO, convert, fmt_number
from utils.theme import (
    BG, WHITE, BLUE_MID, BLUE_LIGHT, BLUE_PALE, BLUE_BORDER,
    INPUT_BG, TEXT_DARK, TEXT_LIGHT, ERROR_RED, GREEN_OK,
    apply_treeview_style,
)


class ConverterPage(ctk.CTkFrame):
    """
    Two-column unit converter with:
    - swap button
    - live reference table showing all units for current value
    - category info banner
    """

    def __init__(self, parent: ctk.CTkFrame, app) -> None:
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.app = app
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build()

    def _build(self) -> None:
        self.scroll = ctk.CTkScrollableFrame(
            self, fg_color=BG, corner_radius=0,
            scrollbar_button_color=BLUE_MID,
            scrollbar_button_hover_color=BLUE_LIGHT,
        )
        self.scroll.grid(row=0, column=0, sticky="nsew")
        self.scroll.grid_columnconfigure(0, weight=1)
        S = self.scroll

        # ── Header ───────────────────────────────────────────────────────────
        hdr = ctk.CTkFrame(S, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=28, pady=(22, 4))
        hdr.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(hdr, text="Unit Converter",
                     font=("Georgia", 24, "bold"), text_color=TEXT_DARK
                     ).grid(row=0, column=0, sticky="w")
        self.cat_badge = ctk.CTkLabel(
            hdr, text="",
            font=("Helvetica", 12), fg_color=BLUE_MID,
            corner_radius=8, text_color=WHITE, padx=10,
        )
        self.cat_badge.grid(row=0, column=1, sticky="e")

        # ── Main conversion card ─────────────────────────────────────────────
        card = ctk.CTkFrame(S, fg_color=WHITE, corner_radius=16)
        card.grid(row=1, column=0, sticky="ew", padx=28, pady=(10, 6))
        card.grid_columnconfigure((0, 1), weight=1)

        # FROM column
        ctk.CTkLabel(card, text="From", font=("Helvetica", 11, "bold"),
                     text_color=TEXT_LIGHT
                     ).grid(row=0, column=0, sticky="w", padx=24, pady=(24, 4))
        self.from_var = tk.StringVar()
        ctk.CTkEntry(
            card, textvariable=self.from_var,
            placeholder_text="Enter value…",
            height=54, corner_radius=12,
            border_color=BLUE_BORDER, fg_color=INPUT_BG,
            font=("Helvetica", 22), text_color=TEXT_DARK,
        ).grid(row=1, column=0, sticky="ew", padx=(24, 8), pady=(0, 8))
        self.from_var.trace_add("write", lambda *_: self._convert())
        self.from_unit_var = tk.StringVar()
        self.from_cb = ctk.CTkOptionMenu(
            card, variable=self.from_unit_var, values=[],
            height=40, corner_radius=10,
            fg_color=INPUT_BG, text_color=TEXT_DARK,
            button_color=BLUE_BORDER, button_hover_color=BLUE_LIGHT,
            font=("Helvetica", 13),
            command=lambda _: self._convert(),
        )
        self.from_cb.grid(row=2, column=0, sticky="ew", padx=(24, 8), pady=(0, 16))

        # Swap button
        swap_row = ctk.CTkFrame(card, fg_color="transparent")
        swap_row.grid(row=3, column=0, columnspan=2, pady=4)
        ctk.CTkButton(
            swap_row, text="⇄", width=52, height=52,
            corner_radius=26, fg_color=BLUE_MID, hover_color=BLUE_LIGHT,
            font=("Helvetica", 22, "bold"), text_color=WHITE,
            command=self._swap,
        ).pack()

        # TO column
        ctk.CTkLabel(card, text="To", font=("Helvetica", 11, "bold"),
                     text_color=TEXT_LIGHT
                     ).grid(row=0, column=1, sticky="w", padx=24, pady=(24, 4))
        self.to_result_var = tk.StringVar(value="—")
        ctk.CTkEntry(
            card, textvariable=self.to_result_var, state="readonly",
            height=54, corner_radius=12,
            border_color=BLUE_BORDER, fg_color=BLUE_PALE,
            font=("Helvetica", 22, "bold"), text_color=BLUE_MID,
        ).grid(row=1, column=1, sticky="ew", padx=(8, 24), pady=(0, 8))
        self.to_unit_var = tk.StringVar()
        self.to_cb = ctk.CTkOptionMenu(
            card, variable=self.to_unit_var, values=[],
            height=40, corner_radius=10,
            fg_color=INPUT_BG, text_color=TEXT_DARK,
            button_color=BLUE_BORDER, button_hover_color=BLUE_LIGHT,
            font=("Helvetica", 13),
            command=lambda _: self._convert(),
        )
        self.to_cb.grid(row=2, column=1, sticky="ew", padx=(8, 24), pady=(0, 16))

        # Error label
        self.err_var = tk.StringVar()
        ctk.CTkLabel(card, textvariable=self.err_var,
                     font=("Helvetica", 11), text_color=ERROR_RED
                     ).grid(row=4, column=0, columnspan=2, sticky="w",
                            padx=24, pady=(0, 4))

        # Category info banner
        self.info_frame = ctk.CTkFrame(card, fg_color=BLUE_PALE, corner_radius=12)
        self.info_frame.grid(row=5, column=0, columnspan=2,
                             sticky="ew", padx=20, pady=(4, 20))
        self.info_frame.grid_columnconfigure(0, weight=1)
        self.info_desc = ctk.CTkLabel(
            self.info_frame, text="",
            font=("Helvetica", 13), text_color=TEXT_DARK,
            wraplength=700, justify="left", anchor="w",
        )
        self.info_desc.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 2))
        self.info_si = ctk.CTkLabel(
            self.info_frame, text="",
            font=("Helvetica", 12, "bold"), text_color=BLUE_MID, anchor="w",
        )
        self.info_si.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 12))

        # ── Reference table ──────────────────────────────────────────────────
        ref = ctk.CTkFrame(S, fg_color=WHITE, corner_radius=14)
        ref.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 28))
        ref.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(ref, text="All conversions for your value",
                     font=("Helvetica", 12, "bold"), text_color=TEXT_LIGHT
                     ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 6))
        apply_treeview_style()
        self.ref_tree = ttk.Treeview(
            ref, columns=("Unit", "Value"),
            show="headings", style="Blue.Treeview", height=6,
        )
        self.ref_tree.heading("Unit",  text="Unit")
        self.ref_tree.heading("Value", text="Converted Value")
        self.ref_tree.column("Unit",  width=160, anchor="center")
        self.ref_tree.column("Value", width=300, anchor="center")
        self.ref_tree.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 12))

        self.load_category(list(CATEGORIES.keys())[0])

    # ── Public API ───────────────────────────────────────────────────────────
    def load_category(self, cat: str) -> None:
        units = CATEGORIES[cat]["units"]
        self.from_unit_var.set(units[0])
        self.to_unit_var.set(units[1] if len(units) > 1 else units[0])
        self.from_cb.configure(values=units)
        self.to_cb.configure(values=units)
        self.cat_badge.configure(text=f"  {cat}  ")
        self.from_var.set("")
        self.to_result_var.set("—")
        self.err_var.set("")
        self._clear_ref()
        info = CAT_INFO.get(cat, ("", ""))
        self.info_desc.configure(text=info[0])
        self.info_si.configure(text=info[1])

    # ── Internal helpers ─────────────────────────────────────────────────────
    def _clear_ref(self) -> None:
        for i in self.ref_tree.get_children():
            self.ref_tree.delete(i)

    def _swap(self) -> None:
        f, t = self.from_unit_var.get(), self.to_unit_var.get()
        self.from_unit_var.set(t)
        self.to_unit_var.set(f)
        try:
            self.from_var.set(str(float(self.to_result_var.get())))
        except (ValueError, TypeError):
            pass
        self._convert()

    def _convert(self) -> None:
        self.err_var.set("")
        raw    = self.from_var.get().strip()
        from_u = self.from_unit_var.get()
        to_u   = self.to_unit_var.get()
        if not raw:
            self.to_result_var.set("—")
            self._clear_ref()
            return
        try:
            value = float(raw)
        except ValueError:
            self.err_var.set("⚠  Please enter a valid number.")
            return
        try:
            result = convert(value, from_u, to_u)
        except ValueError as e:
            self.err_var.set(str(e))
            return
        self.to_result_var.set(fmt_number(result))
        self._clear_ref()
        for i, u in enumerate(CATEGORIES[self.app.active_cat]["units"]):
            try:
                v = convert(value, from_u, u)
                self.ref_tree.insert(
                    "", "end", values=(u, fmt_number(v)),
                    tags=("pair" if i % 2 == 0 else "impair",),
                )
            except Exception:
                pass
        self.ref_tree.tag_configure("pair",   background=BLUE_PALE)
        self.ref_tree.tag_configure("impair", background=WHITE)
