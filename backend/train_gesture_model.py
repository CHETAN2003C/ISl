"""
Train a lightweight temporal gesture classifier from the synthetic dataset.

Produces: backend/models/gesture_model.pkl (joblib)

Usage:
    python train_gesture_model.py

Notes:
- Expects dataset/dummy_isl_dataset.csv to exist (use generate_dataset.py)
"""
import os
import csv
import numpy as np
import joblib

from temporal_model import TemporalGestureModel
from feature_engineering import build_gesture_feature_vector

ROOT = os.path.dirname(__file__)
DATA_PATH = os.path.join(ROOT, '..', 'dataset', 'dummy_isl_dataset.csv')
MODEL_DIR = os.path.join(ROOT, 'models')
MODEL_PATH = os.path.join(MODEL_DIR, 'gesture_model.pkl')

GESTURES = [
    "HELLO", "THANK_YOU", "YES", "NO", "GOOD", "BAD",
    "WATER", "FOOD", "HAPPY", "SAD"
]
WINDOW_SIZE = 5


def load_dataset(path=DATA_PATH):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset not found at {path}. Run generate_dataset first.")
    rows = []
    with open(path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            rows.append(row)
    return rows


def parse_vector(s):
    parts = str(s).split(',')
    return [float(x) for x in parts]


def synthesize_temporal_sequences(rows):
    """Create short synthetic motion windows from frame-level rows."""
    sequences = []
    labels = []

    for row in rows:
        hand = parse_vector(row['hand_landmarks'])
        face = parse_vector(row['face_landmarks'])
        gesture_index = GESTURES.index(row['gesture_label'])

        # Build a few slightly different windows per sample so the classifier
        # learns motion-consistent patterns instead of only static snapshots.
        for variant in range(3):
            window = []
            prev_hand = None
            prev_face = None
            for step in range(WINDOW_SIZE):
                drift_scale = 0.01 * (step + 1) * (variant + 1)
                hand_step = np.clip(np.asarray(hand, dtype=float) + np.random.normal(0, drift_scale, size=63), 0, 1)
                face_step = np.clip(np.asarray(face, dtype=float) + np.random.normal(0, drift_scale * 0.8, size=60), 0, 1)
                features = build_gesture_feature_vector(
                    hand_step.tolist(),
                    face_step.tolist(),
                    previous_hand_landmarks=prev_hand,
                    previous_face_landmarks=prev_face,
                )
                window.append(features)
                prev_hand = hand_step.tolist()
                prev_face = face_step.tolist()

            sequences.append(window)
            labels.append(gesture_index)

    return sequences, labels


def train_and_save(X, y, path=MODEL_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    model = TemporalGestureModel(window_size=WINDOW_SIZE)
    model.fit(X, y)
    joblib.dump(model, path)
    print(f"Trained temporal gesture model saved to: {path}")


if __name__ == '__main__':
    print("Training gesture model from dataset...")
    rows = load_dataset()
    X, y = synthesize_temporal_sequences(rows)
    print(f"Loaded {len(X)} temporal samples with window size {WINDOW_SIZE}")
    train_and_save(X, y)
