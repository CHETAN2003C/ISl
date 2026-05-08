import time
import requests
import json

URL = "http://localhost:8000/predict"

cases = [
    ("expect_BAD", 0.26),
    ("expect_YES", 0.40),
    ("expect_BYE", 0.70),
]

# Wait for server
for attempt in range(12):
    try:
        r = requests.get("http://localhost:8000")
        if r.status_code == 200:
            break
    except Exception:
        pass
    time.sleep(1)
else:
    print("Server not available after waiting")
    raise SystemExit(1)

for name, mean_val in cases:
    hand = [float(mean_val) for _ in range(63)]
    face = [0.0 for _ in range(60)]
    payload = {
        "hand_landmarks": hand,
        "face_landmarks": face,
        "face_expression": None
    }
    try:
        r = requests.post(URL, json=payload, timeout=5)
        print(name, r.status_code, r.text)
    except Exception as e:
        print(name, "request failed:", e)
