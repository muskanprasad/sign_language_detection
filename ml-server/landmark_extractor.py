import cv2
import numpy as np
import mediapipe as mp

# New Tasks-based API (works on mediapipe 0.10.x + Python 3.13)
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.vision import HandLandmarker, HandLandmarkerOptions, RunningMode
import urllib.request
import os

# ── Download the hand landmarker model if not present ──
MODEL_PATH = "hand_landmarker.task"
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"

if not os.path.exists(MODEL_PATH):
    print("[*] Downloading MediaPipe hand landmarker model (~8MB)...")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    print("[✓] Model downloaded")

# ── Initialize landmarker ──
base_options = mp_python.BaseOptions(model_asset_path=MODEL_PATH)
options = HandLandmarkerOptions(
    base_options=base_options,
    running_mode=RunningMode.IMAGE,
    num_hands=2,
    min_hand_detection_confidence=0.7,
    min_hand_presence_confidence=0.7,
    min_tracking_confidence=0.5
)
landmarker = HandLandmarker.create_from_options(options)

# Manual connection map (no mp.solutions needed)
mp_hands_connections = [
    (0,1),(1,2),(2,3),(3,4),         # thumb
    (0,5),(5,6),(6,7),(7,8),         # index
    (0,9),(9,10),(10,11),(11,12),    # middle
    (0,13),(13,14),(14,15),(15,16),  # ring
    (0,17),(17,18),(18,19),(19,20),  # pinky
    (5,9),(9,13),(13,17)             # palm
]


def extract_landmarks(frame):
    """
    Takes a BGR OpenCV frame.
    Returns normalised 126-dim numpy vector (2 hands x 21 points x 3 coords).
    Missing hand filled with zeros.
    """
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    h, w = frame_rgb.shape[:2]

    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
    result = landmarker.detect(mp_image)

    keypoints = np.zeros(126)

    if result.hand_landmarks:
        for hand_idx, hand_lms in enumerate(result.hand_landmarks):
            if hand_idx > 1:
                break

            wrist = hand_lms[0]
            landmarks = []
            for lm in hand_lms:
                landmarks.extend([
                    lm.x - wrist.x,
                    lm.y - wrist.y,
                    lm.z - wrist.z
                ])

            start = hand_idx * 63
            keypoints[start:start + 63] = landmarks

    return keypoints


def draw_landmarks(frame):
    """
    Draws skeleton on frame and returns (annotated_frame, keypoints).
    """
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
    result = landmarker.detect(mp_image)

    keypoints = np.zeros(126)

    if result.hand_landmarks:
        for hand_idx, hand_lms in enumerate(result.hand_landmarks):
            if hand_idx > 1:
                break

            # Draw skeleton manually using connections
            h, w = frame.shape[:2]
            points = [(int(lm.x * w), int(lm.y * h)) for lm in hand_lms]

            # Draw connections
            for connection in mp_hands_connections:
                start_pt = points[connection[0]]
                end_pt   = points[connection[1]]
                cv2.line(frame, start_pt, end_pt, (255, 255, 255), 1)

            # Draw landmark dots
            for pt in points:
                cv2.circle(frame, pt, 3, (0, 255, 120), -1)

            # Extract keypoints
            wrist = hand_lms[0]
            landmarks = []
            for lm in hand_lms:
                landmarks.extend([
                    lm.x - wrist.x,
                    lm.y - wrist.y,
                    lm.z - wrist.z
                ])
            start = hand_idx * 63
            keypoints[start:start + 63] = landmarks

    return frame, keypoints