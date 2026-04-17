import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.utils import class_weight
import pickle
import json

print("[*] Loading data...")
X = np.load('data/X.npy')
y = np.load('data/y.npy').astype(int)

print(f"    Shape    : {X.shape}")
print(f"    Classes  : {len(np.unique(y))}")

num_classes = len(np.unique(y))
y_cat = tf.keras.utils.to_categorical(y, num_classes)

# Normalize
print("[*] Normalizing...")
scaler = StandardScaler()
samples, frames, features = X.shape
X_norm = scaler.fit_transform(X.reshape(-1, features)).reshape(samples, frames, features)

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X_norm, y_cat, test_size=0.2, random_state=42, stratify=y
)

# Class weights (handles imbalanced datasets)
cw = class_weight.compute_class_weight('balanced', classes=np.unique(y), y=y)
cw_dict = {i: w for i, w in enumerate(cw)}

# Model
print("[*] Building model...")
model = Sequential([
    LSTM(256, return_sequences=True, activation='relu',
         input_shape=(frames, features)),
    BatchNormalization(),
    Dropout(0.3),

    LSTM(128, return_sequences=True, activation='relu'),
    BatchNormalization(),
    Dropout(0.3),

    LSTM(64, return_sequences=False, activation='relu'),
    Dropout(0.3),

    Dense(64, activation='relu'),
    BatchNormalization(),
    Dropout(0.2),

    Dense(num_classes, activation='softmax')
])

model.compile(
    optimizer=Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)
model.summary()

# Train
print("[*] Training...")
history = model.fit(
    X_train, y_train,
    validation_data=(X_test, y_test),
    epochs=100,
    batch_size=32,
    class_weight=cw_dict,
    verbose=1,
    callbacks=[
        tf.keras.callbacks.EarlyStopping(
            monitor='val_accuracy',
            patience=10,
            restore_best_weights=True,
            verbose=1
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-6,
            verbose=1
        ),
        tf.keras.callbacks.ModelCheckpoint(
            'models/best_model.h5',
            monitor='val_accuracy',
            save_best_only=True,
            verbose=1
        )
    ]
)

# Evaluate
loss, acc = model.evaluate(X_test, y_test)
print(f"\n[✓] Test Accuracy : {acc*100:.2f}%")
print(f"[✓] Test Loss     : {loss:.4f}")

# Save
model.save('models/sign_language_lstm.h5')
with open('models/scaler.pkl', 'wb') as f:
    pickle.dump(scaler, f)

config = {
    'num_classes': num_classes,
    'num_frames': frames,
    'num_features': features,
    'test_accuracy': float(acc),
    'test_loss': float(loss)
}
with open('models/config.json', 'w') as f:
    json.dump(config, f, indent=2)

print("[✓] Saved → models/sign_language_lstm.h5")
print("[✓] Saved → models/scaler.pkl")
print("[✓] Saved → models/config.json")