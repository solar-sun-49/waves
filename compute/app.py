from flask import Flask, request, jsonify
from algorithms.pipeline import run_pipeline

app = Flask(__name__)

@app.route("/health")
def health():
    return {"status": "waves compute service running"}


@app.route("/compute", methods=["POST"])
def compute():
    data = request.get_json()

    # Basic validation 
    required_fields = ["roof_area_m2", "annual_rainfall_mm", "roof_type", "num_dwellers"]
    missing = [f for f in required_fields if f not in data]

    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    try:
        result = run_pipeline(
            roof_area_m2       = float(data["roof_area_m2"]),
            annual_rainfall_mm = float(data["annual_rainfall_mm"]),
            roof_type          = data["roof_type"],
            num_dwellers       = int(data["num_dwellers"]),
            water_source       = data.get("water_source", "municipal"),
            roof_polygon       = data.get("roof_polygon"),
            roof_area_source   = data.get("roof_area_source", "manual")
        )
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)