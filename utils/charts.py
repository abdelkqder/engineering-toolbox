"""
utils/charts.py
===============
Matplotlib helpers for embedding charts inside customtkinter frames.

Keeps all matplotlib boilerplate in one place so page code stays clean.
"""
from __future__ import annotations

from typing import Optional

import matplotlib
matplotlib.use("TkAgg")                          # must be set before pyplot import
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk

from utils.theme import BLUE_MID, BLUE_LIGHT, BG, WHITE, TEXT_DARK, TEXT_LIGHT, BLUE_PALE

# Matplotlib global style
plt.rcParams.update({
    "font.family":      "DejaVu Sans",
    "axes.spines.top":  False,
    "axes.spines.right":False,
    "axes.grid":        True,
    "grid.alpha":       0.3,
    "grid.color":       "#b8cff0",
    "figure.facecolor": WHITE,
    "axes.facecolor":   WHITE,
})

_PALETTE = ["#1e5799", "#2a7ae4", "#e67e22", "#1b8a4e", "#9b59b6"]


class EmbeddedChart:
    """
    Wraps a matplotlib Figure + FigureCanvasTkAgg so a page can embed,
    update, and destroy it cleanly.
    """

    def __init__(self, parent: tk.Widget, figsize: tuple[float, float] = (7, 3.8)) -> None:
        self.fig, self.ax = plt.subplots(figsize=figsize, tight_layout=True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=parent)
        self.widget = self.canvas.get_tk_widget()

    def clear(self) -> None:
        self.ax.cla()

    def draw(self) -> None:
        self.canvas.draw_idle()

    def destroy(self) -> None:
        plt.close(self.fig)
        self.widget.destroy()


def draw_comparison_bars(
    chart: EmbeddedChart,
    properties: list[str],
    values_a: list[float | None],
    values_b: list[float | None],
    label_a: str,
    label_b: str,
) -> None:
    """
    Draw a grouped horizontal bar chart comparing two materials.

    Parameters
    ----------
    properties : list of property names  (y-axis labels)
    values_a   : numeric values for material A (None → 0)
    values_b   : numeric values for material B (None → 0)
    label_a/b  : legend labels
    """
    chart.clear()
    ax = chart.ax

    n    = len(properties)
    y    = list(range(n))
    h    = 0.35
    va   = [v or 0.0 for v in values_a]
    vb   = [v or 0.0 for v in values_b]

    bars_a = ax.barh([i + h/2 for i in y], va, height=h,
                     color=BLUE_MID,  alpha=0.85, label=label_a)
    bars_b = ax.barh([i - h/2 for i in y], vb, height=h,
                     color="#e67e22", alpha=0.85, label=label_b)

    ax.set_yticks(y)
    ax.set_yticklabels(properties, fontsize=9)
    ax.set_xlabel("Value", fontsize=9)
    ax.legend(fontsize=9, loc="lower right")
    ax.set_title("Material Property Comparison", fontsize=11, fontweight="bold",
                 color=TEXT_DARK, pad=10)

    # Value annotations
    for bar in bars_a:
        w = bar.get_width()
        if w > 0:
            ax.text(w * 1.01, bar.get_y() + bar.get_height()/2,
                    f"{w:g}", va="center", ha="left", fontsize=7, color=BLUE_MID)
    for bar in bars_b:
        w = bar.get_width()
        if w > 0:
            ax.text(w * 1.01, bar.get_y() + bar.get_height()/2,
                    f"{w:g}", va="center", ha="left", fontsize=7, color="#e67e22")

    chart.draw()


def draw_formula_result_bar(
    chart: EmbeddedChart,
    labels: list[str],
    values: list[float],
    title: str = "Calculation Results",
) -> None:
    """Simple vertical bar chart for formula results."""
    chart.clear()
    ax = chart.ax
    x  = list(range(len(labels)))
    ax.bar(x, values, color=[_PALETTE[i % len(_PALETTE)] for i in x], alpha=0.85, width=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_title(title, fontsize=10, fontweight="bold", color=TEXT_DARK)
    chart.draw()
