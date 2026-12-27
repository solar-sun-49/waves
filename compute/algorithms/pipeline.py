from .runoff import calculate_runoff
from .feasibility import check_feasibility
from .sizing import recommend_structure
from .cost import estimate_cost
import math

def polygon_area_m2(roof_polygon: dict) -> float:
    if not roof_polygon or roof_polygon.get("type") != "Polygon":
        raise ValueError("roof_polygon must be a GeoJSON Polygon")

    coordinates = roof_polygon.get("coordinates", [])
    if not coordinates or len(coordinates[0]) < 4:
        raise ValueError("Rooftop polygon must contain at least 3 unique vertices")

    ring = coordinates[0]
    if ring[0] != ring[-1]:
        raise ValueError("Rooftop polygon is not closed")

    earth_radius = 6371008.8
    projected = []
    for longitude, latitude in ring:
        lon_rad = math.radians(float(longitude))
        lat_rad = math.radians(float(latitude))
        projected.append((
            lon_rad,
            math.log(math.tan(math.pi / 4 + lat_rad / 2))
        ))

    signed_area = 0.0
    for index in range(len(projected) - 1):
        x1, y1 = projected[index]
        x2, y2 = projected[index + 1]
        signed_area += x1 * y2 - x2 * y1

    area = abs(signed_area / 2) * earth_radius * earth_radius
    if area < 1:
        raise ValueError("Rooftop polygon is too small")
    return round(area, 1)


def run_pipeline(
    roof_area_m2: float,
    annual_rainfall_mm: float,
    roof_type: str,
    num_dwellers: int,
    water_source: str = "municipal",
    roof_polygon: dict = None,
    roof_area_source: str = "manual"
) -> dict:
    if roof_area_source == "draw":
        roof_area_m2 = polygon_area_m2(roof_polygon)
    elif roof_area_m2 is None or float(roof_area_m2) < 5:
        raise ValueError("roof_area_m2 must be at least 5")

    roof_area_m2 = round(float(roof_area_m2), 2)
    runoff_result = calculate_runoff(roof_area_m2,annual_rainfall_mm, roof_type)

    feasibility_result = check_feasibility(runoff_litres=runoff_result["runoff_litres"],num_dwellers=num_dwellers)

    sizing_result = recommend_structure(surplus_litres=feasibility_result["surplus_litres"],
    runoff_litres=runoff_result["runoff_litres"])

    cost_result = estimate_cost(
        structure_type=sizing_result["structure_type"],
        dimensions=sizing_result["dimensions"],
        runoff_litres=runoff_result["runoff_litres"],
        water_source=water_source
    )

    return{
        "input": {
            "roof_area_m2":       roof_area_m2,
            "annual_rainfall_mm": annual_rainfall_mm,
            "roof_type":          roof_type,
            "num_dwellers":       num_dwellers,
            "water_source":       water_source,
            "roof_area_source":   roof_area_source,
            "roof_polygon":       roof_polygon,
        },
        "runoff":      runoff_result,
        "feasibility": feasibility_result,
        "structure":   sizing_result,
        "cost":        cost_result,
    }

if __name__ == "__main__":
    import json

    result = run_pipeline(
        roof_area_m2       = 100,
        annual_rainfall_mm = 800,
        roof_type          = "rcc_paved",
        num_dwellers       = 4,
        water_source       = "municipal"
    )

    print(json.dumps(result, indent=2))