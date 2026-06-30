const express = require('express')
const cors = require('cors')
const axios = require('axios')
const app = express()

const COMPUTE_URL = process.env.COMPUTE_URL || 'http://compute:5001'

app.use(cors())
app.use(express.json())
app.get('/health', (req,res) => {
  res.json({status: 'waves backend running'})
})
app.post('/api/estimate', async (req, res) => {
  try {
    const { latitude, longitude, roof_area_m2, roof_type, num_dwellers, water_source } = req.body

    if (latitude === undefined || longitude === undefined) {
      return res.status(400).json({ error: 'latitude and longitude are required' })
    }

    // Step 1: fetch real rainfall data for this location
    const rainfall = await getAnnualRainfall(latitude, longitude)

    // Step 2: call Flask compute service with the real rainfall figure
    const computeResponse = await axios.post(`${COMPUTE_URL}/compute`, {
      roof_area_m2,
      annual_rainfall_mm: rainfall.annual_rainfall_mm,
      roof_type,
      num_dwellers,
      water_source
    })

    // Step 3: combine rainfall metadata with the compute result
    res.json({
      rainfall_source: rainfall,
      ...computeResponse.data
    })

  } catch (error) {
    console.error('Error in /api/estimate:', error.message)

    if (error.response) {
      res.status(error.response.status).json(error.response.data)
    } else {
      res.status(502).json({ error: 'Compute service unavailable' })
    }
  }
})

const { getAnnualRainfall } = require('./services/rainfall')

app.get('/api/rainfall', async (req, res) => {
  try {
    const lat = parseFloat(req.query.lat)
    const lon = parseFloat(req.query.lon)

    if (isNaN(lat) || isNaN(lon)) {
      return res.status(400).json({ error: 'lat and lon query params required' })
    }

    const result = await getAnnualRainfall(lat, lon)
    res.json(result)

  } catch (error) {
    console.error('Error fetching rainfall:', error.message)
    res.status(502).json({ error: 'Could not fetch rainfall data' })
  }
})

app.listen(3000, () =>  {
  console.log('Waves backend running on port 3000')
})