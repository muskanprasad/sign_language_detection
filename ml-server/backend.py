from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import cv2
import mediapipe as mp
import numpy as np
import json
from tensorflow.keras.models import load_model
import pickle
from io import BytesIO

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model + scaler + config
print("[*] Loading model...")
model = load_model('models/sign_language_lstm.h5')
with open('models/scaler.pkl', 'rb') as f:
    scaler = pickle.load(f)
with open('models/config.json', 'r') as f:
    config = json.load(f)

# MediaPipe
mp_hands = mp.solutions.hands.Hands(static_image_mode=False, max_num_hands=2)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """Predict sign from video"""
    try:
        # Read video
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        
        # Save temp file
        temp_path = '/tmp/temp_video.mp4'
        with open(temp_path, 'wb') as f:
            f.write(contents)
        
        cap = cv2.VideoCapture(temp_path)
        frames_landmarks = []
        
        while len(frames_landmarks) < config['num_frames']:
            ret, frame = cap.read()
            if not ret:
                break
            
            results = mp_hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            
            if results.multi_hand_landmarks:
                frame_landmarks = []
                for hand in results.multi_hand_landmarks:
                    for lm in hand.landmark:
                        frame_landmarks.extend([lm.x, lm.y, lm.z])
                frames_landmarks.append(frame_landmarks)
            else:
                frames_landmarks.append([0] * config['num_features'])
        
        cap.release()
        
        if not frames_landmarks:
            raise HTTPException(status_code=400, detail="No hands detected in video")
        
        # Pad/truncate to fixed frames
        while len(frames_landmarks) < config['num_frames']:
            frames_landmarks.append([0] * config['num_features'])
        frames_landmarks = frames_landmarks[:config['num_frames']]
        
        # Normalize
        X = np.array([frames_landmarks])
        X_flat = X.reshape(-1, config['num_features'])
        X_normalized = scaler.transform(X_flat).reshape(1, config['num_frames'], config['num_features'])
        
        # Predict
        pred = model.predict(X_normalized, verbose=0)
        sign_class = int(np.argmax(pred[0]))
        confidence = float(pred[0][sign_class])
        
        return {
            "sign_class": sign_class,
            "confidence": confidence,
            "all_probabilities": pred[0].tolist()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict_live")
async def predict_live(frames_data: dict):
    """Predict from live webcam frames (JSON)"""
    try:
        # frames_data should be: {"frames": [[landmarks...], [landmarks...], ...]}
        frames_landmarks = frames_data.get('frames', [])
        
        if len(frames_landmarks) == 0:
            raise HTTPException(status_code=400, detail="No frames provided")
        
        # Pad/truncate
        while len(frames_landmarks) < config['num_frames']:
            frames_landmarks.append([0] * config['num_features'])
        frames_landmarks = frames_landmarks[:config['num_frames']]
        
        # Normalize
        X = np.array([frames_landmarks])
        X_flat = X.reshape(-1, config['num_features'])
        X_normalized = scaler.transform(X_flat).reshape(1, config['num_frames'], config['num_features'])
        
        # Predict
        pred = model.predict(X_normalized, verbose=0)
        sign_class = int(np.argmax(pred[0]))
        confidence = float(pred[0][sign_class])
        
        return {
            "sign_class": sign_class,
            "confidence": confidence
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)