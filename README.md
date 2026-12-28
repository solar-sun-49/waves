# WAVES — Water Assessment & Recharge Viability Estimation System

A full-stack web application for rooftop rainwater harvesting feasibility assessment, developed for the Smart India Hackathon in alignment with the Central Ground Water Board (CGWB)'s national groundwater conservation initiative.

---

## Problem Statement

Groundwater depletion currently affects over 600 million Indians. While the CGWB has published extensive guidelines for rooftop rainwater harvesting (RTRWH) and artificial recharge, no centralized, user-friendly digital platform exists for individuals to accurately assess their property's harvesting potential.

WAVES bridges this critical gap. By inputting the roof area, geographic location, and household size, users receive a comprehensive feasibility report tailored to their exact coordinates. This report includes customized recharge structure dimensions, financial cost-benefit analyses, and localized groundwater data.

---

## Key Features

* **Interactive Map Picker:** Click-to-pin geolocation across India utilizing Leaflet.js and OpenStreetMap.
* **Rooftop Shape Drawing:** Draw the rooftop polygon directly on the map, with automatic square-metre area calculation and server-side validation.
* **Live Rainfall Data:** Automated retrieval of historical annual rainfall data via the Open-Meteo API based on exact geographic coordinates.
* **Spatial Groundwater Data:** Spatial querying of the nearest CGWB monitoring well from a PostGIS database containing over 2,700 nationwide monitoring stations.
* **Engineering Recommendations:** Automated sizing and dimension calculations for recharge pits, trenches, or shafts adhering strictly to CGWB engineering norms.
* **Cost-Benefit Analysis:** Accurate financial modeling, including projected capital expenditure (CapEx), annual utility savings, and return on investment (ROI) payback periods.
* **Water Impact Lens:** Animated report metrics that translate annual runoff into litres captured, 200-litre drums, household-days covered, and annual demand coverage.
* **Scenario Memory:** Save up to five assessments locally and compare runoff and coverage changes between the latest two scenarios.
* **Privacy-safe Sharing:** Copy a concise assessment summary while omitting names and location coordinates.
* **Rainfall Resilience & Next Action:** Compare dry, normal, and wet-year runoff sensitivity and receive a personalized implementation checklist.
* **Multilingual Interface:** Native accessibility with full support for both English and Hindi.
* **Formal Reporting:** Automated generation and browser download of official feasibility PDF documents.

---

## System Architecture

```text
Browser (HTML + Tailwind + Leaflet)
        │
        │  POST /api/estimate
        ▼
Express.js Backend (Node.js)          ← port 3000
        │
        ├── Open-Meteo API            ← live rainfall fetch
        ├── PostgreSQL + PostGIS      ← nearest well spatial query
        │
        │  POST /compute
        ▼
Flask Compute Service (Python)        ← port 5001
        │
        ├── runoff.py                 ← Q = C × A × R
        ├── feasibility.py            ← demand vs supply
        ├── sizing.py                 ← structure dimensions
        └── cost.py                   ← cost-benefit analysis

```

---

## Technology Stack

| Layer | Technology |
| --- | --- |
| **Frontend** | HTML5, Tailwind CSS, Vanilla JavaScript, Leaflet.js |
| **Backend** | Node.js, Express.js |
| **Compute Engine** | Python 3, Flask, NumPy, Pandas |
| **Database** | PostgreSQL 16 + PostGIS 3.4 |
| **Rainfall API** | Open-Meteo Historical Weather API |
| **Groundwater Data** | CGWB Dataset (2,759 monitoring wells, 2000–2022) |
| **DevOps & Deployment** | Docker, Docker Compose |

---

## Getting Started

### Prerequisites

* **Docker Desktop** (Required)
* **Git**

### Installation & Setup

1. **Clone the repository:**
```bash
git clone https://github.com/YOUR_USERNAME/waves.git
cd waves

```


2. **Start system services:**
```bash
docker compose up --build

```


This command initiates and connects the three core microservices:
* `waves-compute` (Flask, port 5001)
* `waves-backend` (Express, port 3000)
* `waves-postgres` (PostgreSQL + PostGIS, port 5432)


3. **Load spatial groundwater data (Initial setup only):**
* Navigate to `[figshare.com/articles/dataset/29293877](https://figshare.com/articles/dataset/29293877)`
* Download the file `CGWB_India_filtered_GWLs_ref_sy_2000_2022.csv`
* Place the downloaded dataset into `database/raw/`
* Execute the initialization scripts:
```bash
python3 database/prepare_gwl.py
python3 database/load_gwl.py

```




4. **Launch the application:**
Open `frontend/index.html` in your web browser. Grant browser location permissions when prompted or manually pin your target coordinates on the interactive map.

---

## API Reference

### `POST /api/estimate`

Generates a full technical and financial feasibility report for a specified location.

**Request Payload:**

```json
{
  "latitude": 18.5204,
  "longitude": 73.8567,
  "roof_area_m2": 100,
  "roof_type": "rcc_paved",
  "num_dwellers": 4,
  "water_source": "municipal",
  "roof_area_source": "manual"
}

```

* **Supported Roof Types:** `rcc_paved`, `tiled`, `metal_sheet`, `grass`, `gravel`
* **Supported Water Sources:** `municipal`, `tanker`
* **Rooftop Drawing Payload:** Set `roof_area_source` to `draw` and provide a closed GeoJSON `Polygon` in `roof_polygon`. The compute service recalculates the area from the polygon.

**Response Payload:**

```json
{
  "rainfall_source": { "annual_rainfall_mm": 1241.9, "year": 2025 },
  "groundwater":     { "aquifer_type": "Unconfined", "gwl_depth_mbgl": 2.7, "distance_km": "2.35" },
  "runoff":          { "runoff_litres": 99352, "runoff_cubic_metres": 99.352 },
  "feasibility":     { "verdict": "low_feasibility", "coverage_percent": 50.41 },
  "structure":       { "structure_type": "recharge_trench", "dimensions": { "length_m": 66.23 } },
  "cost":            { "total_cost_inr": 298035, "payback_years": 375 }
}

```

### Additional Endpoints

* `GET /api/rainfall?lat=&lon=` — Returns historical annual rainfall metrics for targeted geographic coordinates.
* `GET /api/groundwater?lat=&lon=` — Returns spatial and hydrological data for the nearest CGWB groundwater well.
* `GET /health` — Diagnostics and health check endpoint for backend and compute microservices.

---

## Project Structure

```text
waves/
├── frontend/
│   └── index.html              # Single-page client interface
│
├── backend/
│   ├── server.js               # Express application entry point
│   ├── services/
│   │   ├── rainfall.js         # Open-Meteo API integration
│   │   └── groundwater.js      # PostGIS spatial query logic
│   ├── Dockerfile
│   └── package.json
│
├── compute/
│   ├── app.py                  # Flask computation API wrapper
│   ├── algorithms/
│   │   ├── pipeline.py         # Primary orchestration pipeline
│   │   ├── runoff.py           # Hydrological runoff yield modeling
│   │   ├── feasibility.py      # Demand vs. supply deficit analysis
│   │   ├── sizing.py           # Recharge structure dimensioning
│   │   └── cost.py             # Financial modeling & ROI calculations
│   ├── Dockerfile
│   └── requirements.txt
│
├── database/
│   ├── init.sql                # PostGIS schema definitions
│   ├── prepare_gwl.py          # Preprocessing script for raw CSVs
│   ├── load_gwl.py             # Database ingestion pipeline
│   └── raw/                    # Local storage for CGWB datasets
│
└── docker-compose.yml

```

---

## Algorithm & Engineering Standards

WAVES implements established Central Ground Water Board (CGWB) mathematical models for artificial recharge and harvesting.

### Runoff Volume Calculation

```text
Q = C × A × R

```

* **Q** = Annual runoff yield (Litres/m³)
* **C** = Runoff coefficient (`0.85` for RCC paved, `0.80` for tiled, `0.90` for metal sheet)
* **A** = Catchment/Roof area (m²)
* **R** = Annual precipitation (mm), dynamically retrieved via Open-Meteo

### Feasibility Matrix

| Coverage Ratio | System Verdict | Recommendation |
| --- | --- | --- |
| **≥ 100%** | Fully Feasible | Storage tank sufficient to meet full annual demand |
| **≥ 75%** | Partially Feasible | Supplemental recharge structure advised |
| **< 75%** | Low Feasibility | Artificial groundwater recharge structure strongly recommended |

### Structure Sizing Specifications (CGWB Norms)

| Surplus Runoff Volume | Recommended Structure | Engineering Specifications |
| --- | --- | --- |
| **< 10,000 L** | Recharge Pit | Square base, standard 2.0m depth |
| **10,000 – 100,000 L** | Recharge Trench | 1.0m width, 1.5m depth, length scaled to yield |
| **> 100,000 L** | Recharge Shaft | 2.0m diameter, borehole depth up to 15.0m |

---

## Data Sources

| Domain | Source | Details |
| --- | --- | --- |
| **Meteorology** | Open-Meteo Historical API | Real-time coordinate-based precipitation retrieval |
| **Hydrogeology** | CGWB via Figshare | Historical data from 2,759 nationwide observation wells (2000–2022) |
| **Runoff Coefficients** | CGWB Master Circular | Standardized runoff benchmarks for artificial recharge |
| **Structural Design** | CGWB RTRWH Guidelines | Engineering parameters for filtration and infiltration structures |

---

## Project Team

* **Atharva Choudhari:** Backend Engineering, Algorithmic Implementation, DevOps & Infrastructure
* **[Teammate Name]:** Frontend Architecture, UI/UX Design

**Institution:** Sardar Vallabhbhai National Institute of Technology, Surat (NIT Surat)

**Event:** Smart India Hackathon 2025

---

## License

This software is released as open-source software distributed under the **MIT License**. q