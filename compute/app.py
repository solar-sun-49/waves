from flask import Flask, request, jsonify
import math
from algorithms.pipeline import run_pipeline

app = Flask(__name__)

@app.route("/health")
def health():
    return {"status": "waves compute service running"}


@app.route("/compute", methods=["POST"])
def compute():
    data = request.get_json()
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    required_fields = ["roof_area_m2", "annual_rainfall_mm", "roof_type", "num_dwellers"]
    missing = [f for f in required_fields if f not in data]

    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    try:
        roof_area_m2 = float(data["roof_area_m2"])
        annual_rainfall_mm = float(data["annual_rainfall_mm"])
        num_dwellers = int(data["num_dwellers"])

        if not math.isfinite(roof_area_m2) or roof_area_m2 < 5:
            return jsonify({"error": "roof_area_m2 must be at least 5"}), 400
        if not math.isfinite(annual_rainfall_mm) or annual_rainfall_mm < 0:
            return jsonify({"error": "annual_rainfall_mm must be a non-negative number"}), 400
        if num_dwellers < 1:
            return jsonify({"error": "num_dwellers must be a positive integer"}), 400

        result = run_pipeline(
            roof_area_m2       = roof_area_m2,
            annual_rainfall_mm = annual_rainfall_mm,
            roof_type          = data["roof_type"],
            num_dwellers       = num_dwellers,
            water_source       = data.get("water_source", "municipal"),
            roof_polygon       = data.get("roof_polygon"),
            roof_area_source   = data.get("roof_area_source", "manual")
        )
        return jsonify(result)

    except (ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)