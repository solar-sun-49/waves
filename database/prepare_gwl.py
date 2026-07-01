import pandas as pd
import numpy as np

df = pd.read_csv('database/raw/CGWB_India_filtered_GWLs_ref_sy_2000_2022.csv')

# ── metadata columns we actually need ───────────────────────
META_COLS = [
    'Station Code', 'Station Name', 'State', 'District',
    'Latitude', 'Longitude', 'Aquifer Type', 'Well Depth',
    'Type of Well'
]

# ── seasonal reading columns (everything after column 20) ───
SEASON_COLS = df.columns[20:-1].tolist()  # exclude last column (Reference_Sy)

# ── for each well, find the most recent non-null GWL reading
def get_latest_gwl(row):
    # iterate seasons in reverse (most recent first)
    for col in reversed(SEASON_COLS):
        val = row[col]
        if pd.notna(val) and val > 0:
            return round(float(val), 2), col
    return None, None

latest_vals  = []
latest_dates = []

for _, row in df.iterrows():
    val, date = get_latest_gwl(row)
    latest_vals.append(val)
    latest_dates.append(date)

# ── build slim dataframe ────────────────────────────────────
slim = df[META_COLS].copy()
slim['gwl_depth_mbgl']   = latest_vals    # depth in metres below ground level
slim['gwl_reading_date'] = latest_dates   # e.g. 'Nov-22'

# ── drop rows with no valid GWL reading or missing coords ──
slim = slim.dropna(subset=['gwl_depth_mbgl', 'Latitude', 'Longitude'])

# ── rename to clean snake_case for postgres ─────────────────
slim.columns = [
    'station_code', 'station_name', 'state', 'district',
    'latitude', 'longitude', 'aquifer_type', 'well_depth_m',
    'well_type', 'gwl_depth_mbgl', 'gwl_reading_date'
]

slim.to_csv('database/gwl_slim.csv', index=False)

print(f"Original rows  : {len(df)}")
print(f"After filtering: {len(slim)}")
print(f"Sample:")
print(slim.head(3).to_string())