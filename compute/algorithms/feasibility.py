daily_demand = 135

def check_feasibility(runoff_litres : float, num_dwellers:int) -> dict:
    annual_demand_litres = daily_demand * num_dwellers * 365

    surplus_litres = runoff_litres - annual_demand_litres

    coverage_percentage = (runoff_litres / annual_demand_litres) * 100

    if coverage_percentage >= 100:
        verdict = "fully_feasible"
        message = "Rainwater harvest can fully meet household demand"

    elif coverage_percentage >= 75:
        verdict = "partially_feasible"
        messsage = "Rainwater harvest can partially meet household demand"

    else:
        verdict = "low_feasibility"
        message = "Rainwater harvest is alone insufficient"

    return {
        "num_dwellers" : num_dwellers,
        "annual_demand_litres" : round(annual_demand_litres,2),
        "runoff_litres":          round(runoff_litres, 2),
        "surplus_litres":         round(surplus_litres, 2),
        "coverage_percent":       round(coverage_percentage, 2),
        "verdict":                verdict,
        "message":                message,
    }

if __name__ == "__main__":
    # Using the result from Step 1: 100m² RCC roof, 800mm rainfall
    runoff = 68000.0
    dwellers = 4

    result = check_feasibility(runoff, dwellers)
    for key, value in result.items():
        print(f"{key:25} : {value}")