const router  = require('express').Router();
const auth    = require('../middleware/auth');
const Session = require('../models/Session');

// GET /api/history — all past sessions for logged-in user
router.get('/', auth, async (req, res) => {
  try {
    const sessions = await Session.find({ userId: req.user.id })
      .sort({ startedAt: -1 })   // newest first
      .limit(20);
    res.json(sessions);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// GET /api/history/:id — single session detail
router.get('/:id', auth, async (req, res) => {
  try {
    const session = await Session.findOne({
      _id: req.params.id,
      userId: req.user.id       // ensure user can only see their own sessions
    });
    if (!session) return res.status(404).json({ error: 'Session not found' });
    res.json(session);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

module.exports = router;