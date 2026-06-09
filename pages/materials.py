"""
pages/materials.py
==================
Material database page.

Features:
  • Live search bar + property filter (Feature 3)
  • Add / Edit / Delete materials (persisted to Excel)
  • Export to CSV or Excel
  • Powered by models/materials.py (no data logic in this file)
"""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk, filedialog

import customtkinter as ctk

from models.materials import MaterialDatabase, COLUMNS, RADAR_COLS
from utils.theme import (
    BG, WHITE, BLUE_MID, BLUE_LIGHT, BLUE_PALE, BLUE_BORDER,
    INPUT_BG, TEXT_DARK, TEXT_MID, TEXT_LIGHT, ERROR_RED,
    GREEN_OK, GREEN_PALE,
    apply_treeview_style, make_card, make_btn, make_ghost_btn,
)
from utils.export import export_csv, export_excel, default_export_path


# ══════════════════════════════════════════════════════════════════════════════
#  ADD / EDIT DIALOG
# ══════════════════════════════════════════════════════════════════════════════
class MaterialDialog(ctk.CTkToplevel):
    """
    Modal dialog for adding or editing a material.
    Renders one numeric entry per schema column (excluding Material and Added).
    """

    _FIELDS = [c for c in COLUMNS if c not in ("Material", "Added")]

    def __init__(
        self,
        parent,
        db: MaterialDatabase,
        existing_name: str | None = None,
        on_save=None,
    ) -> None:
        super().__init__(parent)
        self.db           = db
        self.on_save      = on_save
        self.edit_mode    = existing_name is not None
        self.orig_name    = existing_name
        existing          = db.get(existing_name) if existing_name else None

        title = f"Edit — {existing_name}" if self.edit_mode else "Add Material"
        self.title(title)
        self.geometry("480x560")
        self.resizable(False, False)
        self.configure(fg_color=BG)
        self.grab_set()
        self.lift()

        ctk.CTkLabel(self, text=title,
                     font=("Georgia", 18, "bold"), text_color=TEXT_DARK
                     ).pack(padx=28, pady=(22, 12), anchor="w")

        # Material name
        ctk.CTkLabel(self, text="Material Name *",
                     font=("Helvetica", 11, "bold"), text_color=TEXT_LIGHT
                     ).pack(padx=28, anchor="w")
        self.name_var = tk.StringVar(value=existing_name or "")
        ctk.CTkEntry(self, textvariable=self.name_var, height=38,
                     corner_radius=10, border_color=BLUE_BORDER,
                     fg_color=INPUT_BG, font=("Helvetica", 13),
                     text_color=TEXT_DARK,
                     ).pack(padx=28, fill="x", pady=(4, 10))

        # Numeric property fields
        self._vars: dict[str, tk.StringVar] = {}
        inner = ctk.CTkScrollableFrame(self, fg_color=BG, height=280)
        inner.pack(padx=20, fill="both", expand=True)
        inner.grid_columnconfigure((0, 1), weight=1)

        for i, col in enumerate(self._FIELDS):
            r, c = divmod(i, 2)
            inner.grid_rowconfigure(r, weight=0)
            ctk.CTkLabel(inner, text=col, font=("Helvetica", 10, "bold"),
                         text_color=TEXT_LIGHT, wraplength=180, anchor="w"
                         ).grid(row=r*2, column=c, sticky="w", padx=10, pady=(8, 0))
            v = tk.StringVar(value=str(existing[col]) if existing is not None and existing[col] is not None else "")
            self._vars[col] = v
            ctk.CTkEntry(inner, textvariable=v, height=34,
                         corner_radius=8, border_color=BLUE_BORDER,
                         fg_color=INPUT_BG, font=("Helvetica", 12),
                         text_color=TEXT_DARK,
                         ).grid(row=r*2+1, column=c, sticky="ew", padx=10)

        # Error label + buttons
        self.err_lbl = ctk.CTkLabel(self, text="", font=("Helvetica", 11),
                                    text_color=ERROR_RED)
        self.err_lbl.pack(padx=28, anchor="w", pady=(8, 0))

        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(padx=28, pady=(8, 20), fill="x")
        make_ghost_btn(btn_row, "Cancel", self.destroy, width=100
                       ).pack(side="left", padx=(0, 8))
        make_btn(btn_row, "💾  Save", self._save, width=150
                 ).pack(side="left")

    def _save(self) -> None:
        name = self.name_var.get().strip()
        if not name:
            self.err_lbl.configure(text="⚠  Name cannot be empty.")
            return

        row: dict = {"Material": name}
        for col, var in self._vars.items():
            raw = var.get().strip()
            if raw == "" or raw.lower() == "none":
                row[col] = None
            else:
                try:
                    row[col] = float(raw)
                except ValueError:
                    self.err_lbl.configure(text=f"⚠  '{col}' must be a number.")
                    return

        try:
            if self.edit_mode:
                self.db.update(self.orig_name, row)
            else:
                self.db.add(row)
        except ValueError as e:
            self.err_lbl.configure(text=f"⚠  {e}")
            return

        if self.on_save:
            self.on_save()
        self.destroy()


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN PAGE
# ══════════════════════════════════════════════════════════════════════════════
class MaterialsPage(ctk.CTkFrame):
    """
    Material database browser with search/filter, CRUD operations,
    property cards, and CSV/Excel export.
    """

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.app = app
        self.db: MaterialDatabase = app.material_db
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build()

    # ── Build ────────────────────────────────────────────────────────────────
    def _build(self) -> None:
        # Left panel (list) + Right panel (detail)
        outer = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        outer.grid(row=0, column=0, sticky="nsew")
        outer.grid_columnconfigure(0, weight=0)
        outer.grid_columnconfigure(1, weight=1)
        outer.grid_rowconfigure(0, weight=1)

        self._build_left(outer)
        self._build_right(outer)

    def _build_left(self, parent) -> None:
        left = ctk.CTkFrame(parent, fg_color=WHITE, corner_radius=0, width=260)
        left.grid(row=0, column=0, sticky="nsew")
        left.grid_propagate(False)
        left.grid_rowconfigure(3, weight=1)
        left.grid_columnconfigure(0, weight=1)

        # Title + add button
        hdr = ctk.CTkFrame(left, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=12, pady=(16, 8))
        hdr.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(hdr, text="Materials",
                     font=("Georgia", 18, "bold"), text_color=TEXT_DARK
                     ).grid(row=0, column=0, sticky="w")
        make_btn(hdr, "＋", self._add_material, width=36, height=36
                 ).grid(row=0, column=1)

        # Search bar
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_list())
        ctk.CTkEntry(
            left, textvariable=self.search_var,
            placeholder_text="🔍  Search…",
            height=34, corner_radius=8,
            border_color=BLUE_BORDER, fg_color=INPUT_BG,
            font=("Helvetica", 12), text_color=TEXT_DARK,
        ).grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 8))

        # Filter row
        filter_f = ctk.CTkFrame(left, fg_color="transparent")
        filter_f.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 6))
        filter_f.grid_columnconfigure(1, weight=1)

        numeric_cols = [c for c in COLUMNS if c not in ("Material", "Added")]
        self.filter_col_var = tk.StringVar(value=numeric_cols[0])
        ctk.CTkOptionMenu(
            filter_f, variable=self.filter_col_var,
            values=numeric_cols,
            width=130, height=30, corner_radius=8,
            fg_color=INPUT_BG, text_color=TEXT_DARK,
            button_color=BLUE_BORDER, button_hover_color=BLUE_LIGHT,
            font=("Helvetica", 10),
            command=lambda _: self._refresh_list(),
        ).grid(row=0, column=0, padx=(0, 4))

        self.filter_op_var = tk.StringVar(value="Any")
        ctk.CTkOptionMenu(
            filter_f, variable=self.filter_op_var,
            values=["Any", "<", ">", "="],
            width=55, height=30, corner_radius=8,
            fg_color=INPUT_BG, text_color=TEXT_DARK,
            button_color=BLUE_BORDER, button_hover_color=BLUE_LIGHT,
            font=("Helvetica", 11),
            command=lambda _: self._refresh_list(),
        ).grid(row=0, column=1, padx=(0, 4))

        self.filter_val_var = tk.StringVar()
        self.filter_val_var.trace_add("write", lambda *_: self._refresh_list())
        ctk.CTkEntry(
            filter_f, textvariable=self.filter_val_var,
            placeholder_text="Value",
            height=30, width=70, corner_radius=8,
            border_color=BLUE_BORDER, fg_color=INPUT_BG,
            font=("Helvetica", 11), text_color=TEXT_DARK,
        ).grid(row=0, column=2)

        # Material list
        apply_treeview_style()
        self.mat_list = ttk.Treeview(
            left, columns=("Name",), show="headings",
            style="Blue.Treeview", selectmode="browse",
        )
        self.mat_list.heading("Name", text="Material")
        self.mat_list.column("Name", anchor="w", width=220)
        self.mat_list.grid(row=3, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.mat_list.bind("<<TreeviewSelect>>", lambda _: self._on_select())

        sb = ttk.Scrollbar(left, orient="vertical", command=self.mat_list.yview)
        sb.grid(row=3, column=1, sticky="ns")
        self.mat_list.configure(yscrollcommand=sb.set)

        self._refresh_list()

    def _build_right(self, parent) -> None:
        right = ctk.CTkFrame(parent, fg_color=BG, corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        # Top toolbar
        toolbar = ctk.CTkFrame(right, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 8))
        toolbar.grid_columnconfigure(0, weight=1)

        self.detail_title = ctk.CTkLabel(
            toolbar, text="Select a material",
            font=("Georgia", 20, "bold"), text_color=TEXT_DARK,
        )
        self.detail_title.grid(row=0, column=0, sticky="w")

        btn_row = ctk.CTkFrame(toolbar, fg_color="transparent")
        btn_row.grid(row=0, column=1, sticky="e")
        self.edit_btn = make_ghost_btn(btn_row, "✏️  Edit", self._edit_material, width=100)
        self.edit_btn.pack(side="left", padx=(0, 6))
        self.del_btn  = ctk.CTkButton(
            btn_row, text="🗑  Delete", width=100, height=34,
            corner_radius=8, fg_color="#ffebee", hover_color="#ffcdd2",
            text_color="#c62828", font=("Helvetica", 12),
            command=self._delete_material,
        )
        self.del_btn.pack(side="left", padx=(0, 6))

        export_btn = ctk.CTkButton(
            btn_row, text="⬇  Export", width=100, height=34,
            corner_radius=8, fg_color=BLUE_PALE, hover_color=BLUE_BORDER,
            text_color=BLUE_MID, font=("Helvetica", 12),
            command=self._export_menu,
        )
        export_btn.pack(side="left")

        # Property cards scroll area
        self.detail_scroll = ctk.CTkScrollableFrame(
            right, fg_color=BG, corner_radius=0,
            scrollbar_button_color=BLUE_MID,
            scrollbar_button_hover_color=BLUE_LIGHT,
        )
        self.detail_scroll.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        self.detail_scroll.grid_columnconfigure(0, weight=1)

        self.cards_frame = ctk.CTkFrame(self.detail_scroll, fg_color="transparent")
        self.cards_frame.grid(row=0, column=0, sticky="ew", padx=16, pady=8)

        # Initial state
        self.selected_name: str | None = None
        self.edit_btn.configure(state="disabled")
        self.del_btn.configure(state="disabled")

    # ── List management ──────────────────────────────────────────────────────
    def _refresh_list(self) -> None:
        """Rebuild the left-panel list applying search + numeric filter."""
        df = self.db.df
        q  = self.search_var.get().strip().lower()
        if q:
            df = df[df["Material"].str.lower().str.contains(q, na=False)]

        op  = self.filter_op_var.get()
        col = self.filter_col_var.get()
        raw = self.filter_val_var.get().strip()
        if op != "Any" and raw:
            try:
                df = self.db.search(col, op, float(raw))
                # re-apply text search on filtered result
                if q:
                    df = df[df["Material"].str.lower().str.contains(q, na=False)]
            except Exception:
                pass

        for row in self.mat_list.get_children():
            self.mat_list.delete(row)
        for name in df["Material"].tolist():
            self.mat_list.insert("", "end", iid=name, values=(name,))

    def _on_select(self) -> None:
        sel = self.mat_list.selection()
        if not sel:
            return
        self.selected_name = sel[0]
        self._load_detail(self.selected_name)

    # ── Detail panel ─────────────────────────────────────────────────────────
    def _load_detail(self, name: str) -> None:
        for w in self.cards_frame.winfo_children():
            w.destroy()
        self.cards_frame.grid_columnconfigure((0, 1, 2), weight=1)

        row_data = self.db.get(name)
        if row_data is None:
            return

        self.detail_title.configure(text=name)
        self.edit_btn.configure(state="normal")
        self.del_btn.configure(state="normal")

        props = {c: row_data[c] for c in COLUMNS if c not in ("Material", "Added")}
        for i, (prop, val) in enumerate(props.items()):
            r, c = divmod(i, 3)
            card = ctk.CTkFrame(self.cards_frame, fg_color=WHITE, corner_radius=14)
            card.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")
            # colour accent bar
            ctk.CTkFrame(card, fg_color=BLUE_MID, corner_radius=0, height=4
                         ).pack(fill="x")
            display = f"{val:g}" if isinstance(val, float) else (str(val) if val is not None else "—")
            ctk.CTkLabel(card, text=display,
                         font=("Helvetica", 24, "bold"), text_color=BLUE_MID
                         ).pack(pady=(14, 2))
            ctk.CTkLabel(card, text=prop,
                         font=("Helvetica", 10), text_color=TEXT_LIGHT,
                         wraplength=160,
                         ).pack(pady=(0, 14))

    # ── CRUD ─────────────────────────────────────────────────────────────────
    def _add_material(self) -> None:
        MaterialDialog(self, self.db, on_save=self._after_save)

    def _edit_material(self) -> None:
        if not self.selected_name:
            return
        MaterialDialog(self, self.db, existing_name=self.selected_name,
                       on_save=self._after_save)

    def _delete_material(self) -> None:
        if not self.selected_name:
            return
        if not messagebox.askyesno(
            "Confirm Delete",
            f"Delete '{self.selected_name}'?\nThis cannot be undone.",
            parent=self,
        ):
            return
        try:
            self.db.delete(self.selected_name)
        except ValueError as e:
            messagebox.showerror("Error", str(e), parent=self)
            return
        self.selected_name = None
        self.detail_title.configure(text="Select a material")
        for w in self.cards_frame.winfo_children():
            w.destroy()
        self.edit_btn.configure(state="disabled")
        self.del_btn.configure(state="disabled")
        self._refresh_list()

    def _after_save(self) -> None:
        self._refresh_list()
        if self.selected_name:
            self._load_detail(self.selected_name)

    # ── Export ───────────────────────────────────────────────────────────────
    def _export_menu(self) -> None:
        """Show a small popup with CSV / Excel export options."""
        menu = ctk.CTkToplevel(self)
        menu.title("Export Materials")
        menu.geometry("280x160")
        menu.resizable(False, False)
        menu.configure(fg_color=BG)
        menu.grab_set()
        ctk.CTkLabel(menu, text="Export all materials to:",
                     font=("Helvetica", 13, "bold"), text_color=TEXT_DARK
                     ).pack(padx=20, pady=(18, 10))
        make_btn(menu, "📄  Export as CSV",
                 lambda: self._do_export("csv", menu), width=200
                 ).pack(pady=4)
        make_btn(menu, "📊  Export as Excel",
                 lambda: self._do_export("xlsx", menu), width=200
                 ).pack(pady=4)

    def _do_export(self, fmt: str, popup) -> None:
        popup.destroy()
        ext  = f".{fmt}"
        path = filedialog.asksaveasfilename(
            defaultextension=ext,
            filetypes=[(fmt.upper(), f"*{ext}")],
            initialfile=default_export_path("materials", ext),
        )
        if not path:
            return
        try:
            if fmt == "csv":
                export_csv(self.db.df, path)
            else:
                export_excel(self.db.df, path)
            messagebox.showinfo("Exported", f"Saved to:\n{path}", parent=self)
        except Exception as e:
            messagebox.showerror("Export Error", str(e), parent=self)

    # ── Public API (called by app when navigating to this page) ──────────────
    def highlight_material(self, name: str) -> None:
        """Select and display a specific material (called from dashboard)."""
        self._refresh_list()
        if name in self.db.names:
            self.mat_list.selection_set(name)
            self.mat_list.see(name)
            self._load_detail(name)
