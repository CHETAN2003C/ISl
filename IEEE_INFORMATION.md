# IEEE Paper Support Notes – ISL Multimodal Translator

## 1. Suggested Paper Title Options
1. Multi-Modal Indian Sign Language Translation Using Hand-Face Landmark Fusion with Grammar-Aware Text Generation
2. Real-Time ISL Translation Prototype with Non-Manual Feature Integration and Rule-Guided Sentence Formation
3. A FastAPI-WebSocket Framework for Multi-Modal ISL-to-Text Translation with Sentiment and Sentence-Type Awareness

## 2. Ready-to-Use Abstract (Edit as Needed)
Indian Sign Language (ISL) translation requires modeling both manual and non-manual cues for meaningful interpretation. This work presents a real-time, web-based prototype that combines hand landmark features with facial expression features to produce gesture labels, sentiment states, and sentence-type predictions, followed by grammar-aware text generation. The frontend captures webcam frames and extracts landmarks using MediaPipe Hands and Face Landmarker, while a FastAPI backend performs multi-modal inference through a deterministic rule-based classifier. The system processes a 123-dimensional fused feature vector (63 hand + 60 face features) and supports streaming inference via WebSocket communication. To improve reliability in live demonstrations, the pipeline enforces hand-presence gating, face-presence signaling, deterministic output behavior, and stability-based sentence capture for one-minute session reporting. The prototype currently supports 10 gesture classes, 4 sentiment classes, and 3 sentence types, with real-time display of confidence and inference metrics. Although the current model is rule-based and intended for academic prototyping, the architecture is modular and directly extensible to temporal deep learning models such as LSTM or Transformer networks. This work demonstrates a reproducible baseline for ISL multi-modal translation research and provides a practical framework for future data-driven improvements.

## 3. IEEE Index Terms
Indian Sign Language, Multi-Modal Fusion, Human-Computer Interaction, Sign Language Translation, MediaPipe, FastAPI, Real-Time Inference, Sentiment Detection, Grammar-Aware Generation.

## 4. Problem Statement
ISL understanding depends on both:
- Manual features (hand shape, orientation, movement)
- Non-manual features (facial expression, eyebrow/mouth patterns, head context)

Most simplified prototypes ignore non-manual signals and linguistic structure, producing incomplete translations. This project addresses that gap through hand-face fusion and grammar-aware output generation in real time.

## 5. Objectives
- Build a real-time ISL translation pipeline from webcam input.
- Fuse hand and face landmark features into a single representation.
- Predict gesture, sentiment, and sentence type jointly.
- Generate grammar-aware English text from model outputs.
- Support low-friction deployment via browser frontend + Python backend.
- Maintain demo reliability through deterministic and stability-based logic.

## 6. Main Contributions
- End-to-end real-time architecture (frontend landmark extraction + backend inference).
- Multi-modal feature fusion with explicit hand and face processing.
- Rule-based grammar mapping for sentence-type-aware output.
- Deterministic classifier behavior (reduced random jumps during live use).
- Sign Guide Mode for controlled demo and repeatability.
- 1-minute auto-capture report containing sentence, tone, grammar, sentiment, and timestamp.
- Stability-based sentence logging to reduce frame-level noise.

## 7. System Architecture

### 7.1 Frontend (HTML/CSS/JavaScript)
- Webcam capture: WebRTC (`getUserMedia`)
- Landmark extraction: MediaPipe Hands + Face Landmarker
- Visualization: Canvas overlay
- Transport: WebSocket to backend
- UI modules: prediction panel, metrics, sign guide, export/capture controls

### 7.2 Backend (FastAPI)
- REST endpoints: `/`, `/model_info`, `/predict`, `/batch_predict`
- Streaming endpoint: `WS /ws`
- Core modules:
  - `dummy_model.py` (gesture/sentiment/sentence-type inference)
  - `grammar_rules.py` (text generation)
  - `main.py` (API and WebSocket server)

### 7.3 Feature Representation
- Hand landmarks: 21 keypoints × 3 = 63 dimensions
- Face landmarks: 20 selected regions × 3 = 60 dimensions
- Fused vector: 123 dimensions

## 8. Methodology
1. Capture video frame.
2. Detect hand and face landmarks.
3. Normalize and flatten landmarks into fixed-length vectors.
4. Enforce hand-presence gating before inference.
5. Send features over WebSocket.
6. Backend performs deterministic multi-modal rule-based inference.
7. Apply grammar-aware text generation.
8. Return gesture, sentiment, sentence type, confidence, translation.
9. Apply stability filtering for sentence capture/reporting.

## 9. Gesture and Output Classes

### 9.1 Gesture Classes (10)
HELLO, THANK_YOU, YES, NO, GOOD, BAD, WATER, FOOD, HAPPY, SAD

### 9.2 Sentiment Classes (4)
neutral, happy, angry, questioning

### 9.3 Sentence Types (3)
statement, question, emphasis

## 10. Dataset Information
- Current dataset: synthetic CSV generated for prototype testing.
- Approximate size: 1,000 samples.
- Fields: gesture label, sentiment label, sentence type, hand landmarks, face landmarks.
- Purpose: pipeline validation and integration testing.

## 11. Reliability Improvements (Second Review)
- PDF export compatibility fix (print after popup load).
- Detection now gated by actual hand presence.
- Hand/face detection flags transmitted to backend.
- Deterministic inference behavior (removed random jumps).
- Guide mode for target-sign matching.
- 1-minute auto-capture report.
- Sentence capture stability filter + primary sentence summary.

## 12. Experimental Section Template (Fill with Your Measurements)

### 12.1 Setup
- OS: Windows
- Backend: Python 3.11 + FastAPI
- Frontend: Browser-based JS + MediaPipe
- Camera: [ADD DEVICE DETAILS]
- CPU/GPU: [ADD HARDWARE]

### 12.2 Evaluation Metrics
- End-to-end latency per frame (ms)
- Effective FPS
- Gesture agreement rate on controlled test set (%)
- Sentiment agreement rate (%)
- Sentence stability acceptance rate (%)
- Session capture completeness (% sessions with valid output)

### 12.3 Protocol
- Use controlled lighting and fixed camera distance.
- Run N sessions per gesture (recommend N>=20).
- Record confusion patterns across gestures.
- Compare with and without face visibility.

### 12.4 Results Table Template
| Metric | Value | Notes |
|---|---:|---|
| Avg inference latency (ms) | TBD | Measure over 500 frames |
| Avg effective FPS | TBD | End-to-end pipeline |
| Gesture agreement (%) | TBD | Controlled guide-mode test |
| Sentiment agreement (%) | TBD | Face-visible sessions |
| Capture success rate (%) | TBD | 1-minute auto-capture |

## 13. Limitations (State Clearly in Paper)
- Current inference is rule-based, not learned from real ISL video corpus.
- No temporal sequence model yet (frame-wise approximation).
- Synthetic dataset does not represent full real-world signer variability.
- Vocabulary is limited to 10 gesture classes in prototype stage.

## 14. Future Work
- Collect real, diverse ISL video dataset with signer annotations.
- Introduce temporal modeling (LSTM/Transformer/TCN).
- Add multi-task learning with shared encoder and task-specific heads.
- Expand vocabulary and contextual sentence generation.
- Add standardized benchmarking protocol and statistical significance tests.

## 15. Reproducibility Checklist
- Codebase includes modular frontend/backend split.
- Dependencies pinned in `backend/requirements.txt`.
- API documented via FastAPI docs endpoint.
- Synthetic dataset generator available.
- Run instructions in README and setup guides.

## 16. IEEE Paper Structure You Can Follow
1. Introduction
2. Related Work
3. Proposed System
4. Methodology
5. Experimental Setup
6. Results and Discussion
7. Limitations and Threats to Validity
8. Conclusion and Future Work
9. References

## 17. Suggested Figures for Paper
- Figure 1: End-to-end system architecture diagram
- Figure 2: Frontend processing and landmark extraction workflow
- Figure 3: Backend inference + grammar generation pipeline
- Figure 4: Example UI outputs (gesture/sentiment/sentence type)
- Figure 5: Capture stability filtering logic

## 18. Suggested Tables
- Table 1: Class labels (gesture/sentiment/sentence type)
- Table 2: Feature dimensions and modality breakdown
- Table 3: Runtime metrics and latency
- Table 4: Error/edge-case behavior and handling

## 19. Reference Starters (Replace/Expand for Final Submission)
- MediaPipe documentation and task API references.
- FastAPI official documentation.
- Recent ISL translation papers (gesture-only vs multimodal comparisons).
- Multi-task learning and sequence modeling references for sign language.

---

## Quick Note for Final IEEE Draft
Use this file as technical source material. For the final IEEE paper, add measured experimental values, comparison with at least 2-3 related papers, and properly formatted bibliography entries (IEEE citation style).
