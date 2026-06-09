"""
pages/dashboard.py
==================
Application landing page.

Shows:
  • Total materials in the database
  • Recently added materials
  • Quick-access buttons to every section
  • Application version info
"""
from __future__ import annotations

import tkinter as tk
import customtkinter as ctk

from utils.theme import (
    BG, WHITE, BLUE_MID, BLUE_LIGHT, BLUE_PALE, BLUE_DEEP,
    TEXT_DARK, TEXT_MID, TEXT_LIGHT, GREEN_OK, GREEN_PALE,
    AMBER, AMBER_PALE, BLUE_BORDER,
    make_card, make_page_title, make_btn,
)

APP_VERSION = "v3.0"


class DashboardPage(ctk.CTkFrame):
    """
    Home / landing page displayed when the application starts.
    Displays live statistics drawn from the shared MaterialDatabase instance.
    """

    def __init__(self, parent: ctk.CTkFrame, app) -> None:
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.app = app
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

        # ── Hero banner ──────────────────────────────────────────────────────
        hero = ctk.CTkFrame(scroll, fg_color=BLUE_DEEP, corner_radius=18)
        hero.grid(row=0, column=0, sticky="ew", padx=28, pady=(22, 16))
        hero.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            hero, text="⚙  Engineering Toolbox",
            font=("Georgia", 28, "bold"), text_color=WHITE,
        ).grid(row=0, column=0, sticky="w", padx=28, pady=(22, 4))
        ctk.CTkLabel(
            hero,
            text="Professional unit converter · Material database · Formula library",
            font=("Helvetica", 13), text_color="#9ec8ff",
        ).grid(row=1, column=0, sticky="w", padx=28, pady=(0, 4))
        ctk.CTkLabel(
            hero, text=APP_VERSION,
            font=("Helvetica", 11, "bold"), text_color="#6aa0dd",
        ).grid(row=2, column=0, sticky="w", padx=28, pady=(0, 22))

        # ── Stat cards row ───────────────────────────────────────────────────
        stats_row = ctk.CTkFrame(scroll, fg_color="transparent")
        stats_row.grid(row=1, column=0, sticky="ew", padx=28, pady=(0, 16))
        for i in range(3):
            stats_row.grid_columnconfigure(i, weight=1)

        db = self.app.material_db
        self._stat_card(stats_row, 0, "🗄", str(db.count),      "Materials in database",  BLUE_MID,  BLUE_PALE)
        self._stat_card(stats_row, 1, "📐", "29",               "Unit categories",         GREEN_OK,  GREEN_PALE)
        self._stat_card(stats_row, 2, "🧮", "12",               "Engineering formulas",    AMBER,     AMBER_PALE)

        # ── Quick access ─────────────────────────────────────────────────────
        ctk.CTkLabel(
            scroll, text="Quick Access",
            font=("Helvetica", 14, "bold"), text_color=TEXT_DARK,
        ).grid(row=2, column=0, sticky="w", padx=32, pady=(4, 8))

        qa = ctk.CTkFrame(scroll, fg_color="transparent")
        qa.grid(row=3, column=0, sticky="ew", padx=28, pady=(0, 16))
        for i in range(4):
            qa.grid_columnconfigure(i, weight=1)

        nav_items = [
            ("🔄", "Converter",   "Unit Converter",    "Convert between\n29 physical units"),
            ("🧲", "Materials",   "Material Database", "Browse & edit\nengineering materials"),
            ("⚖️",  "Comparison", "Compare Materials", "Side-by-side\nproperty comparison"),
            ("🧮", "Formulas",    "Formula Library",   "12 engineering\ncalculators"),
        ]
        for col, (icon, page, title, desc) in enumerate(nav_items):
            self._quick_card(qa, col, icon, page, title, desc)

        # ── Recently added ───────────────────────────────────────────────────
        ctk.CTkLabel(
            scroll, text="Recently Added Materials",
            font=("Helvetica", 14, "bold"), text_color=TEXT_DARK,
        ).grid(row=4, column=0, sticky="w", padx=32, pady=(4, 8))

        recent_card = make_card(scroll)
        recent_card.grid(row=5, column=0, sticky="ew", padx=28, pady=(0, 28))
        recent_card.grid_columnconfigure(0, weight=1)

        recent = db.recent(6)
        if recent:
            for i, name in enumerate(recent):
                bg = BLUE_PALE if i % 2 == 0 else WHITE
                row_f = ctk.CTkFrame(recent_card, fg_color=bg, corner_radius=8)
                row_f.grid(row=i, column=0, sticky="ew", padx=12, pady=2)
                row_f.grid_columnconfigure(1, weight=1)
                ctk.CTkLabel(row_f, text=f"  {i+1}.", font=("Helvetica", 12),
                             text_color=TEXT_LIGHT, width=30
                             ).grid(row=0, column=0, padx=(8, 0), pady=8)
                ctk.CTkLabel(row_f, text=name, font=("Helvetica", 12),
                             text_color=TEXT_DARK, anchor="w"
                             ).grid(row=0, column=1, sticky="w", padx=8, pady=8)
                ctk.CTkButton(
                    row_f, text="View →", width=70, height=26,
                    corner_radius=6, fg_color=BLUE_PALE,
                    hover_color=BLUE_BORDER, text_color=BLUE_MID,
                    font=("Helvetica", 11),
                    command=lambda n=name: self.app.open_material(n),
                ).grid(row=0, column=2, padx=12, pady=6)
        else:
            ctk.CTkLabel(recent_card, text="No materials yet.",
                         font=("Helvetica", 12), text_color=TEXT_LIGHT,
                         ).grid(row=0, column=0, padx=20, pady=20)

    # ── Helpers ──────────────────────────────────────────────────────────────
    @staticmethod
    def _stat_card(
        parent, col: int,
        icon: str, value: str, label: str,
        color: str, bg: str,
    ) -> None:
        card = ctk.CTkFrame(parent, fg_color=bg, corner_radius=14)
        card.grid(row=0, column=col, sticky="ew", padx=6, pady=4)
        card.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(card, text=icon, font=("Segoe UI Emoji", 28)
                     ).grid(row=0, column=0, pady=(18, 4))
        ctk.CTkLabel(card, text=value,
                     font=("Georgia", 30, "bold"), text_color=color
                     ).grid(row=1, column=0)
        ctk.CTkLabel(card, text=label,
                     font=("Helvetica", 10), text_color=TEXT_LIGHT
                     ).grid(row=2, column=0, pady=(2, 18))

    def _quick_card(
        self, parent, col: int,
        icon: str, page: str, title: str, desc: str,
    ) -> None:
        card = ctk.CTkFrame(parent, fg_color=WHITE, corner_radius=14,
                            cursor="hand2")
        card.grid(row=0, column=col, sticky="nsew", padx=6, pady=4)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(card, text=icon, font=("Segoe UI Emoji", 32)
                     ).grid(row=0, column=0, pady=(18, 6))
        ctk.CTkLabel(card, text=title,
                     font=("Helvetica", 12, "bold"), text_color=TEXT_DARK
                     ).grid(row=1, column=0)
        ctk.CTkLabel(card, text=desc,
                     font=("Helvetica", 10), text_color=TEXT_LIGHT,
                     justify="center"
                     ).grid(row=2, column=0, pady=(2, 4))
        ctk.CTkButton(
            card, text="Open", height=30, width=90,
            corner_radius=8, fg_color=BLUE_MID, hover_color=BLUE_LIGHT,
            text_color=WHITE, font=("Helvetica", 11, "bold"),
            command=lambda p=page: self.app.show_page(p),
        ).grid(row=3, column=0, pady=(4, 18))
