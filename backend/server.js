const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
require('dotenv').config();

const authRoutes    = require('./routes/auth');
const sessionRoutes = require('./routes/sessions');
const historyRoutes = require('./routes/history');

const app = express();

app.use(cors({ origin: 'http://localhost:3000' }));
app.use(express.json({ limit: '10mb' })); // large limit for base64 frames if proxied

// Connect to MongoDB
mongoose.connect(process.env.MONGO_URI)
  .then(() => console.log('[✓] MongoDB connected'))
  .catch(err => console.error('[✗] MongoDB error:', err));

// Routes
app.use('/api/auth',     authRoutes);
app.use('/api/sessions', sessionRoutes);
app.use('/api/history',  historyRoutes);

// Health check
app.get('/', (req, res) => res.json({ status: 'Express API running' }));

const PORT = process.env.PORT || 5000;
app.listen(PORT, () => console.log(`[✓] Express server on port ${PORT}`));