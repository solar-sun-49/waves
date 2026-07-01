import pandas as pd
import psycopg2
import os

# ── connect to postgres ──────────────────────────────────────
conn = psycopg2.connect(
    host     = os.getenv('DB_HOST',     'localhost'),
    port     = os.getenv('DB_PORT',     '5432'),
    dbname   = os.getenv('DB_NAME',     'waves'),
    user     = os.getenv('DB_USER',     'waves_user'),
    password = os.getenv('DB_PASSWORD', 'waves_pass')
)
cur = conn.cursor()

# ── run schema ───────────────────────────────────────────────
with open('database/init.sql', 'r') as f:
    cur.execute(f.read())
conn.commit()
print("Schema created.")

# ── load slim CSV ────────────────────────────────────────────
df = pd.read_csv('database/gwl_slim.csv')
print(f"Loading {len(df)} rows...")

inserted = 0
skipped  = 0

for _, row in df.iterrows():
    try:
        cur.execute("""
            INSERT INTO gwl_stations (
                station_code, station_name, state, district,
                latitude, longitude, aquifer_type, well_depth_m,
                well_type, gwl_depth_mbgl, gwl_reading_date, geom
            ) VALUES (
                %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s, %s,
                ST_SetSRID(ST_MakePoint(%s, %s), 4326)
            )
        """, (
            str(row['station_code']),
            row['station_name'],
            row['state'],
            row['district'],
            float(row['latitude']),
            float(row['longitude']),
            row['aquifer_type'],
            float(row['well_depth_m']) if pd.notna(row['well_depth_m']) else None,
            row['well_type'],
            float(row['gwl_depth_mbgl']),
            row['gwl_reading_date'],
            float(row['longitude']),   # ST_MakePoint takes (lon, lat)
            float(row['latitude'])
        ))
        inserted += 1
    except Exception as e:
        skipped += 1

conn.commit()
cur.close()
conn.close()

print(f"Inserted : {inserted}")
print(f"Skipped  : {skipped}")
print("Done.")