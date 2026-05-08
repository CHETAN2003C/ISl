from dummy_model import extract_hand_statistics, classify_gesture

cases = [
    ("expect_BAD", 0.26),
    ("expect_YES", 0.40),
    ("expect_BYE", 0.70),
]

for name, mean_val in cases:
    hand = [float(mean_val) for _ in range(63)]
    stats = extract_hand_statistics(hand)
    gesture = classify_gesture(hand, stats, face_expression=None, sentiment_hint=None, previous_hand_landmarks=None)
    print(name, 'mean', stats['mean'], '->', gesture)
