"""Transparent stoichiometric batch model; units are SI unless named."""
from dataclasses import dataclass
from typing import Optional

TG_MW = 885.45       # triolein representative, g/mol
MEOH_MW = 32.041     # g/mol
FAME_MW = 296.49     # methyl oleate representative, g/mol
GLYCEROL_MW = 92.094 # g/mol
MEOH_DENSITY = 791.8 # kg/m3, approx at 20 C


@dataclass
class Inputs:
    feedstock: str = "Waste Cooking Oil"
    oil_amount: float = 500.0
    oil_unit: str = "mL"
    oil_density: float = 910.0
    ffa_pct: Optional[float] = None
    moisture_pct: Optional[float] = None
    methanol_ml: float = 120.0
    methanol_purity: float = 99.5
    catalyst: str = "NaOH"
    catalyst_g: float = 5.0
    catalyst_pct: float = 1.0
    temperature_c: float = 60.0
    time_min: float = 60.0
    molar_ratio: float = 6.0
    rpm: float = 600.0
    conversion_pct: Optional[float] = 90.0
    actual_biodiesel_ml: Optional[float] = None


def calculate(x: Inputs) -> dict:
    vals = [x.oil_amount, x.oil_density, x.methanol_ml, x.methanol_purity,
            x.catalyst_g, x.catalyst_pct, x.temperature_c, x.time_min, x.molar_ratio, x.rpm]
    if any(v is None for v in vals) or any(v < 0 for v in vals):
        raise ValueError("Required quantities and conditions must be non-negative numbers.")
    if x.oil_amount <= 0 or x.oil_density <= 0:
        raise ValueError("Oil quantity and density must be greater than zero.")
    if x.oil_unit not in ("mL", "kg"):
        raise ValueError("Oil unit must be mL or kg.")
    if not 0 <= x.methanol_purity <= 100:
        raise ValueError("Methanol purity must be between 0 and 100%.")
    for name, v in (("FFA", x.ffa_pct), ("moisture", x.moisture_pct), ("conversion", x.conversion_pct)):
        if v is not None and not 0 <= v <= 100:
            raise ValueError(f"{name} must be between 0 and 100%.")
    if x.actual_biodiesel_ml is not None and x.actual_biodiesel_ml < 0:
        raise ValueError("Actual biodiesel volume cannot be negative.")

    oil_kg = x.oil_amount if x.oil_unit == "kg" else x.oil_amount * x.oil_density / 1e6
    oil_g = oil_kg * 1000
    meoh_g = x.methanol_ml * MEOH_DENSITY / 1000 * (x.methanol_purity / 100)
    tg_mol = oil_g / TG_MW
    meoh_mol = meoh_g / MEOH_MW
    stoich_meoh_mol = 3 * tg_mol
    limiting = "Oil" if tg_mol <= meoh_mol / 3 else "Methanol"
    cap = min(1.0, meoh_mol / stoich_meoh_mol) if stoich_meoh_mol else 0.0
    theoretical_conversion = cap * 100
    theoretical_fame_g = tg_mol * cap * 3 * FAME_MW
    theoretical_fame_kg = theoretical_fame_g / 1000
    estimated = x.conversion_pct is not None
    conversion = min(x.conversion_pct / 100, cap) if estimated else None
    if estimated:
        consumed_tg_mol = tg_mol * conversion
        consumed_meoh_mol = 3 * consumed_tg_mol
        fame_g = consumed_tg_mol * 3 * FAME_MW
        glycerol_g = consumed_tg_mol * GLYCEROL_MW
        unreacted_oil_g = (tg_mol - consumed_tg_mol) * TG_MW
        residual_meoh_g = max(0.0, meoh_g - consumed_meoh_mol * MEOH_MW)
        input_basis = oil_g + meoh_g
        output_basis = fame_g + glycerol_g + unreacted_oil_g + residual_meoh_g
        closure = output_basis / input_basis * 100 if input_basis else 100.0
    else:
        fame_g = glycerol_g = unreacted_oil_g = residual_meoh_g = closure = None
    actual_yield = None
    if x.actual_biodiesel_ml is not None:
        actual_kg = x.actual_biodiesel_ml * 880 / 1e6  # only for an approximate mass yield
        actual_yield = actual_kg / oil_kg * 100
    return {
        "oil_mass_kg": oil_kg, "methanol_mass_kg": meoh_g/1000,
        "methanol_moles_mol": meoh_mol, "oil_moles_mol": tg_mol,
        "actual_molar_ratio": meoh_mol/tg_mol if tg_mol else 0,
        "target_molar_ratio": x.molar_ratio, "limiting_reactant": limiting,
        "theoretical_conversion_cap_pct": theoretical_conversion,
        "theoretical_biodiesel_kg": theoretical_fame_kg,
        "estimated_conversion_pct": conversion*100 if conversion is not None else None,
        "estimated_biodiesel_kg": fame_g/1000 if fame_g is not None else None,
        "estimated_glycerol_kg": glycerol_g/1000 if glycerol_g is not None else None,
        "unreacted_oil_kg": unreacted_oil_g/1000 if unreacted_oil_g is not None else None,
        "residual_methanol_kg": residual_meoh_g/1000 if residual_meoh_g is not None else None,
        "mass_balance_closure_pct": closure,
        "actual_yield_pct_oil_mass_approx": actual_yield,
        "actual_biodiesel_ml": x.actual_biodiesel_ml,
        "catalyst_mass_kg": x.catalyst_g/1000,
        "conditions": {"temperature_c": x.temperature_c, "time_min": x.time_min, "rpm": x.rpm,
                       "catalyst": x.catalyst, "catalyst_g": x.catalyst_g,
                       "methanol_to_oil_molar_ratio_input": x.molar_ratio},
        "model": "Triolein / methyl oleate stoichiometric batch model",
        "notes": ["Theoretical output is a stoichiometric ceiling subject to available methanol.",
                  "Estimated output is shown only when conversion is explicitly supplied.",
                  "Actual volume-to-mass yield uses 880 kg/m³ as an approximate FAME density; recovery and purity are unknown.",
                  "Catalyst, water, soaps, wash streams, equilibrium and separation losses are excluded from the reaction-only balance."]
    }
