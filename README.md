# ⚙ Engineering Toolbox

> A professional desktop application for mechanical engineers — unit conversion, material database, property comparison, and engineering formula calculators. Built with Python and customtkinter.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square&logo=python)
![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-1e5799?style=flat-square)
![Pandas](https://img.shields.io/badge/Data-Pandas%20%2B%20OpenPyXL-green?style=flat-square&logo=pandas)
![Matplotlib](https://img.shields.io/badge/Charts-Matplotlib-orange?style=flat-square&logo=matplotlib)
![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Screenshots](#screenshots)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Roadmap](#roadmap)
- [License](#license)

---

## Overview

**Engineering Toolbox** is a standalone desktop application designed for mechanical engineers, engineering students, and technical professionals. It consolidates four essential daily tools into one clean, modern interface:

- **Unit conversion** across 28 physical quantity categories
- **Material database** backed by Excel, fully editable at runtime
- **Side-by-side material comparison** with live bar charts
- **Engineering formula calculators** for mechanics, fluid dynamics, heat transfer, and dynamics

The application was built iteratively from a single Jupyter notebook prototype, refactored into a modular multi-page architecture, and progressively upgraded with a real database layer, search engine, embedded charts, and export functionality — while maintaining a consistent, professional UI throughout.

---

## Features

### 🔄 Unit Converter
- 28 physical quantity categories including niche mechanical engineering units: moment of inertia, fracture toughness, damping coefficient, section modulus
- Live reference table showing all unit conversions simultaneously for the entered value
- Swap button, SI unit info banner, and scientific notation output with Unicode superscripts
- Temperature handled correctly through Celsius pivot (°C, K, °F, °R)

### 🧲 Material Database
- Excel-backed database (`materials.xlsx`) with 12 built-in engineering materials — auto-created on first launch
- Add, edit, and delete materials at runtime — all changes persist to disk immediately
- Live text search bar and numeric property filter (`Density < 3000`, `Yield Strength > 500`, etc.)
- Property cards display with colour-coded accent bars
- Export full database to CSV or Excel in one click

### ⚖️ Material Comparison
- Select any two materials from the database for side-by-side comparison
- Full property table with colour-coded delta column (Δ = A − B)
- Embedded grouped bar chart comparing Density, Young Modulus, Yield Strength, and Ultimate Strength
- Chart updates dynamically on material selection change

### 🧮 Engineering Formula Library
12 calculators across 4 categories, each with equation display, variable definitions table, validated inputs, formatted results, and a mini result chart:

| Category | Formulas |
|---|---|
| **Mechanics** | Normal Stress, Strain, Hooke's Law, Bending Stress, Safety Factor |
| **Fluid Mechanics** | Reynolds Number (with flow regime), Bernoulli Equation |
| **Heat Transfer** | Fourier Conduction, Thermal Resistance |
| **Dynamics** | Kinetic Energy, Potential Energy, Natural Frequency |

### 🏠 Dashboard
- Live material count, unit category count, formula count
- Recently added materials with quick-access links
- One-click navigation to every section of the app

---

## Installation

**Requirements:** Python 3.9 or higher

### Option A — Modular version (recommended)

```bash
git clone https://github.com/your-username/engineering-toolbox.git
cd engineering-toolbox
pip install -r requirements.txt
python main.py
```

### Option B — Single file (Jupyter / quick test)

```bash
pip install customtkinter pandas openpyxl matplotlib
```

Then paste `engineering_toolbox_single.py` into a Jupyter cell and run. The app launches as a separate desktop window.

### Dependencies

```
customtkinter >= 5.2.0
pandas        >= 2.0.0
openpyxl      >= 3.1.0
matplotlib    >= 3.7.0
```

---

## Usage

```bash
python main.py
```

On first launch, `materials.xlsx` is automatically created in the working directory with 12 default engineering materials. All subsequent edits are saved back to this file in real time.

**Converter** — Select a category from the sidebar, type a value, pick your units. The reference table updates live.

**Materials** — Browse the left panel list. Use the search bar or property filter to narrow results. Click any material to see its property cards. Use ＋ to add a new material.

**Comparison** — Pick Material A and Material B from the dropdowns. The table and chart update instantly.

**Formulas** — Pick a formula from the left panel. Fill in the input fields and click Calculate. Results appear in the right panel with a mini chart.

---

## Project Structure

```
engineering_toolbox/
│
├── main.py                    # App entry point, sidebar, page routing
│
├── pages/
│   ├── dashboard.py           # Landing page with live stats
│   ├── converter.py           # Unit converter UI
│   ├── materials.py           # Material CRUD + search/filter
│   ├── comparison.py          # Side-by-side comparison + bar chart
│   └── formulas.py            # Generic formula calculator renderer
│
├── models/
│   ├── converters.py          # 28 unit tables, convert(), fmt_number()
│   ├── materials.py           # MaterialDatabase class (Excel I/O)
│   └── formulas.py            # 12 formula definitions (pure data, no GUI)
│
├── utils/
│   ├── theme.py               # Colour palette, shared widget helpers
│   ├── charts.py              # Matplotlib embedded chart wrappers
│   └── export.py              # CSV and Excel export helpers
│
├── data/
│   └── materials.xlsx         # Auto-generated on first run
│
├── exports/                   # Default location for user exports
│
├── engineering_toolbox_single.py   # Full app in one file (Jupyter-friendly)
└── requirements.txt
```

The architecture separates data logic from GUI logic cleanly — `models/` and `utils/` contain zero GUI imports and are independently testable.

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI framework | [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) |
| Data layer | [Pandas](https://pandas.pydata.org/) + [OpenPyXL](https://openpyxl.readthedocs.io/) |
| Charts | [Matplotlib](https://matplotlib.org/) embedded via TkAgg backend |
| Language | Python 3.9+ |
| Packaging | Single `.py` or modular package |

---

## Roadmap

- [ ] PDF export for formula results (inputs + outputs + units + date)
- [ ] Radar chart for material comparison (multi-axis polygon)
- [ ] User-defined formula builder (add custom equations without editing code)
- [ ] Dark mode toggle
- [ ] Stress-strain curve plotter using material database properties
- [ ] Unit history / favourites

---

## Contributing

Pull requests are welcome. To add a new engineering formula, simply append a `Formula` entry to `models/formulas.py` — the UI renders it automatically with no additional changes required.

To add a new unit category, add the conversion table and a new entry to `CATEGORIES` in `models/converters.py`.

---

## License

MIT License — free to use, modify, and distribute.

---

## Author

Built by Abdelkader Ben Gara — mechanical engineering + Python.

If this helped you, consider giving it a ⭐ on GitHub.
