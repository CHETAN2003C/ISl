from dummy_model import predict

# Simple hand vector and face landmarks
hand = [0.45 for _ in range(63)]
face = [0.0 for _ in range(60)]

face_expr = {
    "brow_raise": 0.01,
    "eye_opening": 0.01,
    "mouth_opening": 0.005,
    "smile_width": 0.02,
    "expression_strength": 0.18,
}

print("Predict with face expression:")
print(predict(hand, face, face_expr))

print("Predict without face expression:")
print(predict(hand, face, None))
