const mongoose = require('mongoose');

const sessionSchema = new mongoose.Schema({
  userId:        { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
  startedAt:     { type: Date, default: Date.now },
  endedAt:       { type: Date },
  detectedWords: [{ type: String }],   // array of recognised signs in order
  totalSigns:    { type: Number, default: 0 }
});

module.exports = mongoose.model('Session', sessionSchema);