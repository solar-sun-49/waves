const express = require('express')
const cors    = require('cors')
const app     = express()

app.use(cors())
app.use(express.json())

app.get('/health', (req, res) => {
  res.json({ status: 'backend running' })
})

app.listen(3000, () => {
  console.log('WAVES backend running on port 3000')
})