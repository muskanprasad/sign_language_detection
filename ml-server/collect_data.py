import cv2
import numpy as np
import os
import time
from landmark_extractor import draw_landmarks

# ── CONFIG ──────────────────────────────────────────────
# Define your signs here. Add/remove as needed.
# Covering common ISL + ASL overlapping signs to start.
SIGNS = [
    "hello", "thank you", "yes", "no", "please",
    "sorry", "help", "water", "food", "good",
    "bad", "more", "stop", "go", "name",
    "i love you", "fine", "eat", "drink", "where"
]

SEQUENCE_LENGTH = 30      # frames per sequence (captures ~1 second of motion)
SEQUENCES_PER_SIGN = 30   # 30 sequences × 30 frames = 900 samples per sign
DATA_DIR = "data"
# ────────────────────────────────────────────────────────

def setup_folders():
    for sign in SIGNS:
        path = os.path.join(DATA_DIR, sign)
        os.makedirs(path, exist_ok=True)
    print(f"[✓] Folders ready for {len(SIGNS)} signs")

def collect():
    setup_folders()
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("[✗] Cannot open webcam")
        return

    print("\n[INFO] Press SPACE to start collecting for each sign.")
    print("[INFO] Press Q to quit early.\n")

    for sign in SIGNS:
        print(f"\n{'='*40}")
        print(f"  Get ready to sign: {sign.upper()}")
        print(f"{'='*40}")

        # Countdown before collecting
        for countdown in range(3, 0, -1):
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.flip(frame, 1)  # mirror so it feels natural
            cv2.putText(frame, f"Ready for: {sign.upper()}", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 120), 2)
            cv2.putText(frame, f"Starting in {countdown}...", (20, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            cv2.imshow("Data Collection", frame)
            cv2.waitKey(1000)

        for seq_num in range(SEQUENCES_PER_SIGN):
            sequence = []  # will hold 30 keypoint vectors

            for frame_num in range(SEQUENCE_LENGTH):
                ret, frame = cap.read()
                if not ret:
                    break

                frame = cv2.flip(frame, 1)
                annotated_frame, keypoints = draw_landmarks(frame)

                # Overlay info on screen
                cv2.putText(annotated_frame,
                            f"Sign: {sign.upper()} | Seq: {seq_num+1}/{SEQUENCES_PER_SIGN} | Frame: {frame_num+1}/{SEQUENCE_LENGTH}",
                            (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 120), 2)

                # Visual cue: green border when collecting
                cv2.rectangle(annotated_frame, (0, 0),
                              (annotated_frame.shape[1]-1, annotated_frame.shape[0]-1),
                              (0, 255, 0), 3)

                cv2.imshow("Data Collection", annotated_frame)
                sequence.append(keypoints)

                if cv2.waitKey(10) & 0xFF == ord('q'):
                    cap.release()
                    cv2.destroyAllWindows()
                    return

            # Save this 30-frame sequence as a .npy file
            save_path = os.path.join(DATA_DIR, sign, f"{seq_num}.npy")
            np.save(save_path, np.array(sequence))

        print(f"[✓] Collected {SEQUENCES_PER_SIGN} sequences for '{sign}'")
        time.sleep(0.5)

    cap.release()
    cv2.destroyAllWindows()
    print("\n[✓] Data collection complete!")

if __name__ == "__main__":
    collect()