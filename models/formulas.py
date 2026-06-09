"""
models/formulas.py
==================
Engineering formula catalogue.

Each formula is a dataclass describing:
  - display name, equation string, variable definitions
  - a ``calculate`` callable that takes a dict of inputs → dict of outputs
  - input / output field specs for the GUI to render generically

Adding a new formula requires only adding one entry to FORMULA_CATALOGUE.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class VarSpec:
    """Describes one input or output variable."""
    key:         str          # internal key used in the data dict
    label:       str          # human-readable name
    unit:        str          # SI unit string
    description: str = ""


@dataclass
class Formula:
    """Complete specification of one engineering formula."""
    name:       str
    category:   str
    equation:   str                          # pretty-printed equation
    variables:  list[VarSpec]               # input specs
    outputs:    list[VarSpec]               # output specs
    calculate:  Callable[[dict], dict]       # inputs → outputs
    notes:      str = ""


# ══════════════════════════════════════════════════════════════════════════════
#  MECHANICS
# ══════════════════════════════════════════════════════════════════════════════
def _stress(inp: dict) -> dict:
    F, A = float(inp["F"]), float(inp["A"])
    if A <= 0:
        raise ValueError("Area must be > 0")
    return {"sigma": F / A}


def _strain(inp: dict) -> dict:
    dL, L0 = float(inp["dL"]), float(inp["L0"])
    if L0 <= 0:
        raise ValueError("Original length must be > 0")
    return {"epsilon": dL / L0}


def _hooke(inp: dict) -> dict:
    k, x = float(inp["k"]), float(inp["x"])
    return {"F": k * x}


def _bending_stress(inp: dict) -> dict:
    M, y, I = float(inp["M"]), float(inp["y"]), float(inp["I"])
    if I <= 0:
        raise ValueError("Moment of inertia must be > 0")
    return {"sigma_b": M * y / I}


def _safety_factor(inp: dict) -> dict:
    sigma_y, sigma_a = float(inp["sigma_y"]), float(inp["sigma_a"])
    if sigma_a <= 0:
        raise ValueError("Applied stress must be > 0")
    return {"SF": sigma_y / sigma_a}


# ══════════════════════════════════════════════════════════════════════════════
#  FLUID MECHANICS
# ══════════════════════════════════════════════════════════════════════════════
def _reynolds(inp: dict) -> dict:
    rho  = float(inp["rho"])
    V    = float(inp["V"])
    D    = float(inp["D"])
    mu   = float(inp["mu"])
    if mu <= 0:
        raise ValueError("Viscosity must be > 0")
    Re = rho * V * D / mu
    if Re < 2300:
        regime = "Laminar  (Re < 2 300)"
    elif Re < 4000:
        regime = "Transitional  (2 300 ≤ Re < 4 000)"
    else:
        regime = "Turbulent  (Re ≥ 4 000)"
    return {"Re": Re, "regime": regime}


def _bernoulli(inp: dict) -> dict:
    """Bernoulli: P1 + 0.5ρV1² + ρgh1 = P2 + 0.5ρV2² + ρgh2 → solve for P2."""
    rho = float(inp["rho"])
    P1  = float(inp["P1"])
    V1  = float(inp["V1"])
    h1  = float(inp["h1"])
    V2  = float(inp["V2"])
    h2  = float(inp["h2"])
    g   = 9.80665
    P2  = P1 + 0.5 * rho * (V1**2 - V2**2) + rho * g * (h1 - h2)
    return {"P2": P2}


# ══════════════════════════════════════════════════════════════════════════════
#  HEAT TRANSFER
# ══════════════════════════════════════════════════════════════════════════════
def _fourier(inp: dict) -> dict:
    k   = float(inp["k"])
    A   = float(inp["A"])
    dT  = float(inp["dT"])
    L   = float(inp["L"])
    if L <= 0:
        raise ValueError("Thickness must be > 0")
    return {"Q": k * A * dT / L}


def _thermal_resistance(inp: dict) -> dict:
    L  = float(inp["L"])
    k  = float(inp["k"])
    A  = float(inp["A"])
    if k <= 0 or A <= 0:
        raise ValueError("k and A must be > 0")
    return {"R_th": L / (k * A)}


# ══════════════════════════════════════════════════════════════════════════════
#  DYNAMICS
# ══════════════════════════════════════════════════════════════════════════════
def _kinetic_energy(inp: dict) -> dict:
    m, v = float(inp["m"]), float(inp["v"])
    return {"KE": 0.5 * m * v**2}


def _potential_energy(inp: dict) -> dict:
    m, h = float(inp["m"]), float(inp["h"])
    g = 9.80665
    return {"PE": m * g * h}


def _natural_frequency(inp: dict) -> dict:
    k, m = float(inp["k"]), float(inp["m"])
    if k <= 0 or m <= 0:
        raise ValueError("k and m must be > 0")
    omega_n = math.sqrt(k / m)
    f_n     = omega_n / (2 * math.pi)
    return {"omega_n": omega_n, "f_n": f_n}


# ══════════════════════════════════════════════════════════════════════════════
#  CATALOGUE
# ══════════════════════════════════════════════════════════════════════════════
FORMULA_CATALOGUE: list[Formula] = [

    # ── Mechanics ────────────────────────────────────────────────────────────
    Formula(
        name="Normal Stress",
        category="Mechanics",
        equation="σ = F / A",
        variables=[
            VarSpec("F", "Force",  "N",  "Applied axial force"),
            VarSpec("A", "Area",   "m²", "Cross-sectional area"),
        ],
        outputs=[VarSpec("sigma", "Stress σ", "Pa", "Normal stress")],
        calculate=_stress,
        notes="Positive = tension, negative = compression.",
    ),
    Formula(
        name="Strain",
        category="Mechanics",
        equation="ε = ΔL / L₀",
        variables=[
            VarSpec("dL", "Length change ΔL", "m",  "Deformation"),
            VarSpec("L0", "Original length L₀","m",  "Initial length"),
        ],
        outputs=[VarSpec("epsilon", "Strain ε", "—", "Dimensionless deformation")],
        calculate=_strain,
        notes="Strain is dimensionless. Multiply by 100 for % elongation.",
    ),
    Formula(
        name="Hooke's Law",
        category="Mechanics",
        equation="F = k · x",
        variables=[
            VarSpec("k", "Stiffness k", "N/m", "Spring / structural stiffness"),
            VarSpec("x", "Deflection x","m",   "Displacement"),
        ],
        outputs=[VarSpec("F", "Force F", "N", "Restoring force")],
        calculate=_hooke,
    ),
    Formula(
        name="Bending Stress",
        category="Mechanics",
        equation="σ_b = M · y / I",
        variables=[
            VarSpec("M", "Bending Moment M",    "N·m", "Applied bending moment"),
            VarSpec("y", "Distance from NA y",  "m",   "Distance to neutral axis"),
            VarSpec("I", "Second Moment I",     "m⁴",  "Area moment of inertia"),
        ],
        outputs=[VarSpec("sigma_b", "Bending stress σ_b", "Pa", "")],
        calculate=_bending_stress,
    ),
    Formula(
        name="Safety Factor",
        category="Mechanics",
        equation="SF = σ_yield / σ_applied",
        variables=[
            VarSpec("sigma_y", "Yield Strength σ_y",   "Pa", "Material yield stress"),
            VarSpec("sigma_a", "Applied Stress σ_app",  "Pa", "Working stress"),
        ],
        outputs=[VarSpec("SF", "Safety Factor SF", "—", "SF > 1 = safe")],
        calculate=_safety_factor,
        notes="Typical design targets: SF ≥ 1.5 (static), SF ≥ 2 (dynamic).",
    ),

    # ── Fluid Mechanics ───────────────────────────────────────────────────────
    Formula(
        name="Reynolds Number",
        category="Fluid Mechanics",
        equation="Re = ρ·V·D / μ",
        variables=[
            VarSpec("rho", "Density ρ",           "kg/m³", "Fluid density"),
            VarSpec("V",   "Velocity V",           "m/s",   "Flow velocity"),
            VarSpec("D",   "Diameter D",           "m",     "Hydraulic diameter"),
            VarSpec("mu",  "Dynamic Viscosity μ",  "Pa·s",  "Fluid viscosity"),
        ],
        outputs=[
            VarSpec("Re",     "Reynolds Number Re", "—",  ""),
            VarSpec("regime", "Flow Regime",        "",   "Laminar / Transitional / Turbulent"),
        ],
        calculate=_reynolds,
        notes="Re < 2 300 → Laminar | 2 300–4 000 → Transitional | > 4 000 → Turbulent",
    ),
    Formula(
        name="Bernoulli (P₂)",
        category="Fluid Mechanics",
        equation="P₂ = P₁ + ½ρ(V₁²−V₂²) + ρg(h₁−h₂)",
        variables=[
            VarSpec("rho", "Density ρ",   "kg/m³", "Fluid density"),
            VarSpec("P1",  "Pressure P₁", "Pa",    "Inlet pressure"),
            VarSpec("V1",  "Velocity V₁", "m/s",   "Inlet velocity"),
            VarSpec("h1",  "Height h₁",   "m",     "Inlet elevation"),
            VarSpec("V2",  "Velocity V₂", "m/s",   "Outlet velocity"),
            VarSpec("h2",  "Height h₂",   "m",     "Outlet elevation"),
        ],
        outputs=[VarSpec("P2", "Outlet Pressure P₂", "Pa", "")],
        calculate=_bernoulli,
        notes="Assumes steady, incompressible, inviscid flow.",
    ),

    # ── Heat Transfer ─────────────────────────────────────────────────────────
    Formula(
        name="Fourier Conduction",
        category="Heat Transfer",
        equation="Q = k·A·ΔT / L",
        variables=[
            VarSpec("k",  "Conductivity k",       "W/(m·K)", "Thermal conductivity"),
            VarSpec("A",  "Area A",                "m²",      "Cross-sectional area"),
            VarSpec("dT", "Temperature diff. ΔT", "K",       "Temperature difference"),
            VarSpec("L",  "Thickness L",           "m",       "Wall thickness"),
        ],
        outputs=[VarSpec("Q", "Heat Transfer Rate Q", "W", "")],
        calculate=_fourier,
    ),
    Formula(
        name="Thermal Resistance",
        category="Heat Transfer",
        equation="R_th = L / (k·A)",
        variables=[
            VarSpec("L", "Thickness L",    "m",       ""),
            VarSpec("k", "Conductivity k", "W/(m·K)", ""),
            VarSpec("A", "Area A",         "m²",      ""),
        ],
        outputs=[VarSpec("R_th", "Thermal Resistance R_th", "K/W", "")],
        calculate=_thermal_resistance,
    ),

    # ── Dynamics ─────────────────────────────────────────────────────────────
    Formula(
        name="Kinetic Energy",
        category="Dynamics",
        equation="KE = ½ m v²",
        variables=[
            VarSpec("m", "Mass m",     "kg",  ""),
            VarSpec("v", "Velocity v", "m/s", ""),
        ],
        outputs=[VarSpec("KE", "Kinetic Energy KE", "J", "")],
        calculate=_kinetic_energy,
    ),
    Formula(
        name="Potential Energy",
        category="Dynamics",
        equation="PE = m·g·h",
        variables=[
            VarSpec("m", "Mass m",   "kg", ""),
            VarSpec("h", "Height h", "m",  "Above reference plane"),
        ],
        outputs=[VarSpec("PE", "Potential Energy PE", "J", "Uses g = 9.80665 m/s²")],
        calculate=_potential_energy,
    ),
    Formula(
        name="Natural Frequency",
        category="Dynamics",
        equation="ωₙ = √(k/m)  |  fₙ = ωₙ / 2π",
        variables=[
            VarSpec("k", "Stiffness k", "N/m", "Structural stiffness"),
            VarSpec("m", "Mass m",      "kg",  ""),
        ],
        outputs=[
            VarSpec("omega_n", "Angular Freq. ωₙ", "rad/s", ""),
            VarSpec("f_n",     "Natural Freq. fₙ",  "Hz",    ""),
        ],
        calculate=_natural_frequency,
    ),
]

# Fast lookups
CATEGORIES: list[str] = sorted({f.category for f in FORMULA_CATALOGUE})
BY_CATEGORY: dict[str, list[Formula]] = {
    cat: [f for f in FORMULA_CATALOGUE if f.category == cat]
    for cat in CATEGORIES
}
