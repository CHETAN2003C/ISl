# ISL Multimodal Translator Architecture

## System Overview

This document describes the architecture, design choices, and technical implementation of the Multi-Modal Indian Sign Language (ISL) Translator prototype.

---

## 1. System Architecture

### High-Level Data Flow

```
┌──────────────────┐
│   FRONTEND       │
│   (React/HTML5)  │
├──────────────────┤
│ - Webcam Capture │
│ - MediaPipe      │
│   Hands + Face   │
│ - Landmark       │
│   Extraction     │
└────────┬─────────┘
         │ (WebSocket)
         │ hand_landmarks[] + face_landmarks[]
         ↓
┌──────────────────┐
│   BACKEND        │
│   (FastAPI)      │
├──────────────────┤
│ - Multi-Modal    │
│   Feature Fusion │
│ - Dummy Model    │
│   Inference      │
│ - Grammar Rules  │
└────────┬─────────┘
         │ (JSON)
         │ {gesture, sentiment, sentence_type, translation}
         ↓
┌──────────────────┐
│   FRONTEND       │
│   Output Display │
├──────────────────┤
│ - Translation    │
│ - Sentiment      │
│ - Sentence Type  │
│ - Confidence     │
└──────────────────┘
```

### Component Breakdown

#### 1. Frontend (HTML5 + JavaScript)
- **Responsibility**: Real-time landmark capture and visualization
- **Technologies**:
  - WebRTC (`getUserMedia`) for webcam access
  - MediaPipe Hands for 21-point hand skeleton
  - MediaPipe Face Mesh for facial landmarks
  - HTML5 Canvas for visualization
  - WebSocket for real-time backend communication
  
- **Key Functions**:
  - `processFrame()`: Main loop for landmark detection
  - `extractLandmarks()`: Convert MediaPipe output to feature vectors
  - `drawLandmarks()`: Visualize skeleton on canvas

#### 2. Backend (FastAPI + Python)
- **Responsibility**: Multi-modal inference and grammar processing
- **Modules**:
  - `dummy_model.py`: Feature extraction + classification logic
  - `grammar_rules.py`: ISL → English text generation
  - `main.py`: FastAPI server with WebSocket support
  
- **Key Endpoints**:
  - `POST /predict`: Single-frame prediction
  - `POST /batch_predict`: Multi-frame batch processing
  - `WS /ws`: WebSocket for streaming inference
  - `GET /model_info`: Model metadata

#### 3. Dataset (Synthetic)
- **Format**: CSV with 1000 samples
- **Schema**: gesture_label, sentiment, sentence_type, hand_landmarks[], face_landmarks[]
- **Purpose**: Safe testing environment for pipeline development

---

## 2. Multi-Modal Architecture

### Input Representation

**Hand Landmarks** (Manual Features)
- 21 hand keypoints (palm + fingers)
- 3D coordinates: (x, y, z) normalized to [0, 1]
- Flattened to 63-dimensional vector
- Represents hand shape and position

**Facial Landmarks** (Non-Manual Features)
- Key regions: eyebrows, eyes, mouth
- ~20 selected regions from MediaPipe Face Mesh (468 total)
- 3D coordinates: (x, y, z) normalized to [0, 1]
- Flattened to 60-dimensional vector
- Represents emotional context and grammatical markers

**Combined Feature Vector**
```
x = [hand_landmarks (63 dims) || face_landmarks (60 dims)]
     = 123-dimensional multi-modal feature vector
```

### Feature Fusion Strategy

**Current Approach (Rule-Based)**
```
1. Extract hand statistics (mean, std, range)
2. Extract face statistics (mean, std, range)
3. Apply independent classifiers:
   - Gesture ← hand_stats
   - Sentiment ← face_stats
   - Sentence Type ← combined_stats
4. Format output with grammar rules
```

**Future Approach (Learned Fusion)**
```
1. Pass combined feature vector to neural network
2. Shared layers learn joint hand-face interactions
3. Multi-task heads:
   ├── Gesture Head (softmax over 10 classes)
   ├── Sentiment Head (softmax over 4 classes)
   └── Sentence Type Head (softmax over 3 classes)
```

---

## 3. ISL Grammar & Linguistic Modeling

### ISL Grammatical Characteristics

1. **Word Order**: Subject-Object-Verb (SOV) unlike English (SVO)
   - English: "I give water"
   - ISL: "I water give" (gesture sequence)

2. **Non-Manual Markers**: Facial expressions convey grammatical meaning
   - **Questions**: Raised eyebrows + head tilt
   - **Emphasis**: Intense facial expression + repeated gesture
   - **Negation**: Head shake
   - **Emotion**: Smile (happy), frown (sad)

3. **Temporal Dynamics**: ISL is inherently sequence-based
   - Velocity and acceleration of hand movement matter
   - Sustained vs. repeated movements have different meanings
   - Requires temporal models (LSTM/Transformer)

### Current Grammar Implementation

**Rule-Based Text Generation** (Prototype)
```python
def apply_isl_grammar(gesture, sentence_type, sentiment):
    translation = GESTURE_VOCABULARY[gesture]
    
    if sentence_type == "question":
        return f"{translation}?"
    elif sentence_type == "emphasis":
        return f"{translation}! {translation}!"
    else:
        return f"{translation}."
```

**Why This Works for Prototype**:
- Demonstrates ISL → English mapping
- Easy to explain in viva
- Modular and testable
- Clear placeholder for Seq2Seq model

### Future Grammar Model

**Sequence-to-Sequence Architecture**
```
Encoder (Transformer):
  Input: Gesture sequence + confidence scores
  
Decoder (Transformer):
  Output: English sentence with proper grammar
  
Example:
  Input: [HELLO, THANK_YOU, YES]
  Output: "Hello. Thank you. Yes."
```

---

## 4. Sentiment & Emotion Detection

### Why It Matters in ISL

ISL relies heavily on **non-manual features** (facial expressions, head position):
- Eyebrow position: raised (question/emphasis), lowered (negation)
- Mouth shape: open (emphasis/question), closed (neutral)
- Head tilt: left/right (negation/emphasis)
- Body lean: forward (emphasis), backward (negation)

### Current Implementation

**Dummy Sentiment Classification**
```python
def classify_sentiment(face_stats):
    if face_stats['std'] > 0.15:
        return "happy"      # High variance = expressive
    elif face_stats['range'] > 0.5:
        return "questioning"  # Large range = raised features
    else:
        return "neutral"    # Low variance = stable expression
```

### Future Implementation

**Multi-Task Learning**
- Share feature extraction across tasks
- Separate softmax heads for each emotion
- Reduces training data requirements
- Improves generalization

---

## 5. Sentence Type Detection

**Statement**: Normal hand movement, neutral face
- Example: "I like water"
- Grammar: Declarative with period

**Question**: Raised eyebrows, head tilt, higher hand position
- Example: "Do you like water?"
- Grammar: Question with question mark, may invert word order

**Emphasis**: Repeated gesture, intense facial expression, larger movement
- Example: "I REALLY like water!"
- Grammar: Emphatic with exclamation mark

### Implementation

```python
def classify_sentence_type(hand_stats, face_stats):
    combined_range = hand_stats['range'] + face_stats['range']
    
    if combined_range > 0.8:
        return "emphasis"
    elif face_stats['std'] > 0.12:
        return "question"
    else:
        return "statement"
```

---

## 6. Dataset & Training Pipeline

### Dummy Dataset Generation

**Purpose**: 
- Test complete pipeline without real data
- Validate feature engineering
- Benchmark model architecture choices

**Schema**:
```csv
gesture_label,sentiment,sentence_type,hand_landmarks[],face_landmarks[]
HELLO,neutral,statement,"[0.5, 0.4, 0.6, ...]","[0.3, 0.5, 0.2, ...]"
...
```

**Generation Logic**:
- 10 gestures × 100 samples = 1,000 samples
- Gesture-specific landmark distributions (gesture patterns)
- Balanced sentiment distribution
- Realistic noise patterns

### Real Dataset (Future)

**Capture Pipeline**:
1. User performs ISL gesture in front of webcam
2. Extract landmarks using MediaPipe (background process)
3. Manual annotation: gesture label, sentiment, sentence type
4. Store as labeled dataset

**Estimated Requirements**:
- 50+ gestures for production system
- 100-500 samples per gesture
- 5-10 signers for generalization
- ~50,000 total samples for robust training

---

## 7. ML Model Roadmap

### Stage 1: Dummy Classification (Current)
- **Model**: Rule-based logic
- **Accuracy**: N/A (not trained)
- **Purpose**: Architecture validation

### Stage 2: Simple LSTM (Recommended Next)
```
Architecture:
  Input: 123-dim feature vector
  → LSTM(128 units)
  → Dense(64)
  → Dropout(0.3)
  → Dense(10 + 4 + 3)  # gesture + sentiment + sentence
  → Softmax
  
Advantages:
  - Captures temporal sequences
  - Relatively simple to implement
  - Good for short-term dependencies
```

### Stage 3: Transformer (Research Grade)
```
Architecture:
  Input: Sequence of 123-dim vectors
  → Multi-Head Attention (8 heads)
  → Feed-Forward
  → Layer Normalization
  → Multi-task output heads
  
Advantages:
  - Better long-range dependencies
  - Parallelizable training
  - State-of-the-art performance
```

### Stage 4: Multi-Task Learning
```
Shared Layers:
  Input → Conv1D → LSTM → Dense(128)
  
Task Heads:
  ├── Gesture: Dense(10) → Softmax
  ├── Sentiment: Dense(4) → Softmax
  └── Sentence Type: Dense(3) → Softmax
  
Loss: Combined_Loss = loss_gesture + loss_sentiment + loss_sentence_type
```

---

## 8. System Implementation Details

### Frontend Landmark Extraction

**MediaPipe Hands**:
- 21 landmarks per hand
- Automatically detects multiple hands
- Returns normalized coordinates (0-1)
- Z-axis for depth estimation

**MediaPipe Face Mesh**:
- 468 facial landmarks
- We select key regions: eyebrows, eyes, mouth, face contour
- Critical for non-manual markers

**Normalization**:
```python
def normalize_landmarks(landmarks, width, height):
    return {
        'x': landmark.x,  # Already 0-1
        'y': landmark.y,  # Already 0-1
        'z': landmark.z   # Depth (often unavailable)
    }
```

### Backend Inference Pipeline

```python
@app.websocket("/ws")
async def websocket_endpoint(websocket):
    while True:
        # 1. Receive landmarks
        data = await websocket.receive_text()
        
        # 2. Extract features
        hand_stats = extract_hand_statistics(data['hand_landmarks'])
        face_stats = extract_face_statistics(data['face_landmarks'])
        
        # 3. Classify
        result = predict(hand_landmarks, face_landmarks)
        
        # 4. Apply grammar
        translation = apply_isl_grammar(result['gesture'], result['sentence_type'])
        
        # 5. Send response
        await websocket.send_json({
            'gesture': result['gesture'],
            'sentiment': result['sentiment'],
            'translation': translation,
            'confidence': result['confidence']
        })
```

---

## 9. Real-Time Performance Considerations

### Latency Budget (Target: 33ms @ 30 FPS)
- **MediaPipe Inference**: ~15-20ms
- **Feature Extraction**: ~1-2ms
- **Backend Prediction**: ~5-10ms
- **Network Round-Trip**: ~10-20ms
- **Total**: ~30-50ms ✓ Acceptable

### Optimization Strategies
1. **Frontend**: Use GPU-accelerated MediaPipe (already in browser)
2. **Backend**: Cache model in memory (FastAPI startup)
3. **Communication**: Use binary format (MessagePack) instead of JSON (future)
4. **Inference**: Batch multiple frames if latency permits

---

## 10. Extensibility Design

### Adding New Gestures
```python
# 1. Update GESTURES in dummy_model.py
GESTURES = ["HELLO", "THANK_YOU", "YES", "NO", "WATER", "FOOD", "HAPPY", "SAD", "NEW_GESTURE"]

# 2. Add gesture pattern in dataset_generator.py
gesture_patterns = {
    ...
    "NEW_GESTURE": {"mean": 0.5, "std": 0.1}
}

# 3. Add to vocabulary in grammar_rules.py
GESTURE_VOCABULARY = {
    ...
    "NEW_GESTURE": "English translation"
}

# 4. Regenerate dataset
python dataset_generator.py
```

### Adding New Sentiments
```python
# 1. Update SENTIMENTS
SENTIMENTS = ["neutral", "happy", "angry", "questioning", "sad", "confused"]

# 2. Add sentiment pattern
sentiment_patterns = {
    ...
    "confused": {"mean": 0.4, "std": 0.2}
}

# 3. Update sentiment modifiers
SENTIMENT_MODIFIERS = {
    ...
    "confused": " (confused)"
}
```

### Swapping Dummy Model for Real Model
```python
# backend/main.py - Replace dummy_model.predict()

# Old:
from dummy_model import predict

# New:
from real_model import LSTMModel
model = LSTMModel.load('models/isl_translator_v1.h5')

def predict(hand_landmarks, face_landmarks):
    features = np.concatenate([hand_landmarks, face_landmarks])
    output = model.predict(features)
    return format_output(output)
```

---

## 11. Viva Explanation Structure

### Key Points to Explain

1. **Multi-Modal Fusion**: 
   - Why combine hands + face?
   - How are they fused?
   - What does each modality capture?

2. **Grammar Awareness**:
   - ISL word order differences
   - Non-manual markers
   - Rule-based vs. learned grammar

3. **Real-Time Processing**:
   - WebRTC for webcam
   - MediaPipe for landmark extraction
   - WebSocket for low-latency communication

4. **Future Extensions**:
   - Mention LSTM/Transformer architectures
   - Explain multi-task learning benefits
   - Discuss dataset requirements

5. **System Architecture**:
   - Separation of concerns (frontend/backend)
   - Modularity for extension
   - Dummy → real model transition

---

## 12. References

### MediaPipe Documentation
- https://mediapipe.dev/
- Hand Landmarks: https://mediapipe.dev/solutions/hands
- Face Mesh: https://mediapipe.dev/solutions/face_mesh

### ISL Resources
- Indian Sign Language Dictionary
- ISL Grammar Characteristics
- Research papers on sign language recognition

### Deep Learning Frameworks
- TensorFlow: https://www.tensorflow.org/
- PyTorch: https://pytorch.org/
- Keras: https://keras.io/

---

## 13. Future Roadmap

### Short Term (1-2 months)
- [ ] Integrate real LSTM model
- [ ] Expand gesture vocabulary to 25+
- [ ] Collect real user data (5 signers)
- [ ] Improve grammar rules with linguistic consultation

### Medium Term (3-6 months)
- [ ] Implement Transformer architecture
- [ ] Multi-task learning optimization
- [ ] Text-to-speech for accessibility
- [ ] Mobile app deployment (React Native)

### Long Term (6-12 months)
- [ ] Production dataset (50+ signers, 1000+ samples/gesture)
- [ ] Real-time video translation (continuous gesture stream)
- [ ] Integration with smart glasses/AR
- [ ] Open-source release and community contribution

---

**Document Version**: 1.0  
**Last Updated**: February 1, 2026  
**Author**: AI/ML Research Team
