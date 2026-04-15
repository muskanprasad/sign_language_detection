import cv2
import numpy as np
import base64
import json
from collections import deque, Counter
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from tensorflow.keras.models import load_model
from landmark_extractor import extract_landmarks

app = FastAPI(title="Sign Language Detection API")

# Allow requests from your Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Load model once at startup ───────────────────────────
SIGNS = [
    "hello", "thank you", "yes", "no", "please",
    "sorry", "help", "water", "food", "good",
    "bad", "more", "stop", "go", "name",
    "i love you", "fine", "eat", "drink", "where"
]
MODEL_PATH = "models/sign_model.keras"
model = load_model(MODEL_PATH)
print(f"[✓] Model loaded: {MODEL_PATH}")

# Sliding window: holds last 30 frames of keypoints
# deque automatically drops oldest frame when full
sequence_buffer = deque(maxlen=30)
prediction_history = deque(maxlen=10)  # last 10 predictions for voting
CONFIDENCE_THRESHOLD = 0.70

CONFIDENCE_THRESHOLD = 0.85  # only return predictions above 85% confidence
# ────────────────────────────────────────────────────────

class FrameInput(BaseModel):
    frame: str   # base64-encoded JPEG frame from browser

class PredictionOutput(BaseModel):
    label: str
    confidence: float
    all_scores: dict    # all sign probabilities (useful for debug UI)
    ready: bool         # True only when buffer has 30 frames

@app.get("/")
def root():
    return {"status": "Sign Language Detection API is running"}

@app.get("/signs")
def get_signs():
    """Returns the list of detectable signs — useful for frontend UI."""
    return {"signs": SIGNS, "count": len(SIGNS)}

@app.post("/predict", response_model=PredictionOutput)
def predict(data: FrameInput):
    img_bytes = base64.b64decode(data.frame)
    img_array = np.frombuffer(img_bytes, dtype=np.uint8)
    frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

    if frame is None:
        return PredictionOutput(label="", confidence=0.0, all_scores={}, ready=False)

    keypoints = extract_landmarks(frame)
    sequence_buffer.append(keypoints)

    if len(sequence_buffer) < 30:
        return PredictionOutput(label="", confidence=0.0, all_scores={}, ready=False)

    input_sequence = np.expand_dims(list(sequence_buffer), axis=0)
    predictions = model.predict(input_sequence, verbose=0)[0]

    best_idx = int(np.argmax(predictions))
    best_confidence = float(predictions[best_idx])
    best_label = SIGNS[best_idx] if best_confidence >= CONFIDENCE_THRESHOLD else ""

    # Add to voting history
    prediction_history.append(best_label)

    # Only confirm a label if it appears in 6 out of last 10 predictions
    if best_label:
        vote_counts = Counter(prediction_history)
        if vote_counts[best_label] < 6:
            best_label = ""  # not confident enough yet

    all_scores = {SIGNS[i]: round(float(predictions[i]), 4) for i in range(len(SIGNS))}

    return PredictionOutput(
        label=best_label,
        confidence=round(best_confidence, 4),
        all_scores=all_scores,
        ready=True
    )

@app.post("/reset")
def reset_buffer():
    sequence_buffer.clear()
    prediction_history.clear()
    return {"status": "buffer cleared"}