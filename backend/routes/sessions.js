const router  = require('express').Router();
const auth    = require('../middleware/auth');
const Session = require('../models/Session');

// POST /api/sessions/start
router.post('/start', auth, async (req, res) => {
  try {
    const session = await Session.create({ userId: req.user.id });
    res.status(201).json(session);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// PATCH /api/sessions/:id/word — append a detected word to this session
router.patch('/:id/word', auth, async (req, res) => {
  try {
    const { word } = req.body;
    const session = await Session.findByIdAndUpdate(
      req.params.id,
      { $push: { detectedWords: word }, $inc: { totalSigns: 1 } },
      { new: true }
    );
    res.json(session);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// PATCH /api/sessions/:id/end — mark session as finished
router.patch('/:id/end', auth, async (req, res) => {
  try {
    const session = await Session.findByIdAndUpdate(
      req.params.id,
      { endedAt: new Date() },
      { new: true }
    );
    res.json(session);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

module.exports = router;