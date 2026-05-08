"""
Simple temporal gesture model utilities.

This keeps the model lightweight and dependency-free while still using a
short temporal window for more stable gesture recognition.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np


class SimpleKNNClassifier:
    def __init__(self, k: int = 5):
        self.k = k
        self.X: np.ndarray | None = None
        self.y: np.ndarray | None = None

    def fit(self, X: Sequence[Sequence[float]], y: Sequence[int]):
        self.X = np.asarray(X, dtype=float)
        self.y = np.asarray(y, dtype=int)
        return self

    def predict(self, Xq: Sequence[Sequence[float]]) -> np.ndarray:
        if self.X is None or self.y is None:
            raise ValueError("Classifier has not been trained")

        queries = np.asarray(Xq, dtype=float)
        predictions = []
        for query in queries:
            distances = np.linalg.norm(self.X - query, axis=1)
            nearest = np.argsort(distances)[: self.k]
            labels = self.y[nearest]
            values, counts = np.unique(labels, return_counts=True)
            predictions.append(int(values[np.argmax(counts)]))
        return np.asarray(predictions, dtype=int)


@dataclass
class TemporalGestureModel:
    """A windowed classifier over flattened frame sequences."""

    window_size: int = 5
    classifier: SimpleKNNClassifier | None = None

    def fit(self, sequences: Sequence[Sequence[Sequence[float]]], labels: Sequence[int]):
        flattened = [np.asarray(sequence, dtype=float).reshape(-1) for sequence in sequences]
        self.classifier = SimpleKNNClassifier(k=5).fit(flattened, labels)
        return self

    def predict(self, sequence_batch: Sequence[Sequence[Sequence[float]]]) -> np.ndarray:
        if self.classifier is None:
            raise ValueError("Temporal model has not been trained")
        flattened = [np.asarray(sequence, dtype=float).reshape(-1) for sequence in sequence_batch]
        return self.classifier.predict(flattened)
