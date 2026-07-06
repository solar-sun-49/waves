import numpy as np

#q = annual runoff volume
#c = runoff coefficient
#a = roof area in m2
#r = annual rainfall in mm

runoff_coefficients = {
    "rcc_paved" : 0.85,
    "tiled" : 0.80,
    "metal_sheet" : 0.90,
    "grass" : 0.15,
    "gravel" : 0.25
}

def calculate_runoff(roof_area_m2: float, annual_rainfall_mm: float, roof_type: str) -> dict:
    
    C = runoff_coefficients.get(roof_type, 0.8) #default is 0.8

    runoff_litres = C * roof_area_m2 * annual_rainfall_mm

    return {
        "roof_area_m2":        roof_area_m2,
        "annual_rainfall_mm":  annual_rainfall_mm,
        "roof_type":           roof_type,
        "runoff_coefficient":  C,
        "runoff_litres":       round(runoff_litres, 2),
        "runoff_cubic_metres": round(runoff_litres / 1000, 3),
    }

if __name__ == "__main__":
    result = calculate_runoff(
        roof_area_m2=100,
        annual_rainfall_mm=800,
        roof_type="rcc"
    )
    for key, value in result.items():
        print(f"{key:25} : {value}")