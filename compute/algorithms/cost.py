# Construction cost per m³ of structure volume (INR)
CONSTRUCTION_RATE = {
    "recharge_pit":   3000,
    "recharge_trench": 2500,
    "recharge_shaft":  8000,
}

# Water cost per 1000 litres (INR)
WATER_COST = {
    "municipal": 8,
    "tanker":    50,
}

def estimate_cost(structure_type: str, dimensions: dict, runoff_litres: float, water_source: str = "municipal") -> dict:
    """
    Estimate construction cost, annual savings, and payback period.

    Args:
        structure_type : from sizing.py — 'recharge_pit', 'recharge_trench', 'recharge_shaft'
        dimensions     : dict of dimensions from sizing.py
        runoff_litres  : total annual runoff from roof
        water_source   : 'municipal' or 'tanker'

    Returns:
        dict with cost breakdown and payback period
    """

    # ── 1. Structure volume ──────────────────────────────────
    if structure_type == "recharge_pit":
        volume_m3 = dimensions["length_m"] * dimensions["width_m"] * dimensions["depth_m"]

    elif structure_type == "recharge_trench":
        volume_m3 = dimensions["length_m"] * dimensions["width_m"] * dimensions["depth_m"]

    else:  # recharge_shaft
        import math
        radius    = dimensions["diameter_m"] / 2
        volume_m3 = math.pi * radius ** 2 * dimensions["depth_m"]

    # ── 2. Construction cost ─────────────────────────────────
    rate_per_m3       = CONSTRUCTION_RATE.get(structure_type, 3000)
    construction_cost = round(volume_m3 * rate_per_m3, 2)

    # Add 20% for labour, pipes, filter media, and miscellaneous
    miscellaneous     = round(construction_cost * 0.20, 2)
    total_cost        = round(construction_cost + miscellaneous, 2)

    # ── 3. Annual water savings ──────────────────────────────
    water_rate_per_1000L  = WATER_COST.get(water_source, 8)
    annual_savings        = round((runoff_litres / 1000) * water_rate_per_1000L, 2)

    # ── 4. Payback period ────────────────────────────────────
    if annual_savings > 0:
        payback_years = round(total_cost / annual_savings, 1)
    else:
        payback_years = None

    return {
        "structure_type":      structure_type,
        "structure_volume_m3": round(volume_m3, 3),
        "construction_cost":   construction_cost,
        "miscellaneous_20pct": miscellaneous,
        "total_cost_inr":      total_cost,
        "water_source":        water_source,
        "annual_savings_inr":  annual_savings,
        "payback_years":       payback_years,
    }


# ── quick test ──────────────────────────────────────────────
if __name__ == "__main__":
    # Using results from Step 3
    result = estimate_cost(
        structure_type = "recharge_trench",
        dimensions     = {"length_m": 45.33, "width_m": 1.0, "depth_m": 1.5},
        runoff_litres  = 68000.0,
        water_source   = "municipal"
    )
    for key, value in result.items():
        print(f"{key:25} : {value}")