-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- Groundwater level monitoring stations
CREATE TABLE IF NOT EXISTS gwl_stations (
    id                SERIAL PRIMARY KEY,
    station_code      TEXT,
    station_name      TEXT,
    state             TEXT,
    district          TEXT,
    latitude          DOUBLE PRECISION,
    longitude         DOUBLE PRECISION,
    aquifer_type      TEXT,
    well_depth_m      DOUBLE PRECISION,
    well_type         TEXT,
    gwl_depth_mbgl    DOUBLE PRECISION,
    gwl_reading_date  TEXT,
    -- PostGIS geometry column: POINT(longitude latitude) in WGS84
    geom              GEOMETRY(Point, 4326)
);

-- Spatial index for fast nearest-neighbour queries
CREATE INDEX IF NOT EXISTS gwl_stations_geom_idx
    ON gwl_stations USING GIST (geom);