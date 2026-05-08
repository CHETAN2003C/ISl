"""
Feature engineering helpers for the ISL translator.

The backend receives frame-level hand and face landmarks. These helpers
normalize the raw landmarks and build lightweight motion features so the
gesture classifier can work with short temporal windows.
"""

from __future__ import annotations

from typing import Iterable, List, Sequence

import numpy as np


def _to_float_array(values: Sequence[float], expected_len: int | None = None) -> np.ndarray:
    array = np.asarray(list(values), dtype=float).flatten()
    if expected_len is not None and array.size != expected_len:
        raise ValueError(f"Expected {expected_len} values, got {array.size}")
    return array


def normalize_landmarks(values: Sequence[float], expected_len: int | None = None) -> np.ndarray:
    """Center and scale a landmark vector to reduce translation bias."""
    array = _to_float_array(values, expected_len=expected_len)
    if array.size == 0:
        return array

    centered = array - float(np.mean(array))
    scale = float(np.max(np.abs(centered)))
    if scale < 1e-8:
        return centered
    return centered / scale


def frame_deltas(current: Sequence[float], previous: Sequence[float] | None) -> np.ndarray:
    """Compute per-coordinate motion from the previous frame."""
    current_arr = _to_float_array(current)
    if previous is None:
        return np.zeros_like(current_arr)
    previous_arr = _to_float_array(previous)
    if previous_arr.size != current_arr.size:
        return np.zeros_like(current_arr)
    return current_arr - previous_arr


def summarize_vector(values: Sequence[float]) -> dict:
    array = _to_float_array(values)
    if array.size == 0:
        return {"mean": 0.0, "std": 0.0, "range": 0.0, "energy": 0.0}
    return {
        "mean": float(np.mean(array)),
        "std": float(np.std(array)),
        "range": float(np.max(array) - np.min(array)),
        "energy": float(np.mean(np.square(array))),
    }


def build_gesture_feature_vector(
    hand_landmarks: Sequence[float],
    face_landmarks: Sequence[float] | None = None,
    previous_hand_landmarks: Sequence[float] | None = None,
    previous_face_landmarks: Sequence[float] | None = None,
) -> np.ndarray:
    """Build a compact feature vector for gesture and stability classification."""
    hand_raw = _to_float_array(hand_landmarks, expected_len=63)
    face_raw = _to_float_array(face_landmarks or [], expected_len=60) if face_landmarks else np.zeros(60, dtype=float)

    hand_norm = normalize_landmarks(hand_raw)
    face_norm = normalize_landmarks(face_raw) if face_landmarks else np.zeros_like(face_raw)
    hand_motion = frame_deltas(hand_raw, previous_hand_landmarks)
    face_motion = frame_deltas(face_raw, previous_face_landmarks) if face_landmarks else np.zeros_like(face_raw)

    hand_stats = summarize_vector(hand_raw)
    face_stats = summarize_vector(face_raw)
    motion_stats = summarize_vector(hand_motion)

    feature_parts: List[np.ndarray] = [
        hand_raw,
        hand_norm,
        hand_motion,
        face_raw,
        face_norm,
        face_motion,
        np.asarray([
            hand_stats["mean"],
            hand_stats["std"],
            hand_stats["range"],
            hand_stats["energy"],
            face_stats["mean"],
            face_stats["std"],
            face_stats["range"],
            face_stats["energy"],
            motion_stats["mean"],
            motion_stats["std"],
            motion_stats["range"],
            motion_stats["energy"],
        ], dtype=float),
    ]

    return np.concatenate(feature_parts)
