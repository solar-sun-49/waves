def recommend_structure(surplus_litres: float, runoff_litres: float) -> dict:

    # If surplus is negative, household demand exceeds runoff.
    # In that case we still build a recharge structure for the
    # full runoff — every drop going into the ground is valuable.
    recharge_volume_litres = runoff_litres if surplus_litres <= 0 else surplus_litres
    recharge_volume_m3     = recharge_volume_litres / 1000

    if recharge_volume_litres < 10_000:
        structure = "recharge_pit"
        # Typical pit: square base, depth 1.5–3m
        # V = L × W × D → assume L=W (square), D = 2.0m fixed
        depth  = 2.0
        side   = round((recharge_volume_m3 / depth) ** 0.5, 2)
        dims   = {"length_m": side, "width_m": side, "depth_m": depth}
        note   = "Fill with gravel/pebbles. Cover with perforated slab."

    elif recharge_volume_litres <= 100_000:
        structure = "recharge_trench"
        # Typical trench: width 0.6–1m, depth 1.5–2m, variable length
        width  = 1.0
        depth  = 1.5
        length = round(recharge_volume_m3 / (width * depth), 2)
        dims   = {"length_m": length, "width_m": width, "depth_m": depth}
        note   = "Fill with boulders at bottom, gravel in middle, coarse sand on top."

    else:
        structure = "recharge_shaft"
        # Shaft: circular, diameter 0.5–3m, depth 10–15m (bored into aquifer)
        import math
        diameter = 2.0
        radius   = diameter / 2
        depth    = round(recharge_volume_m3 / (math.pi * radius ** 2), 2)
        depth    = min(depth, 15.0)  # cap at 15m per CGWB norms
        dims     = {"diameter_m": diameter, "depth_m": depth}
        note     = "Requires professional boring. Fill with gravel pack around pipe."

    return {
        "recharge_volume_litres": round(recharge_volume_litres, 2),
        "recharge_volume_m3":     round(recharge_volume_m3, 3),
        "structure_type":         structure,
        "dimensions":             dims,
        "note":                   note,
    }