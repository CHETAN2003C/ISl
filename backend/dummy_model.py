"""
Dummy ISL Translation Model (Prototype Stage)

This module provides rule-based classification for gesture, sentiment, and sentence type.
In production, this will be replaced with trained LSTM/Transformer models.

Multi-Modal Processing:
- Receives combined hand_landmarks (63 dims) + face_landmarks (60 dims) = 123 dims
- Performs dummy classification based on landmark patterns
- Returns gesture, sentiment, and sentence type predictions
"""

from collections import deque
import ast
import csv
import numpy as np
import os
import joblib

from feature_engineering import build_gesture_feature_vector, summarize_vector

# Define ISL gesture vocabulary
GESTURES = [
    "HELLO", "YES", "NO", "BYE", "GOOD", "BAD"
]

# Sentiment labels
SENTIMENTS = ["neutral", "happy", "angry", "questioning"]

# Sentence types (ISL grammatical structures)
SENTENCE_TYPES = ["statement", "question", "emphasis"]

GESTURE_PROTOTYPES = {
    "HELLO": {"mean": 0.5, "std": 0.1, "range": 0.5},
    "YES": {"mean": 0.425, "std": 0.08, "range": 0.4},
    "NO": {"mean": 0.34, "std": 0.1, "range": 0.45},
    "BYE": {"mean": 0.66, "std": 0.11, "range": 0.45},
    "GOOD": {"mean": 0.56, "std": 0.11, "range": 0.45},
    "BAD": {"mean": 0.28, "std": 0.14, "range": 0.5},
}

SENTIMENT_PROTOTYPES = {
    "neutral": {"mean": 0.4, "std": 0.08, "range": 0.35},
    "happy": {"mean": 0.6, "std": 0.1, "range": 0.45},
    "angry": {"mean": 0.3, "std": 0.12, "range": 0.4},
    "questioning": {"mean": 0.5, "std": 0.15, "range": 0.5},
}

MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "gesture_model.pkl")
_gesture_model = None
_gesture_window = deque(maxlen=5)
_recent_gesture_predictions = deque(maxlen=7)
_previous_hand = None
_previous_face = None
_dataset_centroids = None


def _load_gesture_model():
    global _gesture_model
    if _gesture_model is not None:
        return _gesture_model

    if os.path.exists(MODEL_PATH):
        try:
            _gesture_model = joblib.load(MODEL_PATH)
        except Exception:
            _gesture_model = None
    return _gesture_model


def extract_hand_statistics(hand_landmarks):
    """
    Extract statistics from hand landmarks for pattern recognition.
    
    Args:
        hand_landmarks (list): Flat list of hand landmark coordinates (x, y, z)
    
    Returns:
        dict: Statistical features (mean, std, range)
    """
    if not hand_landmarks or len(hand_landmarks) == 0:
        return {"mean": 0, "std": 0, "range": 0, "raw_vector": []}
    
    arr = np.array(hand_landmarks)
    # Keep raw vector for possible trained model usage
    raw_vector = arr.flatten().tolist()
    return {
        "mean": float(np.mean(arr)),
        "std": float(np.std(arr)),
        "range": float(np.max(arr) - np.min(arr)),
        "raw_vector": raw_vector
    }


def extract_face_statistics(face_landmarks):
    """
    Extract statistics from facial landmarks for sentiment/expression analysis.
    
    Args:
        face_landmarks (list): Flat list of facial landmark coordinates (x, y, z)
    
    Returns:
        dict: Statistical features from face landmarks
    """
    if not face_landmarks or len(face_landmarks) == 0:
        return {"mean": 0, "std": 0, "range": 0, "raw_vector": []}
    
    arr = np.array(face_landmarks)
    return {
        "mean": float(np.mean(arr)),
        "std": float(np.std(arr)),
        "range": float(np.max(arr) - np.min(arr)),
        "raw_vector": arr.flatten().tolist(),
    }


def _parse_hand_points(hand_landmarks):
    points = np.asarray(hand_landmarks, dtype=float).flatten()
    if points.size < 63:
        points = np.pad(points, (0, 63 - points.size), mode="constant")
    return points.reshape(21, 3)


def _point_distance(point_a, point_b):
    dx = float(point_a[0] - point_b[0])
    dy = float(point_a[1] - point_b[1])
    return float(np.sqrt((dx * dx) + (dy * dy)))


def _nearest_prototype(stats, prototypes, weights=None):
    weights = weights or {"mean": 0.65, "std": 0.25, "range": 0.10}
    best_label = None
    best_score = float("inf")

    for label, prototype in prototypes.items():
        score = (
            abs(stats.get("mean", 0.0) - prototype["mean"]) * weights["mean"]
            + abs(stats.get("std", 0.0) - prototype["std"]) * weights["std"]
            + abs(stats.get("range", 0.0) - prototype["range"]) * weights["range"]
        )
        if score < best_score:
            best_score = score
            best_label = label

    return best_label


def _load_dataset_centroids():
    global _dataset_centroids
    if _dataset_centroids is not None:
        return _dataset_centroids

    dataset_path = os.path.join(os.path.dirname(__file__), "..", "dataset", "dummy_isl_dataset.csv")
    if not os.path.exists(dataset_path):
        _dataset_centroids = {"gesture": {}, "sentiment": {}}
        return _dataset_centroids

    gesture_vectors = {label: [] for label in GESTURES}
    sentiment_vectors = {label: [] for label in SENTIMENTS}

    try:
        with open(dataset_path, newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                try:
                    hand_vector = np.asarray(ast.literal_eval(f"[{row['hand_landmarks']} ]"), dtype=float)
                    face_vector = np.asarray(ast.literal_eval(f"[{row['face_landmarks']} ]"), dtype=float)
                except Exception:
                    continue

                gesture_label = row.get("gesture_label")
                sentiment_label = row.get("sentiment")

                if gesture_label in gesture_vectors and hand_vector.size == 63:
                    gesture_vectors[gesture_label].append(hand_vector)
                if sentiment_label in sentiment_vectors and face_vector.size == 60:
                    sentiment_vectors[sentiment_label].append(face_vector)
    except Exception:
        _dataset_centroids = {"gesture": {}, "sentiment": {}}
        return _dataset_centroids

    gesture_centroids = {
        label: np.mean(vectors, axis=0)
        for label, vectors in gesture_vectors.items()
        if vectors
    }
    sentiment_centroids = {
        label: np.mean(vectors, axis=0)
        for label, vectors in sentiment_vectors.items()
        if vectors
    }

    _dataset_centroids = {"gesture": gesture_centroids, "sentiment": sentiment_centroids}
    return _dataset_centroids


def _nearest_centroid_label(values, centroids):
    if not centroids:
        return None

    query = np.asarray(values, dtype=float).flatten()
    if query.size == 0:
        return None

    best_label = None
    best_distance = float("inf")
    for label, centroid in centroids.items():
        centroid_arr = np.asarray(centroid, dtype=float).flatten()
        if centroid_arr.size != query.size:
            continue
        distance = float(np.linalg.norm(query - centroid_arr))
        if distance < best_distance:
            best_distance = distance
            best_label = label

    return best_label


def _analyze_hand_pose(hand_landmarks, previous_hand_landmarks=None):
    points = _parse_hand_points(hand_landmarks)
    wrist = points[0]
    index_mcp = points[5]
    middle_mcp = points[9]

    scale = max(_point_distance(wrist, middle_mcp), _point_distance(wrist, index_mcp), 1e-6)
    valid = scale >= 0.03

    finger_scores = {
        "thumb": _point_distance(points[4], wrist) / max(_point_distance(points[2], wrist), 1e-6),
        "index": _point_distance(points[8], wrist) / max(_point_distance(points[6], wrist), 1e-6),
        "middle": _point_distance(points[12], wrist) / max(_point_distance(points[10], wrist), 1e-6),
        "ring": _point_distance(points[16], wrist) / max(_point_distance(points[14], wrist), 1e-6),
        "pinky": _point_distance(points[20], wrist) / max(_point_distance(points[18], wrist), 1e-6),
    }

    extended = {
        "thumb": finger_scores["thumb"] > 1.08,
        "index": finger_scores["index"] > 1.08 and points[8][1] < points[6][1] - 0.012 and points[8][1] < points[5][1] - 0.02,
        "middle": finger_scores["middle"] > 1.08 and points[12][1] < points[10][1] - 0.012 and points[12][1] < points[9][1] - 0.02,
        "ring": finger_scores["ring"] > 1.08 and points[16][1] < points[14][1] - 0.012 and points[16][1] < points[13][1] - 0.02,
        "pinky": finger_scores["pinky"] > 1.08 and points[20][1] < points[18][1] - 0.012 and points[20][1] < points[17][1] - 0.02,
    }
    open_count = sum(1 for value in extended.values() if value)
    curled_count = sum(1 for value in extended.values() if not value)

    motion = 0.0
    if previous_hand_landmarks is not None:
        previous_points = _parse_hand_points(previous_hand_landmarks)
        motion = float(np.mean(np.linalg.norm(points - previous_points, axis=1)))

    centroid_y = float(np.mean(points[:, 1]))
    pinch = 999.0 if not valid else _point_distance(points[4], points[8]) / scale
    spread = 0.0 if not valid else (_point_distance(points[8], points[20]) + _point_distance(points[5], points[17])) / (2 * scale)

    return {
        "points": points,
        "finger_scores": finger_scores,
        "extended": extended,
        "open_count": open_count,
        "curled_count": curled_count,
        "motion": motion,
        "centroid_y": centroid_y,
        "pinch": pinch,
        "spread": spread,
        "scale": scale,
        "valid": valid,
    }


def classify_gesture(hand_landmarks, hand_stats, face_expression=None, sentiment_hint=None, previous_hand_landmarks=None):
    """
    Rule-based gesture classification from hand landmark statistics.
    
    In production: Replace with LSTM classification
    
    Args:
        hand_stats (dict): Hand landmark statistics
    
    Returns:
        str: Classified gesture
    """
    hand_pose = _analyze_hand_pose(hand_landmarks, previous_hand_landmarks=previous_hand_landmarks)
    mean_val = hand_stats.get("mean", 0.0)
    adjusted_mean = mean_val

    if face_expression:
        brow_raise = float(face_expression.get("brow_raise", 0.0))
        eye_opening = float(face_expression.get("eye_opening", 0.0))
        mouth_opening = float(face_expression.get("mouth_opening", 0.0))
        smile_width = float(face_expression.get("smile_width", 0.0))
        expression_strength = float(face_expression.get("expression_strength", 0.0))

        if smile_width >= 0.015 or mouth_opening >= 0.004:
            adjusted_mean += 0.02
        elif brow_raise >= 0.008 or eye_opening >= 0.007:
            adjusted_mean += 0.01
        elif expression_strength > 0.08 and hand_pose.get("motion", 0.0) > 0.02:
            adjusted_mean -= 0.01

    if sentiment_hint == "happy":
        adjusted_mean += 0.01
    elif sentiment_hint == "angry":
        adjusted_mean -= 0.02
    elif sentiment_hint == "questioning" and hand_pose.get("open_count", 0) >= 3:
        adjusted_mean += 0.005

    adjusted_mean = max(0.0, min(1.0, adjusted_mean))

    # Prefer the trained temporal model when enough frames are available.
    model = _load_gesture_model()
    if model is not None:
        try:
            window_size = getattr(model, "window_size", 5)
            if len(_gesture_window) >= window_size:
                window_batch = [list(_gesture_window)[-window_size:]]
                idx = int(model.predict(window_batch)[0])
                if 0 <= idx < len(GESTURES):
                    return GESTURES[idx]
        except Exception:
            # On any model error, fall back to the rule-based classifier below.
            pass

    # Dataset centroid fallback for values outside the synthetic thresholds.
    centroids = _load_dataset_centroids().get("gesture", {})
    centroid_choice = _nearest_centroid_label(hand_stats.get("raw_vector", []), centroids)
    if centroid_choice:
        return centroid_choice

    # The synthetic dataset is primarily separated by the landmark mean, so use a compact
    # threshold-based classifier here instead of brittle pose heuristics.
    # Simplified mapping tuned for the reduced vocabulary (HELLO, YES, NO, BYE, GOOD, BAD)
    if adjusted_mean < 0.28:
        return "BAD"
    if adjusted_mean < 0.36:
        return "NO"
    if adjusted_mean < 0.46:
        return "YES"
    if adjusted_mean < 0.56:
        return "HELLO"
    if adjusted_mean < 0.66:
        return "GOOD"
    # Anything higher is treated as a farewell/bye variant
    return "BYE"


def classify_sentiment(face_stats, face_expression=None, hand_stats=None, hand_pose=None):
    """
    Rule-based sentiment detection from facial landmarks with hand-based fallback.
    
    Non-manual features (facial expressions, head position) are crucial for ISL.
    Falls back to hand motion patterns when face detection is unavailable.
    
    In production: Multi-task learning model
    
    Args:
        face_stats (dict): Facial landmark statistics
        face_expression (dict): Optional facial expression metrics
        hand_stats (dict): Optional hand landmark statistics for fallback
        hand_pose (dict): Optional hand pose analysis for fallback
    
    Returns:
        str: Detected sentiment
    """
    # Prefer direct facial expression cues when available.
    if face_expression:
        brow_raise = float(face_expression.get("brow_raise", 0.0))
        eye_opening = float(face_expression.get("eye_opening", 0.0))
        mouth_opening = float(face_expression.get("mouth_opening", 0.0))
        smile_width = float(face_expression.get("smile_width", 0.0))
        strength = float(face_expression.get("expression_strength", 0.0))

        # Debug: Print metrics to console
        import sys
        print(f"DEBUG SENTIMENT: brow_raise={brow_raise:.4f} eye_opening={eye_opening:.4f} mouth_opening={mouth_opening:.4f} smile_width={smile_width:.4f} strength={strength:.4f}", file=sys.stderr)

        # Check if we have any real expression data
        has_real_expression = (brow_raise > 0.001 or eye_opening > 0.001 or mouth_opening > 0.001 or smile_width > 0.001)
        
        if has_real_expression:
            # IMPROVED thresholds for better sentiment detection
            # Questioning: Raised eyebrows or raised eyes
            if brow_raise >= 0.008 or eye_opening >= 0.007:
                return "questioning"

            # Happy: Any smile or mouth opening
            if smile_width >= 0.015 or mouth_opening >= 0.004:
                return "happy"

            # Angry: Low smile + low eye opening + expression present
            if smile_width < 0.012 and eye_opening < 0.006 and strength > 0.08:
                return "angry"

            # Use face statistics as secondary signal
            range_val = face_stats.get("range", 0.5)
            if range_val > 0.20:
                return "happy" if smile_width > 0.008 else "questioning"

            return "neutral"

    # Fallback 1: Use dataset sentiment centroids when available.
    centroids = _load_dataset_centroids().get("sentiment", {})
    centroid_choice = _nearest_centroid_label(face_stats.get("raw_vector", []), centroids)
    if centroid_choice:
        return centroid_choice

    # If no centroid is available, fall back to prototype matching.
    prototype_sentiment = _nearest_prototype(face_stats, SENTIMENT_PROTOTYPES)
    if prototype_sentiment:
        return prototype_sentiment

    # Fallback 2: Use hand motion patterns when face data unavailable
    if hand_pose:
        motion = hand_pose.get("motion", 0.0)
        open_count = hand_pose.get("open_count", 0)
        
        # Rapid motion suggests questioning or emphasis
        if motion > 0.025:
            return "questioning"
        
        # Fist (open_count=0) with no motion suggests neutral/angry
        if open_count == 0 and motion < 0.012:
            return "angry"
        
        # Open hand with stable position suggests happy/neutral
        if open_count >= 4:
            return "happy"
    
    # Ultimate fallback
    return "neutral"


def classify_sentence_type(hand_stats, face_stats):
    """
    Detect sentence type based on combined hand + face patterns.
    
    ISL has distinct non-manual markers:
    - Questions: raised eyebrows, head tilt
    - Emphasis: repeated gestures, intense facial expressions
    
    Args:
        hand_stats (dict): Hand statistics
        face_stats (dict): Facial statistics
    
    Returns:
        str: Sentence type (statement, question, emphasis)
    """
    # Multi-modal fusion: combine hand + face features
    combined_range = hand_stats.get("range", 0) + face_stats.get("range", 0)
    
    if combined_range > 0.8:
        return "emphasis"
    elif face_stats.get("std", 0) > 0.12:
        return "question"
    else:
        return "statement"


def predict(hand_landmarks, face_landmarks, face_expression=None):
    """
    Main inference function: Multi-modal gesture + sentiment + grammar prediction.
    
    ARCHITECTURE:
    - Input: hand_landmarks (63 dims) + face_landmarks (60 dims)
    - Process: Extract features → classify gesture → classify sentiment → detect sentence type
    - Output: {gesture, sentiment, sentence_type, confidence}
    
    Args:
        hand_landmarks (list): 21 hand joints × 3 (x,y,z) = 63 dims
        face_landmarks (list): 20 face regions × 3 (x,y,z) = 60 dims
    
    Returns:
        dict: Predictions with gesture, sentiment, sentence_type, and confidence score
    """
    
    global _previous_hand, _previous_face

    previous_hand = _previous_hand
    previous_face = _previous_face

    # Feature extraction and temporal feature building
    hand_stats = extract_hand_statistics(hand_landmarks)
    face_stats = extract_face_statistics(face_landmarks)
    gesture_features = build_gesture_feature_vector(
        hand_landmarks,
        face_landmarks,
        previous_hand_landmarks=previous_hand,
        previous_face_landmarks=previous_face,
    )
    _gesture_window.append(gesture_features)
    
    # Analyze hand pose for better sentiment classification
    hand_pose = _analyze_hand_pose(hand_landmarks, previous_hand_landmarks=previous_hand)
    
    # Multi-modal classification
    sentiment = classify_sentiment(
        face_stats, 
        face_expression=face_expression,
        hand_stats=hand_stats,
        hand_pose=hand_pose
    )
    gesture = classify_gesture(
        hand_landmarks,
        hand_stats,
        face_expression=face_expression,
        sentiment_hint=sentiment,
        previous_hand_landmarks=previous_hand,
    )
    sentence_type = classify_sentence_type(hand_stats, face_stats)

    # Temporal smoothing over the most recent gesture predictions.
    _recent_gesture_predictions.append(gesture)
    if len(_recent_gesture_predictions) >= 3:
        counts = {name: _recent_gesture_predictions.count(name) for name in set(_recent_gesture_predictions)}
        gesture = max(counts, key=counts.get)
    
    # Update temporal memory after all comparisons for this frame are complete.
    _previous_hand = list(hand_landmarks) if hand_landmarks else None
    _previous_face = list(face_landmarks) if face_landmarks else None
    
    # Deterministic confidence proxy from feature stability
    motion_stats = summarize_vector(gesture_features)
    expression_strength = float((face_expression or {}).get("expression_strength", 0.0))
    confidence = 0.58 + min(
        0.35,
        hand_stats.get("std", 0.0)
        + (face_stats.get("std", 0.0) * 0.35)
        + (motion_stats["std"] * 0.25)
        + (expression_strength * 0.08),
    )
    
    return {
        "gesture": gesture,
        "sentiment": sentiment,
        "sentence_type": sentence_type,
        "confidence": round(float(max(0.5, min(0.95, confidence))), 3),
        "timestamp": None  # Will be set by backend
    }
