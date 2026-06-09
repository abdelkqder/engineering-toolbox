"""
utils/theme.py
==============
Central colour palette, font definitions, and shared widget helpers
used across every page of the Engineering Toolbox.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

# ── Appearance ─────────────────────────────────────────────────────────────
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ── Palette ────────────────────────────────────────────────────────────────
BLUE_DEEP   = "#1a3a5c"
BLUE_MID    = "#1e5799"
BLUE_LIGHT  = "#2a7ae4"
BLUE_PALE   = "#e8f0fb"
BLUE_BORDER = "#b8cff0"
BG          = "#f4f7fc"
WHITE       = "#ffffff"
TEXT_DARK   = "#0d1f33"
TEXT_MID    = "#3a5a7a"
TEXT_LIGHT  = "#7a9abf"
INPUT_BG    = "#f0f5ff"
ERROR_RED   = "#d32f2f"
GREEN_OK    = "#1b8a4e"
GREEN_PALE  = "#e8f5ee"
AMBER       = "#e67e22"
AMBER_PALE  = "#fef3e2"

# ── Font shortcuts ─────────────────────────────────────────────────────────
F_TITLE  = ("Georgia",    24, "bold")
F_HEADER = ("Helvetica",  14, "bold")
F_BODY   = ("Helvetica",  12)
F_SMALL  = ("Helvetica",  10)
F_BADGE  = ("Helvetica",  11, "bold")
F_MONO   = ("Courier",    12)


def apply_treeview_style() -> None:
    """Apply the shared blue treeview theme used on every page."""
    s = ttk.Style()
    s.theme_use("clam")
    s.configure(
        "Blue.Treeview",
        background=WHITE, fieldbackground=WHITE,
        rowheight=28, font=("Helvetica", 11), borderwidth=0,
    )
    s.configure(
        "Blue.Treeview.Heading",
        background=BLUE_MID, foreground=WHITE,
        font=("Helvetica", 11, "bold"), relief="flat",
    )
    s.map("Blue.Treeview", background=[("selected", BLUE_PALE)])


def make_card(parent: ctk.CTkFrame, **kw) -> ctk.CTkFrame:
    """Return a white rounded card frame."""
    return ctk.CTkFrame(parent, fg_color=WHITE, corner_radius=16, **kw)


def make_section_label(parent, text: str) -> ctk.CTkLabel:
    """Return a subtle section-header label."""
    return ctk.CTkLabel(
        parent, text=text,
        font=("Helvetica", 9, "bold"), text_color="#8ab0e8",
    )


def make_page_title(parent, text: str) -> ctk.CTkLabel:
    return ctk.CTkLabel(parent, text=text, font=F_TITLE, text_color=TEXT_DARK)


def make_btn(parent, text: str, command, **kw) -> ctk.CTkButton:
    """Primary action button in BLUE_MID."""
    defaults = dict(
        height=36, corner_radius=10,
        fg_color=BLUE_MID, hover_color=BLUE_LIGHT,
        text_color=WHITE, font=("Helvetica", 12, "bold"),
    )
    defaults.update(kw)
    return ctk.CTkButton(parent, text=text, command=command, **defaults)


def make_ghost_btn(parent, text: str, command, **kw) -> ctk.CTkButton:
    """Secondary ghost button (pale background)."""
    defaults = dict(
        height=34, corner_radius=8,
        fg_color=BLUE_PALE, hover_color=BLUE_BORDER,
        text_color=BLUE_MID, font=("Helvetica", 12),
    )
    defaults.update(kw)
    return ctk.CTkButton(parent, text=text, command=command, **defaults)
