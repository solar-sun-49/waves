from .runoff import calculate_runoff
from .feasibility import check_feasibility
from .sizing import recommend_structure
from .cost import estimate_cost

def run_pipeline(roof_area_m2: float, annual_rainfall_mm:float, roof_type : str,num_dwellers:int,water_source:str = "municipal") -> dict:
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