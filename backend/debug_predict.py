from dummy_model import predict

cases = [
    ("expect_BAD", 0.26),
    ("expect_YES", 0.40),
    ("expect_BYE", 0.70),
]

for name, mean_val in cases:
    hand = [float(mean_val) for _ in range(63)]
    face = [0.0 for _ in range(60)]
    result = predict(hand, face, face_expression=None)
    print(name, '->', result)
