const { Pool } = require('pg')

// connection pool — reuses connections instead of opening a new one per request
const pool = new Pool({
  host:     process.env.DB_HOST     || 'localhost',
  port:     process.env.DB_PORT     || 5432,
  database: process.env.DB_NAME     || 'waves',
  user:     process.env.DB_USER     || 'waves_user',
  password: process.env.DB_PASSWORD || 'waves_pass',
})

/**
 * Finds the nearest CGWB groundwater monitoring well to a given coordinate
 * and returns its depth-to-water-level and aquifer info.
 *
 * @param {number} latitude
 * @param {number} longitude
 * @returns {Promise<object>}
 */
async function getNearestWell(latitude, longitude) {
  const query = `
    SELECT
      station_name,
      state,
      district,
      aquifer_type,
      well_depth_m,
      well_type,
      gwl_depth_mbgl,
      gwl_reading_date,
      -- distance in kilometres from query point to well
      ROUND(
        (ST_Distance(
          geom::geography,
          ST_SetSRID(ST_MakePoint($1, $2), 4326)::geography
        ) / 1000)::numeric, 2
      ) AS distance_km
    FROM gwl_stations
    ORDER BY geom <-> ST_SetSRID(ST_MakePoint($1, $2), 4326)
    LIMIT 1
  `

  const result = await pool.query(query, [longitude, latitude])

  if (result.rows.length === 0) {
    throw new Error('No groundwater data found near this location')
  }

  return result.rows[0]
}

module.exports = { getNearestWell }