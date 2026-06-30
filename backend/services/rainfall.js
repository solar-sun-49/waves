const axios = require('axios')

/**
 * Fetches historical annual rainfall for a given location using Open-Meteo.
 * Uses the most recently completed calendar year as a representative figure.
 *
 * @param {number} latitude
 * @param {number} longitude
 * @returns {Promise<{annual_rainfall_mm: number, year: number, source: string}>}
 */
async function getAnnualRainfall(latitude, longitude) {
  const year = new Date().getFullYear() - 1   // last fully completed year
  const startDate = `${year}-01-01`
  const endDate   = `${year}-12-31`

  const url = 'https://archive-api.open-meteo.com/v1/archive'

  const response = await axios.get(url, {
    params: {
      latitude,
      longitude,
      start_date: startDate,
      end_date: endDate,
      daily: 'precipitation_sum',
      timezone: 'Asia/Kolkata'
    }
  })

  const dailyValues = response.data.daily.precipitation_sum

  // Sum all daily values, treating any null/missing days as 0
  const annualTotal = dailyValues.reduce((sum, val) => sum + (val || 0), 0)

  return {
    annual_rainfall_mm: Math.round(annualTotal * 100) / 100,
    year,
    source: 'open-meteo'
  }
}

module.exports = { getAnnualRainfall }