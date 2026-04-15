import numpy as np
import os
from sklearn.model_selection import train_test_split
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import TensorBoard, EarlyStopping, ModelCheckpoint
from tensorflow.keras.utils import to_categorical

# ── CONFIG ──────────────────────────────────────────────
SIGNS = [
    "hello", "thank you", "yes", "no", "please",
    "sorry", "help", "water", "food", "good",
    "bad", "more", "stop", "go", "name",
    "i love you", "fine", "eat", "drink", "where"
]
DATA_DIR = "data"
SEQUENCE_LENGTH = 30
FEATURES = 126           # 2 hands × 21 landmarks × 3 coords
MODEL_SAVE_PATH = "models/sign_model.keras"
# ────────────────────────────────────────────────────────

def load_data():
    X, y = [], []
    label_map = {sign: idx for idx, sign in enumerate(SIGNS)}

    for sign in SIGNS:
        sign_dir = os.path.join(DATA_DIR, sign)
        if not os.path.exists(sign_dir):
            print(f"[!] No data found for '{sign}', skipping")
            continue

        for seq_file in os.listdir(sign_dir):
            if seq_file.endswith(".npy"):
                seq_path = os.path.join(sign_dir, seq_file)
                sequence = np.load(seq_path)

                # Ensure consistent shape
                if sequence.shape == (SEQUENCE_LENGTH, FEATURES):
                    X.append(sequence)
                    y.append(label_map[sign])

    X = np.array(X)
    y = to_categorical(y, num_classes=len(SIGNS))  # one-hot encode labels
    print(f"[✓] Loaded dataset: {X.shape[0]} sequences across {len(SIGNS)} signs")
    return X, y

def build_model(num_classes):
    model = Sequential([
        # Layer 1: LSTM reads the 30-frame sequence
        LSTM(64, return_sequences=True, input_shape=(SEQUENCE_LENGTH, FEATURES)),
        Dropout(0.2),

        # Layer 2: LSTM refines temporal patterns
        LSTM(128, return_sequences=True),
        Dropout(0.2),

        # Layer 3: LSTM compresses to final representation
        LSTM(64, return_sequences=False),
        Dropout(0.2),

        # Dense layers for classification
        Dense(64, activation='relu'),
        Dense(32, activation='relu'),
        Dense(num_classes, activation='softmax')  # one output per sign
    ])

    model.compile(
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    return model

def train():
    os.makedirs("models", exist_ok=True)

    X, y = load_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.1, random_state=42
    )

    model = build_model(num_classes=len(SIGNS))
    model.summary()

    callbacks = [
        EarlyStopping(monitor='val_loss', patience=15, restore_best_weights=True),
        ModelCheckpoint(MODEL_SAVE_PATH, save_best_only=True, monitor='val_accuracy')
    ]

    print("\n[*] Starting training...")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=100,
        batch_size=32,
        callbacks=callbacks
    )

    # Final evaluation
    loss, accuracy = model.evaluate(X_test, y_test)
    print(f"\n[✓] Model trained | Test accuracy: {accuracy*100:.2f}%")
    print(f"[✓] Model saved to: {MODEL_SAVE_PATH}")

    return history

if __name__ == "__main__":
    train()