# Second Project Review

## Review Summary (March 2026)
This review captures the progress completed after the first review, with focus on stability, usability, and demo-readiness.

## Progress Completed

### 1) Runtime and Integration
- Verified backend and frontend services run successfully together.
- Confirmed health checks for:
  - Backend: `http://localhost:8000/docs`
  - Frontend: `http://localhost:8080`

### 2) PDF Export Fix
- Fixed **Save PDF** behavior in frontend export flow.
- Updated popup-print handling to improve browser compatibility:
  - Print now triggers only after popup content is loaded.
  - Popup closes after print flow completes.
- Added cache-busting script version updates to ensure latest frontend logic loads.

### 3) Detection Quality Improvements
- Removed random-feeling detection behavior by improving inference flow.
- Enforced rule: prediction runs only when a **real hand sign** is present.
- Added hand/face presence signaling from frontend to backend:
  - `hand_detected`
  - `face_detected`
- If face is not detected, sentiment is safely defaulted to neutral.

### 4) Deterministic Model Output
- Reworked dummy model gesture selection to be deterministic (no random class jumps).
- Reworked confidence generation to deterministic bounded logic.
- Result: more stable and repeatable output during demonstrations.

### 5) Sign Guide Mode (Demo Support)
- Added a dedicated **Sign Guide Mode** panel in UI.
- Added target sign selector for supported vocabulary:
  - HELLO, THANK_YOU, YES, NO, GOOD, BAD, WATER, FOOD, HAPPY, SAD
- Added sign instruction text for each target.
- Added live match feedback:
  - Matched target
  - Detected sign differs from selected target
  - Waiting when no hand is visible

### 6) 1-Minute Auto Capture and Save
- Implemented automatic 1-minute capture session triggered by **Start Translation**.
- Captures and saves records including:
  - Sentence
  - Tone
  - Grammar (sentence type)
  - Sentiment
  - Timestamp
- Auto-downloads a report at end of 1-minute window.
- If user stops early, captured records are saved up to that point.

### 7) Proper Sentence Capture (Stability Rules)
- Improved capture quality to avoid noisy frame-by-frame sentence logging.
- Added sentence stability filtering before recording:
  - Requires consistent sentence for a short duration.
  - Skips low-confidence and placeholder outputs.
- Added report summary field:
  - **Primary Sentence** (most frequent stable sentence captured)

## Files Updated in This Review
- `frontend/app.js`
- `frontend/index.html`
- `frontend/styles.css`
- `backend/main.py`
- `backend/dummy_model.py`

## Current Status
- ✅ App runs end-to-end.
- ✅ Detection is more stable and less random.
- ✅ Guide mode is available for presentation/demo.
- ✅ 1-minute capture report with sentence, tone, grammar, sentiment is implemented.
- ✅ Sentence capture quality improved with stability checks.

## Next Suggested Steps
- Replace dummy classifier with trained temporal model (LSTM/Transformer).
- Add per-sign confidence smoothing and debounce controls in UI.
- Add CSV/PDF export options for captured reports.
- Add small benchmark script for accuracy/latency validation before final viva.
