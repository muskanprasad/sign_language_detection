import cv2
import mediapipe as mp
import numpy as np
import os
 
mp_hands = mp.solutions.hands.Hands(static_image_mode=False, max_num_hands=2)
 
FIXED_FRAMES = 30
FEATURE_SIZE = 63  # 21 landmarks * 3 (x,y,z)
 
def extract_from_image(image_path):
    """Extract landmarks from single image"""
    img = cv2.imread(image_path)
    if img is None:
        return None
    results = mp_hands.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    if results.multi_hand_landmarks:
        lm = []
        for hand in results.multi_hand_landmarks:
            for l in hand.landmark:
                lm.extend([l.x, l.y, l.z])
        # Pad to FEATURE_SIZE
        lm = lm[:FEATURE_SIZE]
        while len(lm) < FEATURE_SIZE:
            lm.append(0.0)
        return np.array(lm)
    return None
 
def extract_from_video(video_path):
    """Extract landmarks from video file"""
    cap = cv2.VideoCapture(video_path)
    frames = []
    while len(frames) < FIXED_FRAMES:
        ret, frame = cap.read()
        if not ret:
            break
        results = mp_hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if results.multi_hand_landmarks:
            lm = []
            for hand in results.multi_hand_landmarks:
                for l in hand.landmark:
                    lm.extend([l.x, l.y, l.z])
            lm = lm[:FEATURE_SIZE]
            while len(lm) < FEATURE_SIZE:
                lm.append(0.0)
            frames.append(lm)
        else:
            frames.append([0.0] * FEATURE_SIZE)
    cap.release()
    while len(frames) < FIXED_FRAMES:
        frames.append([0.0] * FEATURE_SIZE)
    return np.array(frames[:FIXED_FRAMES])
 
def process_asl_alphabet():
    print("[*] Processing ASL Alphabet...")
    # Try both possible zip extraction paths
    possible_paths = [
        'datasets/asl_alphabet_train/asl_alphabet_train',
        'datasets/asl_alphabet/asl_alphabet_train',
        'datasets/asl_alphabet_train',
    ]
    data_dir = None
    for p in possible_paths:
        if os.path.exists(p):
            data_dir = p
            break
    if not data_dir:
        print("[!] ASL Alphabet folder not found. Check datasets/ path.")
        return [], [], {}
 
    all_x, all_y, label_map = [], [], {}
    for idx, letter in enumerate(sorted(os.listdir(data_dir))):
        letter_path = os.path.join(data_dir, letter)
        if not os.path.isdir(letter_path):
            continue
        label_map[idx] = letter
        count = 0
        for img_file in os.listdir(letter_path):
            if count >= 150:  # 150 images per letter
                break
            img_path = os.path.join(letter_path, img_file)
            lm = extract_from_image(img_path)
            if lm is not None:
                frames = np.tile(lm, (FIXED_FRAMES, 1))  # repeat for 30 frames
                all_x.append(frames)
                all_y.append(idx)
                count += 1
 
    print(f"[✓] ASL: {len(all_x)} samples, {len(label_map)} classes")
    return np.array(all_x), np.array(all_y), label_map
 
def process_wlasl():
    print("[*] Processing WLASL...")
    # WLASL videos are usually in datasets/WLASL/videos or similar
    possible_paths = [
        'datasets/wlasl/videos',
        'datasets/WLASL/videos',
        'datasets/WLASL',
        'datasets/wlasl',
    ]
    data_dir = None
    for p in possible_paths:
        if os.path.exists(p):
            data_dir = p
            break
    if not data_dir:
        print("[!] WLASL folder not found. Check datasets/ path.")
        return [], [], {}
 
    all_x, all_y, label_map = [], [], {}
    label_idx = 0
    folder_list = [f for f in os.listdir(data_dir) if os.path.isdir(os.path.join(data_dir, f))]
 
    if folder_list:
        # Has subfolders per class
        for folder in sorted(folder_list):
            label_map[label_idx] = folder
            count = 0
            for vid in os.listdir(os.path.join(data_dir, folder)):
                if count >= 30:
                    break
                vid_path = os.path.join(data_dir, folder, vid)
                lm = extract_from_video(vid_path)
                all_x.append(lm)
                all_y.append(label_idx)
                count += 1
            label_idx += 1
    else:
        # Flat folder of videos
        for vid in os.listdir(data_dir)[:300]:
            if not vid.endswith(('.mp4', '.avi', '.mov')):
                continue
            vid_path = os.path.join(data_dir, vid)
            lm = extract_from_video(vid_path)
            all_x.append(lm)
            all_y.append(label_idx % 20)
            label_idx += 1
 
    print(f"[✓] WLASL: {len(all_x)} samples")
    return np.array(all_x), np.array(all_y), label_map
 
def process_kaggle_hand_gesture():
    print("[*] Processing Kaggle Hand Gesture...")
    possible_paths = [
        'datasets/hand_gesture',
        'datasets/hand-gesture-recognition',
        'datasets/roobansappani',
    ]
    data_dir = None
    for p in possible_paths:
        if os.path.exists(p):
            data_dir = p
            break
    if not data_dir:
        print("[!] Hand Gesture dataset not found. Skipping.")
        return [], [], {}
 
    all_x, all_y, label_map = [], [], {}
    label_idx = 0
    for folder in sorted(os.listdir(data_dir)):
        folder_path = os.path.join(data_dir, folder)
        if not os.path.isdir(folder_path):
            continue
        label_map[label_idx] = folder
        count = 0
        for img_file in os.listdir(folder_path):
            if count >= 100:
                break
            img_path = os.path.join(folder_path, img_file)
            lm = extract_from_image(img_path)
            if lm is not None:
                frames = np.tile(lm, (FIXED_FRAMES, 1))
                all_x.append(frames)
                all_y.append(label_idx)
                count += 1
        label_idx += 1
 
    print(f"[✓] Hand Gesture: {len(all_x)} samples")
    return np.array(all_x), np.array(all_y), label_map
 
def process_digits():
    print("[*] Processing Sign Language Digits...")
    possible_paths = [
        'datasets/digits',
        'datasets/sign-language-digits',
        'datasets/sign_language_digits',
    ]
    data_dir = None
    for p in possible_paths:
        if os.path.exists(p):
            data_dir = p
            break
    if not data_dir:
        print("[!] Digits dataset not found. Skipping.")
        return [], [], {}
 
    all_x, all_y, label_map = [], [], {}
    label_idx = 0
    for folder in sorted(os.listdir(data_dir)):
        folder_path = os.path.join(data_dir, folder)
        if not os.path.isdir(folder_path):
            continue
        label_map[label_idx] = folder
        count = 0
        for img_file in os.listdir(folder_path):
            if count >= 100:
                break
            img_path = os.path.join(folder_path, img_file)
            lm = extract_from_image(img_path)
            if lm is not None:
                frames = np.tile(lm, (FIXED_FRAMES, 1))
                all_x.append(frames)
                all_y.append(label_idx)
                count += 1
        label_idx += 1
 
    print(f"[✓] Digits: {len(all_x)} samples")
    return np.array(all_x), np.array(all_y), label_map
 
def main():
    os.makedirs('data', exist_ok=True)
    os.makedirs('models', exist_ok=True)
 
    all_x, all_y = [], []
    all_label_maps = {}
    offset = 0
 
    x1, y1, m1 = process_asl_alphabet()
    x2, y2, m2 = process_wlasl()
    x3, y3, m3 = process_kaggle_hand_gesture()
    x4, y4, m4 = process_digits()
 
    for x, y, m in [(x1,y1,m1),(x2,y2,m2),(x3,y3,m3),(x4,y4,m4)]:
        if len(x) == 0:
            continue
        all_x.append(x)
        shifted_y = y + offset
        all_y.append(shifted_y)
        for k,v in m.items():
            all_label_maps[int(k) + offset] = v
        offset = int(max(shifted_y)) + 1
 
    if not all_x:
        print("[!] No data found. Check dataset paths.")
        return
 
    X = np.vstack(all_x)
    y_final = np.hstack(all_y)
 
    print(f"\n[✓] Total samples : {len(X)}")
    print(f"[✓] Shape         : {X.shape}")
    print(f"[✓] Total classes : {len(np.unique(y_final))}")
 
    np.save('data/X.npy', X)
    np.save('data/y.npy', y_final)
 
    import json
    with open('data/label_map.json', 'w') as f:
        json.dump(all_label_maps, f, indent=2)
 
    print("[✓] Saved → data/X.npy, data/y.npy, data/label_map.json")
 
if __name__ == "__main__":
    main()
 

