"""
models/converters.py
====================
Pure-data module: conversion tables, category registry, and the
``convert()`` function.  No GUI imports — fully testable in isolation.
"""
from __future__ import annotations

import math

# ══════════════════════════════════════════════════════════════════════════════
#  SCIENTIFIC-NOTATION FORMATTER
# ══════════════════════════════════════════════════════════════════════════════
_SUP = str.maketrans("0123456789-+", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺")


def to_superscript(s: str) -> str:
    return s.translate(_SUP)


def fmt_number(v: float) -> str:
    """Return a human-readable string with Unicode scientific notation."""
    if v == 0:
        return "0"
    abs_v = abs(v)
    if 1e-3 <= abs_v < 1e7:
        return f"{v:g}"
    exp = int(math.floor(math.log10(abs_v)))
    mantissa = v / (10 ** exp)
    if abs(round(mantissa, 4) - round(mantissa)) < 1e-9:
        m_str = f"{mantissa:.0f}"
    elif abs(round(mantissa, 3) - round(mantissa, 4)) < 1e-9:
        m_str = f"{mantissa:.3g}"
    else:
        m_str = f"{mantissa:.4g}"
    exp_str = to_superscript(str(exp))
    return f"10{exp_str}" if m_str in ("1", "1.0") else f"{m_str} × 10{exp_str}"


# ══════════════════════════════════════════════════════════════════════════════
#  CONVERSION TABLES  (each maps unit → SI base value)
# ══════════════════════════════════════════════════════════════════════════════
LENGTH_TO_M:        dict[str, float] = {"mm":1e-3,"cm":1e-2,"m":1.0,"km":1e3,"in":0.0254,"ft":0.3048,"yd":0.9144,"mi":1609.344,"µm":1e-6,"nm":1e-9}
PRESSURE_TO_PA:     dict[str, float] = {"Pa":1.0,"kPa":1e3,"MPa":1e6,"GPa":1e9,"bar":1e5,"mbar":100.0,"psi":6894.757,"ksi":6894757.0,"atm":101325.0,"mmHg":133.322,"inHg":3386.39}
FORCE_TO_N:         dict[str, float] = {"N":1.0,"kN":1e3,"MN":1e6,"kgf":9.80665,"lbf":4.44822,"daN":10.0}
MASS_TO_KG:         dict[str, float] = {"kg":1.0,"g":1e-3,"mg":1e-6,"t":1e3,"lb":0.453592,"oz":0.0283495,"slug":14.5939}
SPEED_TO_MS:        dict[str, float] = {"m/s":1.0,"km/h":1/3.6,"mph":0.44704,"ft/s":0.3048,"knot":0.514444,"Mach":340.29}
AREA_TO_M2:         dict[str, float] = {"m²":1.0,"cm²":1e-4,"mm²":1e-6,"km²":1e6,"in²":6.4516e-4,"ft²":0.092903,"ha":1e4,"acre":4046.86}
VOLUME_TO_M3:       dict[str, float] = {"m³":1.0,"L":1e-3,"mL":1e-6,"cm³":1e-6,"mm³":1e-9,"ft³":0.0283168,"gal":3.78541e-3,"fl oz":2.95735e-5}
ENERGY_TO_J:        dict[str, float] = {"J":1.0,"kJ":1e3,"MJ":1e6,"cal":4.184,"kcal":4184.0,"Wh":3600.0,"kWh":3.6e6,"BTU":1055.06,"eV":1.60218e-19}
DENSITY_TO_KGM3:    dict[str, float] = {"kg/m³":1.0,"g/cm³":1000.0,"g/L":1.0,"kg/L":1000.0,"lb/ft³":16.0185,"lb/in³":27679.9,"slug/ft³":515.379}
MOI_AREA_TO_M4:     dict[str, float] = {"m⁴":1.0,"cm⁴":1e-8,"mm⁴":1e-12,"in⁴":4.16231e-7,"ft⁴":8.63097e-3}
MOI_MASS_TO_KGM2:   dict[str, float] = {"kg·m²":1.0,"g·cm²":1e-7,"lb·in²":2.92640e-4,"lb·ft²":0.042140,"slug·ft²":1.35582}
STIFFNESS_TO_NM:    dict[str, float] = {"N/m":1.0,"kN/m":1e3,"MN/m":1e6,"N/mm":1e3,"lbf/in":175.127,"lbf/ft":14.5939}
DAMPING_TO_NS_M:    dict[str, float] = {"N·s/m":1.0,"kN·s/m":1e3,"lbf·s/in":175.127,"lbf·s/ft":14.5939}
TORQUE_TO_NM:       dict[str, float] = {"N·m":1.0,"kN·m":1e3,"N·mm":1e-3,"kgf·m":9.80665,"lbf·ft":1.35582,"lbf·in":0.112985}
SECT_MOD_TO_M3:     dict[str, float] = {"m³":1.0,"cm³":1e-6,"mm³":1e-9,"in³":1.63871e-5,"ft³":0.0283168}
STRESS_INT_TO_SI:   dict[str, float] = {"MPa·√m":1.0,"ksi·√in":1.09885,"psi·√in":0.00109885}
FRAC_ENERGY_TO_JM2: dict[str, float] = {"J/m²":1.0,"N/m":1.0,"kJ/m²":1e3,"lbf/in":175.127,"BTU/ft²":11356.5}
ACCEL_TO_MS2:       dict[str, float] = {"m/s²":1.0,"cm/s²":1e-2,"mm/s²":1e-3,"ft/s²":0.3048,"g":9.80665,"Gal":0.01}
ANGLE_TO_RAD:       dict[str, float] = {"rad":1.0,"°":math.pi/180,"tr":2*math.pi,"grad":math.pi/200,"arcmin":math.pi/10800,"arcsec":math.pi/648000}
HEAT_FLUX_TO_SI:    dict[str, float] = {"W/m²":1.0,"kW/m²":1e3,"BTU/(h·ft²)":3.15459,"cal/(s·cm²)":41868.0}
THERM_COND_TO_SI:   dict[str, float] = {"W/(m·K)":1.0,"W/(cm·K)":100.0,"BTU/(h·ft·°F)":1.73073,"BTU·in/(h·ft²·°F)":0.14423,"cal/(s·cm·K)":418.68}
SPEC_HEAT_TO_SI:    dict[str, float] = {"J/(kg·K)":1.0,"kJ/(kg·K)":1e3,"cal/(g·K)":4184.0,"BTU/(lb·°F)":4186.8}
THERMAL_EXP_TO_K:   dict[str, float] = {"1/K":1.0,"1/°C":1.0,"µm/m·K":1e-6,"in/in·°F":1.8,"ppm/K":1e-6}
FREQ_TO_HZ:         dict[str, float] = {"Hz":1.0,"kHz":1e3,"MHz":1e6,"rpm":1/60,"rad/s":1/(2*math.pi),"tr/min":1/60}
POWER_TO_W:         dict[str, float] = {"W":1.0,"kW":1e3,"MW":1e6,"hp":745.7,"CV":735.499,"BTU/h":0.293071,"cal/s":4.184}
VISCOSITY_TO_PAS:   dict[str, float] = {"Pa·s":1.0,"mPa·s":1e-3,"cP":1e-3,"P":0.1,"lbf·s/ft²":47.8803,"lbm/(ft·s)":1.48816}
KIN_VISC_TO_M2S:    dict[str, float] = {"m²/s":1.0,"cm²/s":1e-4,"mm²/s":1e-6,"cSt":1e-6,"ft²/s":0.092903}
MASS_FLOW_TO_KGS:   dict[str, float] = {"kg/s":1.0,"kg/h":1/3600,"g/s":1e-3,"t/h":1/3.6,"lb/s":0.453592,"lb/h":1.25998e-4}

# ── Category descriptions (shown as info banner in the converter UI) ────────
CAT_INFO: dict[str, tuple[str, str]] = {
    "📏  Longueur":               ("Distance entre deux points dans l'espace.", "Unité SI : mètre (m)"),
    "🌡  Température":            ("Mesure de l'agitation thermique d'un système.", "Unité SI : kelvin (K)"),
    "⚡  Pression":               ("Force exercée par unité de surface.", "Unité SI : pascal (Pa = N/m²)"),
    "💪  Force":                  ("Action mécanique capable de déformer un corps.", "Unité SI : newton (N)"),
    "⚖️  Masse":                  ("Quantité de matière d'un corps.", "Unité SI : kilogramme (kg)"),
    "🚀  Vitesse":                ("Déplacement par unité de temps.", "Unité SI : mètre par seconde (m/s)"),
    "📐  Aire":                   ("Mesure d'une surface en deux dimensions.", "Unité SI : mètre carré (m²)"),
    "🧪  Volume":                 ("Espace occupé par un corps en trois dimensions.", "Unité SI : mètre cube (m³)"),
    "⚡  Énergie":                ("Capacité d'un système à produire un travail.", "Unité SI : joule (J)"),
    "🔩  Densité":                ("Masse par unité de volume.", "Unité SI : kg/m³"),
    "🔄  Moment Inertie Aire":    ("Résistance d'une section à la flexion.", "Unité SI : m⁴"),
    "⚙️  Moment Inertie Masse":   ("Résistance d'un corps à la rotation.", "Unité SI : kg·m²"),
    "🔧  Rigidité":               ("Force nécessaire pour un déplacement unitaire.", "Unité SI : N/m"),
    "〰️  Amortissement":          ("Résistance dissipative à une vitesse.", "Unité SI : N·s/m"),
    "🌀  Torque":                 ("Moment de force autour d'un axe.", "Unité SI : N·m"),
    "📊  Module de section":      ("Rapport moment quadratique / distance à l'axe.", "Unité SI : m³"),
    "💥  Intensité fracture":     ("Champ de contrainte en pointe de fissure.", "Unité SI : MPa·√m"),
    "🧱  Énergie de fracture":    ("Énergie pour propager une fissure.", "Unité SI : J/m²"),
    "🏃  Accélération":           ("Variation de vitesse par unité de temps.", "Unité SI : m/s²"),
    "📐  Angle":                  ("Mesure d'une rotation entre deux directions.", "Unité SI : radian (rad)"),
    "🔥  Flux thermique":         ("Puissance thermique par unité de surface.", "Unité SI : W/m²"),
    "🌡  Conductivité thermique": ("Capacité à conduire la chaleur.", "Unité SI : W/(m·K)"),
    "💧  Chaleur spécifique":     ("Énergie pour élever de 1 K la température.", "Unité SI : J/(kg·K)"),
    "📈  Dilatation thermique":   ("Déformation relative par degré de température.", "Unité SI : K⁻¹"),
    "〽️  Fréquence":              ("Nombre de cycles par unité de temps.", "Unité SI : hertz (Hz)"),
    "💨  Puissance":              ("Énergie produite par unité de temps.", "Unité SI : watt (W)"),
    "🌊  Viscosité dynamique":    ("Résistance d'un fluide à l'écoulement.", "Unité SI : Pa·s"),
    "〰  Viscosité cinématique":  ("Viscosité dynamique / densité.", "Unité SI : m²/s"),
    "🔁  Débit massique":         ("Masse de fluide par unité de temps.", "Unité SI : kg/s"),
}

# ── Category registry (unique keys guaranteed) ──────────────────────────────
CATEGORIES: dict[str, dict] = {
    "📏  Longueur":               {"units": list(LENGTH_TO_M.keys()),        "table": LENGTH_TO_M},
    "🌡  Température":            {"units": ["°C","K","°F","°R"],             "table": None},
    "⚡  Pression":               {"units": list(PRESSURE_TO_PA.keys()),     "table": PRESSURE_TO_PA},
    "💪  Force":                  {"units": list(FORCE_TO_N.keys()),         "table": FORCE_TO_N},
    "⚖️  Masse":                  {"units": list(MASS_TO_KG.keys()),         "table": MASS_TO_KG},
    "🚀  Vitesse":                {"units": list(SPEED_TO_MS.keys()),        "table": SPEED_TO_MS},
    "📐  Aire":                   {"units": list(AREA_TO_M2.keys()),         "table": AREA_TO_M2},
    "🧪  Volume":                 {"units": list(VOLUME_TO_M3.keys()),       "table": VOLUME_TO_M3},
    "⚡  Énergie":                {"units": list(ENERGY_TO_J.keys()),        "table": ENERGY_TO_J},
    "🔩  Densité":                {"units": list(DENSITY_TO_KGM3.keys()),    "table": DENSITY_TO_KGM3},
    "🔄  Moment Inertie Aire":    {"units": list(MOI_AREA_TO_M4.keys()),     "table": MOI_AREA_TO_M4},
    "⚙️  Moment Inertie Masse":   {"units": list(MOI_MASS_TO_KGM2.keys()),   "table": MOI_MASS_TO_KGM2},
    "🔧  Rigidité":               {"units": list(STIFFNESS_TO_NM.keys()),    "table": STIFFNESS_TO_NM},
    "〰️  Amortissement":          {"units": list(DAMPING_TO_NS_M.keys()),    "table": DAMPING_TO_NS_M},
    "🌀  Torque":                 {"units": list(TORQUE_TO_NM.keys()),       "table": TORQUE_TO_NM},
    "📊  Module de section":      {"units": list(SECT_MOD_TO_M3.keys()),     "table": SECT_MOD_TO_M3},
    "💥  Intensité fracture":     {"units": list(STRESS_INT_TO_SI.keys()),   "table": STRESS_INT_TO_SI},
    "🧱  Énergie de fracture":    {"units": list(FRAC_ENERGY_TO_JM2.keys()),"table": FRAC_ENERGY_TO_JM2},
    "🏃  Accélération":           {"units": list(ACCEL_TO_MS2.keys()),       "table": ACCEL_TO_MS2},
    "📐  Angle":                  {"units": list(ANGLE_TO_RAD.keys()),       "table": ANGLE_TO_RAD},
    "🔥  Flux thermique":         {"units": list(HEAT_FLUX_TO_SI.keys()),    "table": HEAT_FLUX_TO_SI},
    "🌡  Conductivité thermique": {"units": list(THERM_COND_TO_SI.keys()),   "table": THERM_COND_TO_SI},
    "💧  Chaleur spécifique":     {"units": list(SPEC_HEAT_TO_SI.keys()),    "table": SPEC_HEAT_TO_SI},
    "📈  Dilatation thermique":   {"units": list(THERMAL_EXP_TO_K.keys()),   "table": THERMAL_EXP_TO_K},
    "〽️  Fréquence":              {"units": list(FREQ_TO_HZ.keys()),         "table": FREQ_TO_HZ},
    "💨  Puissance":              {"units": list(POWER_TO_W.keys()),         "table": POWER_TO_W},
    "🌊  Viscosité dynamique":    {"units": list(VISCOSITY_TO_PAS.keys()),   "table": VISCOSITY_TO_PAS},
    "〰  Viscosité cinématique":  {"units": list(KIN_VISC_TO_M2S.keys()),   "table": KIN_VISC_TO_M2S},
    "🔁  Débit massique":         {"units": list(MASS_FLOW_TO_KGS.keys()),   "table": MASS_FLOW_TO_KGS},
}

assert len(CATEGORIES) == len(set(CATEGORIES)), "Duplicate category keys!"


# ══════════════════════════════════════════════════════════════════════════════
#  TEMPERATURE HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def _to_celsius(v: float, unit: str) -> float:
    if unit == "°C": return v
    if unit == "K":  return v - 273.15
    if unit == "°F": return (v - 32) / 1.8
    if unit == "°R": return (v - 491.67) / 1.8
    raise ValueError(f"Unknown temperature unit: {unit}")


def _from_celsius(c: float, unit: str) -> float:
    if unit == "°C": return c
    if unit == "K":  return c + 273.15
    if unit == "°F": return c * 1.8 + 32
    if unit == "°R": return (c + 273.15) * 1.8
    raise ValueError(f"Unknown temperature unit: {unit}")


# ══════════════════════════════════════════════════════════════════════════════
#  PUBLIC API
# ══════════════════════════════════════════════════════════════════════════════
def convert(value: float, from_u: str, to_u: str) -> float:
    """
    Convert *value* from *from_u* to *to_u*.

    Raises ValueError when the units belong to different physical categories
    or when a unit name is unknown.
    """
    cat = next(
        (d for d in CATEGORIES.values()
         if from_u in d["units"] and to_u in d["units"]),
        None,
    )
    if cat is None:
        raise ValueError("⚠  Impossible de convertir entre des types différents.")
    if cat["table"] is None:
        return _from_celsius(_to_celsius(value, from_u), to_u)
    t: dict[str, float] = cat["table"]
    return value * t[from_u] / t[to_u]
