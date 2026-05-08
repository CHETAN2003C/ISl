"""
Dummy Dataset Generator for ISL Translator

Generates synthetic training data that mimics real MediaPipe landmark outputs.

Dataset Schema:
- gesture_label: ISL gesture class
- sentiment: Emotion/attitude marker
- sentence_type: Grammatical structure type
- hand_landmarks: 21 joints × 3 (x,y,z) = 63 values
- face_landmarks: ~20 regions × 3 (x,y,z) = 60 values

This synthetic data is safe for:
- Pipeline testing
- Feature engineering prototyping
- Model architecture validation

Real data would come from: Webcam + MediaPipe + manual annotation
"""

import numpy as np
import os
import csv

# ISL Gesture classes
GESTURES = [
    "HELLO", "THANK_YOU", "YES", "NO", "GOOD", "BAD",
    "WATER", "FOOD", "HAPPY", "SAD"
]

# Sentiment/emotional markers
SENTIMENTS = ["neutral", "happy", "angry", "questioning"]

# Grammatical structure types
SENTENCE_TYPES = ["statement", "question", "emphasis"]

# Configuration
NUM_SAMPLES_PER_GESTURE = 100
HAND_LANDMARK_DIM = 63  # 21 joints × 3 (x, y, z)
FACE_LANDMARK_DIM = 60  # 20 regions × 3 (x, y, z)


def generate_hand_landmarks_for_gesture(gesture, num_samples=1):
    """
    Generate synthetic hand landmarks specific to a gesture.
    
    Maintains gesture-specific patterns while adding noise.
    MediaPipe hand landmarks: 21 joints (palm, fingers)
    
    Args:
        gesture (str): Gesture class name
        num_samples (int): Number of samples to generate
    
    Returns:
        list: Gesture-specific landmark patterns
    """
    
    # Base patterns for each gesture (to make dataset non-random)
    gesture_patterns = {
        "HELLO": {"mean": 0.5, "std": 0.1},        # Mid-range values
        "THANK_YOU": {"mean": 0.6, "std": 0.12},  # Slightly higher
        "YES": {"mean": 0.4, "std": 0.08},        # Lower values
        "NO": {"mean": 0.35, "std": 0.1},         # Similar to YES
        "GOOD": {"mean": 0.55, "std": 0.11},      # Mid-high
        "BAD": {"mean": 0.3, "std": 0.15},        # Lower with more variance
        "WATER": {"mean": 0.5, "std": 0.09},      # Mid-range
        "FOOD": {"mean": 0.6, "std": 0.1},        # Higher range
        "HAPPY": {"mean": 0.65, "std": 0.12},     # High values
        "SAD": {"mean": 0.2, "std": 0.08},        # Low values
    }
    
    pattern = gesture_patterns.get(gesture, {"mean": 0.5, "std": 0.1})
    
    # Generate with gesture-specific distribution
    landmarks = np.random.normal(
        loc=pattern["mean"],
        scale=pattern["std"],
        size=(num_samples, HAND_LANDMARK_DIM)
    )
    
    # Clip to valid range [0, 1] (normalized coordinates)
    landmarks = np.clip(landmarks, 0, 1)
    
    return landmarks


def generate_face_landmarks_for_sentiment(sentiment, num_samples=1):
    """
    Generate synthetic facial landmarks specific to sentiment.
    
    Non-manual features (facial expressions) are crucial in ISL.
    MediaPipe Face Mesh: 468 landmarks; we use ~20 key regions
    
    Args:
        sentiment (str): Sentiment class
        num_samples (int): Number of samples to generate
    
    Returns:
        list: Sentiment-specific facial landmark patterns
    """
    
    # Sentiment-specific facial expression patterns
    sentiment_patterns = {
        "neutral": {"mean": 0.4, "std": 0.08},        # Stable expressions
        "happy": {"mean": 0.6, "std": 0.1},           # Wider range (smile)
        "angry": {"mean": 0.3, "std": 0.12},          # Lower, tense
        "questioning": {"mean": 0.5, "std": 0.15},    # High variance (raised brows)
    }
    
    pattern = sentiment_patterns.get(sentiment, {"mean": 0.5, "std": 0.1})
    
    # Generate with sentiment-specific distribution
    landmarks = np.random.normal(
        loc=pattern["mean"],
        scale=pattern["std"],
        size=(num_samples, FACE_LANDMARK_DIM)
    )
    
    # Clip to valid range
    landmarks = np.clip(landmarks, 0, 1)
    
    return landmarks


def generate_dataset(output_path=None):
    """
    Generate complete dummy ISL dataset.
    
    Creates a balanced dataset with:
    - 10 gestures × 100 samples = 1000 samples
    - 4 sentiments (balanced)
    - 3 sentence types (balanced)
    
    Args:
        output_path (str): Path to save CSV file
    
    Returns:
        pd.DataFrame: Generated dataset
    """
    
    data_records = []
    
    # Generate samples for each gesture
    for gesture in GESTURES:
        print(f"  Generating {NUM_SAMPLES_PER_GESTURE} samples for gesture: {gesture}")
        
        # Generate gesture-specific hand landmarks
        hand_landmarks_batch = generate_hand_landmarks_for_gesture(
            gesture, 
            num_samples=NUM_SAMPLES_PER_GESTURE
        )
        
        for idx in range(NUM_SAMPLES_PER_GESTURE):
            # Randomly assign sentiment and sentence type
            sentiment = np.random.choice(SENTIMENTS)
            sentence_type = np.random.choice(SENTENCE_TYPES)
            
            # Generate sentiment-specific facial landmarks
            face_landmarks = generate_face_landmarks_for_sentiment(sentiment, num_samples=1)[0]
            
            # Create data record
            record = {
                "gesture_label": gesture,
                "sentiment": sentiment,
                "sentence_type": sentence_type,
                "hand_landmarks": ",".join(map(str, hand_landmarks_batch[idx])),
                "face_landmarks": ",".join(map(str, face_landmarks)),
                "sequence_id": f"{gesture}_{idx}"
            }
            
            data_records.append(record)
    
    # Save to CSV using csv module to avoid pandas dependency
    if output_path is None:
        output_path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "dataset",
            "dummy_isl_dataset.csv"
        )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    fieldnames = [
        "gesture_label",
        "sentiment",
        "sentence_type",
        "hand_landmarks",
        "face_landmarks",
        "sequence_id",
    ]

    with open(output_path, "w", newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for rec in data_records:
            writer.writerow(rec)

    print(f"\n✓ Dataset generated successfully!")
    print(f"  Location: {output_path}")
    print(f"  Samples: {len(data_records)}")
    print(f"  Columns: {fieldnames}")
    print(f"\n  Dataset summary:")
    print(f"    - Gestures: {len(GESTURES)}")
    print(f"    - Sentiments: {len(SENTIMENTS)}")
    print(f"    - Sentence types: {len(SENTENCE_TYPES)}")
    print(f"    - Samples per gesture: {NUM_SAMPLES_PER_GESTURE}")

    # Return list-like object compatible with previous usage
    return data_records


if __name__ == "__main__":
    print("ISL Translator - Dummy Dataset Generator")
    print("=" * 50)
    generate_dataset()
